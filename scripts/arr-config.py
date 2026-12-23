#!/usr/bin/env python3
"""arr-config.py — configuración de Radarr, Sonarr, Prowlarr, Bazarr y Jellyseerr en JSON.

Uso:
  scripts/arr-config.py export [app...]   servidor -> config/<app>.json
  scripts/arr-config.py diff   [app...]   muestra lo que cambiaría (sale con 1 si hay diferencias)
  scripts/arr-config.py apply  [app...]   config/<app>.json -> servidor

- Los elementos se emparejan por nombre, no por id: sirve para una instalación nueva.
- apply crea y actualiza; nunca borra. Lo que sobra en el servidor solo se avisa.
- Los secretos no se guardan: en el JSON quedan como ${VARIABLE}. Se resuelven con .env y
  con las claves de API que genera cada aplicación. Si falta uno, se conserva el del servidor.
Solo usa la biblioteca estándar de Python.
"""
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "config"
HOST = os.environ.get("ARR_HOST", "127.0.0.1")
APPS = ["radarr", "sonarr", "prowlarr", "bazarr", "jellyseerr"]
PORTS = {"radarr": (7878, "v3"), "sonarr": (8989, "v3"), "prowlarr": (9696, "v1")}

# Secretos con nombre propio; el resto se llama APP_ELEMENTO_CAMPO.
SECRET_NAMES = {
    ("gluetun-vpn", "username"): "GLUETUN_HTTPPROXY_USER",
    ("gluetun-vpn", "password"): "GLUETUN_HTTPPROXY_PASSWORD",
    ("qBittorrent", "username"): "QBITTORRENT_USER",
    ("qBittorrent", "password"): "QBITTORRENT_PASSWORD",
    ("Radarr", "apiKey"): "RADARR_API_KEY",
    ("Sonarr", "apiKey"): "SONARR_API_KEY",
}
HOST_KEYS = ["analyticsEnabled", "authenticationMethod", "authenticationRequired", "backupInterval",
             "backupRetention", "instanceName", "logLevel", "urlBase"]
SINGLES = {
    "radarr": ["config/mediamanagement", "config/naming", "config/downloadclient", "config/host"],
    "prowlarr": ["config/host"],
}
SINGLES["sonarr"] = SINGLES["radarr"]
# El orden importa: los perfiles usan formatos, y los proveedores usan etiquetas.
LISTS = {
    "radarr": ["customformat", "qualitydefinition", "qualityprofile", "rootfolder", "downloadclient",
               "remotepathmapping"],
    "prowlarr": ["tag", "indexerproxy", "indexer", "applications"],
}
LISTS["sonarr"] = LISTS["radarr"]
KEYS = {"tag": "label", "rootfolder": "path", "remotepathmapping": "remotePath", "qualitydefinition": "title"}
PROVIDER_KEYS = ["name", "enable", "priority", "implementation", "definitionName", "syncLevel",
                 "removeCompletedDownloads", "removeFailedDownloads"]
BAZARR_KEYS = {
    "general": ["adaptive_searching", "enabled_providers", "ignore_pgs_subs", "minimum_score",
                "minimum_score_movie", "movie_default_enabled", "movie_default_profile",
                "serie_default_enabled", "serie_default_profile", "subzero_mods", "upgrade_subs",
                "use_embedded_subs", "use_radarr", "use_sonarr", "wanted_search_frequency",
                "wanted_search_frequency_movie"],
    "radarr": ["ip", "port", "base_url", "ssl", "only_monitored"],
    "sonarr": ["ip", "port", "base_url", "ssl", "only_monitored"],
}
BAZARR_SECRETS = {
    "settings-radarr-apikey": "RADARR_API_KEY",
    "settings-sonarr-apikey": "SONARR_API_KEY",
    "settings-opensubtitlescom-username": "OPENSUBTITLES_USER",
    "settings-opensubtitlescom-password": "OPENSUBTITLES_PASSWORD",
}
SEERR_MAIN = ["applicationTitle", "defaultPermissions", "defaultQuotas", "discoverRegion", "enableSpecialEpisodes",
              "hideAvailable", "locale", "localLogin", "mediaServerLogin", "originalLanguage",
              "partialRequestsEnabled", "streamingRegion"]
SEERR_SKIP = {"id", "apiKey", "activeProfileId", "activeAnimeProfileId"}


class ApiError(Exception):
    pass


def warn(msg):
    print(f"  AVISO: {msg}", file=sys.stderr)


def read_env(path):
    env = {}
    if path.is_file():
        for line in path.read_text().splitlines():
            if "=" in line and not line.lstrip().startswith("#"):
                k, v = line.split("=", 1)
                env[k.strip()] = v.strip().strip("'\"")
    return env


def xml_key(app):
    p = ROOT / app / "config.xml"
    m = re.search(r"<ApiKey>([^<]+)</ApiKey>", p.read_text()) if p.is_file() else None
    return m.group(1) if m else None


def bazarr_key():
    p = ROOT / "bazarr/config/config.yaml"
    if not p.is_file():
        return None
    block = re.search(r"^auth:\n((?:[ ].*\n)+)", p.read_text(), re.M)
    m = re.search(r"^\s+apikey: (\S+)", block.group(1), re.M) if block else None
    return m.group(1).strip("'\"") if m else None


def seerr_key():
    p = ROOT / "jellyseerr/settings.json"
    return json.loads(p.read_text()).get("main", {}).get("apiKey") if p.is_file() else None


def load_secrets():
    s = read_env(ROOT / ".env")
    s.update({k: v for k, v in os.environ.items() if k in s or k.startswith(("QBITTORRENT_", "OPENSUBTITLES_", "SERVARR_"))})
    for app in PORTS:
        s[f"{app.upper()}_API_KEY"] = xml_key(app)
    return {k: v for k, v in s.items() if v}


def http(method, url, key, body=None, form=None, timeout=90):
    headers = {"X-Api-Key": key, "Accept": "application/json"}
    data = None
    if form is not None:
        data = urllib.parse.urlencode(form).encode()
    elif body is not None:
        data = json.dumps(body).encode()
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            raw = r.read()
            return json.loads(raw) if raw.strip() else None
    except urllib.error.HTTPError as e:
        raise ApiError(f"{method} {urllib.parse.urlsplit(url).path}: {e.code} {e.read()[:300].decode(errors='replace')}")
    except (urllib.error.URLError, TimeoutError) as e:
        raise ApiError(f"{method} {urllib.parse.urlsplit(url).path}: {e}")


# ---------- normalización (servidor -> JSON) ----------

def var_name(app, item, field):
    return SECRET_NAMES.get((item, field)) or re.sub(r"\W+", "_", f"{app}_{item}_{field}").upper()


def norm_fields(app, name, fields):
    out = {}
    for f in fields:
        v = f.get("value")
        if v in (None, "", []) or f["name"].startswith("info"):
            continue
        out[f["name"]] = v if f.get("privacy", "normal") == "normal" else "${%s}" % var_name(app, name, f["name"])
    return out


def norm_profile(p, quality_names=None):
    def label(i):
        return i["quality"]["name"] if i.get("quality") else i["name"]

    def qid(i):
        return i["quality"]["id"] if i.get("quality") else i["id"]
    allowed = [i for i in p["items"] if i["allowed"]]
    cut = next((label(i) for i in p["items"] if qid(i) == p["cutoff"]), None)
    out = {"name": p["name"], "upgradeAllowed": p["upgradeAllowed"], "cutoff": cut,
           "minFormatScore": p.get("minFormatScore", 0), "cutoffFormatScore": p.get("cutoffFormatScore", 0),
           "qualities": [{"group": i["name"], "items": [label(x) for x in i["items"]]} if i.get("items") else label(i)
                         for i in allowed],
           "formats": {f["name"]: f["score"] for f in p.get("formatItems", []) if f["score"]}}
    if p.get("language"):
        out["language"] = p["language"]
    return out


def normalize(app, section, item, tags=None):
    if section == "config/host":
        return {k: item[k] for k in HOST_KEYS if k in item}
    if section.startswith("config/"):
        return {k: v for k, v in item.items() if k != "id"}
    if section == "tag":
        return {"label": item["label"]}
    if section == "rootfolder":
        return {"path": item["path"]}
    if section == "remotepathmapping":
        return {k: item[k] for k in ("host", "remotePath", "localPath")}
    if section == "qualitydefinition":
        return {k: item.get(k) for k in ("title", "minSize", "preferredSize", "maxSize")}
    if section == "customformat":
        return {"name": item["name"], "includeCustomFormatWhenRenaming": item["includeCustomFormatWhenRenaming"],
                "specifications": [{**{k: s[k] for k in ("name", "implementation", "negate", "required")},
                                    "fields": {f["name"]: f.get("value") for f in s["fields"]}}
                                   for s in item["specifications"]]}
    if section == "qualityprofile":
        return norm_profile(item)
    out = {k: item[k] for k in PROVIDER_KEYS if item.get(k) is not None}
    out["tags"] = sorted((tags or {}).get(t, str(t)) for t in item.get("tags", []))
    out["fields"] = norm_fields(app, item["name"], item["fields"])
    return out


# ---------- construcción (JSON -> servidor) ----------

def resolve(value, secrets):
    """Devuelve (valor, falta) sustituyendo ${VAR}."""
    m = re.fullmatch(r"\$\{(\w+)\}", value) if isinstance(value, str) else None
    if not m:
        return value, None
    return (secrets[m.group(1)], None) if m.group(1) in secrets else (None, m.group(1))


def flat_qualities(items):
    for i in items:
        if i.get("quality"):
            yield i["quality"]
        else:
            yield from flat_qualities(i["items"])


def build_profile(want, base, schema, formats):
    quality = {q["name"]: q for q in flat_qualities(schema["items"])}
    used, items, ids = set(), [], {}
    for n, entry in enumerate(want["qualities"]):
        names = entry["items"] if isinstance(entry, dict) else [entry]
        missing = [x for x in names if x not in quality]
        if missing:
            raise ApiError(f"perfil {want['name']}: calidades desconocidas {missing}")
        used.update(names)
        singles = [{"quality": quality[x], "items": [], "allowed": True} for x in names]
        if isinstance(entry, dict):
            ids[entry["group"]] = 1000 + n
            items.append({"id": 1000 + n, "name": entry["group"], "items": singles, "allowed": True})
        else:
            ids[entry] = quality[entry]["id"]
            items += singles
    rest = [{"quality": q, "items": [], "allowed": False} for name, q in quality.items() if name not in used]
    unknown = set(want["formats"]) - set(formats)
    if unknown:
        raise ApiError(f"perfil {want['name']}: formatos desconocidos {sorted(unknown)}")
    if want["cutoff"] not in ids:
        raise ApiError(f"perfil {want['name']}: el corte {want['cutoff']} no está permitido")
    out = {**schema, **base, "name": want["name"], "upgradeAllowed": want["upgradeAllowed"],
           "cutoff": ids[want["cutoff"]], "minFormatScore": want["minFormatScore"],
           "cutoffFormatScore": want["cutoffFormatScore"], "items": rest + items,
           "formatItems": [{"format": i, "name": n, "score": want["formats"].get(n, 0)} for n, i in formats.items()]}
    if want.get("language"):
        out["language"] = want["language"]
    return out


def build_provider(want, base, tag_ids, secrets):
    out = {**base, **{k: v for k, v in want.items() if k not in ("fields", "tags")}}
    out["tags"] = [tag_ids[t] for t in want.get("tags", [])]
    missing = []
    fields = []
    for f in base["fields"]:
        f = dict(f)
        if f["name"] in want["fields"]:
            v, lacks = resolve(want["fields"][f["name"]], secrets)
            if lacks:
                missing.append(lacks)
            else:
                f["value"] = v
        fields.append(f)
    out["fields"] = fields
    return out, missing


# ---------- aplicaciones ----------

class Servarr:
    def __init__(self, app, secrets):
        port, ver = PORTS[app]
        self.app, self.secrets = app, secrets
        self.key = secrets.get(f"{app.upper()}_API_KEY")
        if not self.key:
            raise ApiError(f"sin clave de API; arranca {app} una vez para que la genere")
        self.base = f"http://{HOST}:{port}/api/{ver}/"

    def call(self, method, path, body=None):
        return http(method, self.base + path, self.key, body)

    def tags(self):
        return {t["id"]: t["label"] for t in self.call("GET", "tag")}

    def current(self, section):
        tags = self.tags() if section in ("indexer", "indexerproxy", "applications", "downloadclient") else None
        return [(i, normalize(self.app, section, i, tags)) for i in self.call("GET", section)]

    def export(self):
        out = {s: normalize(self.app, s, self.call("GET", s)) for s in SINGLES[self.app]}
        for s in LISTS[self.app]:
            key = KEYS.get(s, "name")
            rows = [n for _, n in self.current(s)]
            out[s] = rows if s == "qualitydefinition" else sorted(rows, key=lambda r: r[key].lower())
        return out

    def sync(self, want, write):
        changes = 0
        for s in SINGLES[self.app]:
            if s not in want:
                continue
            raw = self.call("GET", s)
            now = normalize(self.app, s, raw)
            delta = {k: (now.get(k), v) for k, v in want[s].items() if now.get(k) != v}
            for k, (a, b) in delta.items():
                print(f"  {s}.{k}: {a!r} -> {b!r}")
            if delta:
                changes += 1
                if write:
                    try:
                        self.call("PUT", f"{s}/{raw['id']}", self.build_single(s, raw, want[s]))
                    except ApiError as e:
                        warn(e)
        for s in LISTS[self.app]:
            if s in want:
                changes += self.sync_list(s, want[s], write)
        return changes

    def build_single(self, s, raw, want):
        body = {**raw, **want}
        # Instalación nueva: activar el login exige crear el usuario en la misma petición.
        if s == "config/host" and body.get("authenticationMethod") != "none" and not raw.get("username"):
            user, password = self.secrets.get("SERVARR_USER"), self.secrets.get("SERVARR_PASSWORD")
            if user and password:
                body.update(username=user, password=password, passwordConfirmation=password)
            else:
                warn(f"{self.app}: define SERVARR_USER y SERVARR_PASSWORD en .env para activar el login")
                body.update({k: raw[k] for k in ("authenticationMethod", "authenticationRequired")})
        return body

    def sync_list(self, s, wanted, write):
        key = KEYS.get(s, "name")
        now = {n[key]: (raw, n) for raw, n in self.current(s)}
        changes = 0
        for w in wanted:
            raw, norm = now.get(w[key], (None, None))
            if norm == w:
                continue
            changes += 1
            print(f"  {s}: {'actualizar' if raw else 'crear'} «{w[key]}»")
            if raw:
                for k in w:
                    if norm.get(k) != w[k]:
                        print(f"      {k}: {json.dumps(norm.get(k), ensure_ascii=False)} -> {json.dumps(w[k], ensure_ascii=False)}")
            if write:
                try:
                    self.write(s, w, raw)
                except ApiError as e:
                    warn(e)
        for extra in now.keys() - {w[key] for w in wanted}:
            warn(f"{s} «{extra}» está en el servidor pero no en el JSON")
        return changes

    def write(self, s, w, raw):
        method, path = ("PUT", f"{s}/{raw['id']}") if raw else ("POST", s)
        if s == "qualityprofile":
            formats = {f["name"]: f["id"] for f in self.call("GET", "customformat")}
            body = build_profile(w, {"id": raw["id"]} if raw else {}, self.call("GET", "qualityprofile/schema"), formats)
        elif s == "customformat":
            body = {**(raw or {}), **w, "specifications": [
                {**x, "fields": [{"name": k, "value": v} for k, v in x["fields"].items()]} for x in w["specifications"]]}
        elif s in ("indexer", "indexerproxy", "applications", "downloadclient"):
            base = raw or self.schema(s, w)
            body, missing = build_provider(w, base, {v: k for k, v in self.tags().items()}, self.secrets)
            if missing and not raw:
                raise ApiError(f"«{w['name']}» no se crea: faltan {', '.join(missing)} en .env")
            path += "?forceSave=true"
        elif s == "qualitydefinition" and not raw:
            raise ApiError(f"calidad desconocida «{w['title']}»")
        else:
            body = {**(raw or {}), **w}
        try:
            self.call(method, path, body)
        except ApiError:
            # La aplicación prueba la conexión al crear. Si el sitio está caído, se crea desactivado.
            if raw or not body.get("enable"):
                raise
            self.call(method, path, {**body, "enable": False})
            warn(f"{s} «{w['name']}» creado desactivado: falló la prueba de conexión. Repite apply cuando responda")

    def schema(self, s, w):
        for x in self.call("GET", f"{s}/schema"):
            if x["implementation"] == w["implementation"] and x.get("definitionName") == w.get("definitionName"):
                x.pop("id", None)
                if s == "indexer":
                    x["appProfileId"] = self.call("GET", "appprofile")[0]["id"]
                return x
        raise ApiError(f"{self.app} ya no ofrece «{w['name']}»")


class Bazarr:
    def __init__(self, secrets):
        self.key, self.secrets = bazarr_key(), secrets
        if not self.key:
            raise ApiError("sin clave de API; arranca bazarr una vez para que la genere")
        self.base = f"http://{HOST}:6767/api/"

    def export(self):
        st = http("GET", self.base + "system/settings", self.key)
        langs = http("GET", self.base + "system/languages", self.key)
        return {"settings": {s: {k: st[s][k] for k in keys if k in st[s]} for s, keys in BAZARR_KEYS.items()},
                "languages": sorted(x["code2"] for x in langs if x["enabled"]),
                "profiles": http("GET", self.base + "system/languages/profiles", self.key)}

    def sync(self, want, write):
        now, form, changes = self.export(), [], 0
        for s, values in want["settings"].items():
            for k, v in values.items():
                if now["settings"][s].get(k) != v:
                    print(f"  {s}.{k}: {now['settings'][s].get(k)!r} -> {v!r}")
                    changes += 1
                    for x in v if isinstance(v, list) else [v]:
                        form.append((f"settings-{s}-{k}", str(x).lower() if isinstance(x, bool) else x))
        if now["languages"] != want["languages"]:
            print(f"  languages: {now['languages']} -> {want['languages']}")
            changes += 1
            form += [("languages-enabled", x) for x in want["languages"]]
        if now["profiles"] != want["profiles"]:
            print("  profiles: actualizar perfiles de idioma")
            changes += 1
            form.append(("languages-profiles", json.dumps(want["profiles"])))
        if write and form:
            form += [(k, self.secrets[v]) for k, v in BAZARR_SECRETS.items() if v in self.secrets]
            http("POST", self.base + "system/settings", self.key, form=form)
        return changes


class Jellyseerr:
    def __init__(self, secrets):
        self.key, self.secrets = seerr_key(), secrets
        if not self.key:
            raise ApiError("sin clave de API; completa antes el asistente inicial de jellyseerr")
        self.base = f"http://{HOST}:5055/api/v1/settings/"

    def get(self, path):
        return http("GET", self.base + path, self.key)

    def export(self):
        main = self.get("main")
        out = {"main": {k: main[k] for k in SEERR_MAIN if k in main}}
        for app in ("radarr", "sonarr"):
            out[app] = [{k: v for k, v in sorted(s.items()) if k not in SEERR_SKIP} for s in self.get(app)]
        return out

    def sync(self, want, write):
        changes = 0
        main = self.get("main")
        delta = {k: v for k, v in want["main"].items() if main.get(k) != v}
        if delta:
            changes += 1
            print(f"  main: {delta}")
            if write:
                http("POST", self.base + "main", self.key, {k: v for k, v in {**main, **delta}.items() if k != "apiKey"})
        for app in ("radarr", "sonarr"):
            raw = {s["name"]: s for s in self.get(app)}
            for w in want[app]:
                now = raw.get(w["name"])
                if now and all(now.get(k) == v for k, v in w.items()):
                    continue
                changes += 1
                print(f"  {app}: {'actualizar' if now else 'crear'} «{w['name']}» (perfil {w['activeProfileName']})")
                if write:
                    ids = {p["name"]: p["id"] for p in Servarr(app, self.secrets).call("GET", "qualityprofile")}
                    body = {**{k: v for k, v in (now or {}).items() if k != "id"}, **w,
                            "apiKey": self.secrets[f"{app.upper()}_API_KEY"], "activeProfileId": ids[w["activeProfileName"]]}
                    if w.get("activeAnimeProfileName"):
                        body["activeAnimeProfileId"] = ids[w["activeAnimeProfileName"]]
                    http("PUT" if now else "POST", self.base + app + (f"/{now['id']}" if now else ""), self.key, body)
        return changes


def client(app, secrets):
    return {"bazarr": Bazarr, "jellyseerr": Jellyseerr}[app](secrets) if app not in PORTS else Servarr(app, secrets)


def leaked(text, secrets):
    """Nombres de los secretos cuyo valor aparece en el texto que se va a guardar."""
    sensitive = re.compile(r"KEY|PASS|TOKEN|PIN|SECRET")
    return [k for k, v in secrets.items() if sensitive.search(k) and len(v) >= 6 and v in text]


def main(argv):
    if not argv or argv[0] not in ("export", "diff", "apply") or set(argv[1:]) - set(APPS):
        print(__doc__)
        return 2
    mode, apps = argv[0], argv[1:] or APPS
    secrets = load_secrets()
    known = {**secrets, "BAZARR_API_KEY": bazarr_key() or "", "JELLYSEERR_API_KEY": seerr_key() or ""}
    failed = pending = 0
    for app in apps:
        print(f"{app}:")
        path = CONFIG / f"{app}.json"
        try:
            c = client(app, secrets)
            if mode == "export":
                text = json.dumps(c.export(), indent=2, ensure_ascii=False) + "\n"
                bad = leaked(text, known)
                if bad:
                    raise ApiError(f"no se guarda: el JSON contendría {', '.join(bad)}")
                CONFIG.mkdir(exist_ok=True)
                path.write_text(text)
                print(f"  guardado en {path.relative_to(ROOT)}")
            else:
                n = c.sync(json.loads(path.read_text()), mode == "apply")
                pending += n
                print("  sin cambios" if not n else f"  {n} cambio(s) {'aplicados' if mode == 'apply' else 'pendientes'}")
        except (ApiError, OSError, KeyError) as e:
            warn(f"{app}: {e!r}" if isinstance(e, KeyError) else e)
            failed = 1
    return failed or (1 if mode == "diff" and pending else 0)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
