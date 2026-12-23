"""python3 -m unittest discover tests"""
import importlib.util
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("arr", ROOT / "scripts/arr-config.py")
arr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(arr)


def q(i, name, allowed=False):
    return {"quality": {"id": i, "name": name}, "items": [], "allowed": allowed}


SCHEMA = {"name": "", "upgradeAllowed": False, "cutoff": 1, "minFormatScore": 0, "cutoffFormatScore": 0, "formatItems": [],
          "items": [q(1, "SD"), {"id": 1000, "name": "WEB", "allowed": False, "items": [q(2, "WEBDL"), q(3, "WEBRip")]}, q(4, "Bluray")]}
WANT = {"name": "P", "upgradeAllowed": False, "cutoff": "WEB", "minFormatScore": 0, "cutoffFormatScore": 0,
        "qualities": ["Bluray", {"group": "WEB", "items": ["WEBDL", "WEBRip"]}], "formats": {"HDR": 50}}


class Profiles(unittest.TestCase):
    def test_ida_y_vuelta(self):
        built = arr.build_profile(WANT, {"id": 9}, SCHEMA, {"HDR": 7, "DTS": 8})
        self.assertEqual(arr.norm_profile(built), WANT)
        self.assertEqual(built["id"], 9)
        self.assertEqual({f["format"]: f["score"] for f in built["formatItems"]}, {7: 50, 8: 0})
        self.assertEqual(sorted(x["id"] for x in arr.flat_qualities(built["items"])), [1, 2, 3, 4])

    def test_rechaza_formato_o_corte_desconocido(self):
        with self.assertRaises(arr.ApiError):
            arr.build_profile(WANT, {}, SCHEMA, {})
        with self.assertRaises(arr.ApiError):
            arr.build_profile({**WANT, "cutoff": "SD"}, {}, SCHEMA, {"HDR": 7})


class Secrets(unittest.TestCase):
    FIELDS = [{"name": "host", "value": "gluetun", "privacy": "normal"},
              {"name": "password", "value": "********", "privacy": "password"}]

    def test_exporta_variable_y_no_valor(self):
        self.assertEqual(arr.norm_fields("radarr", "qBittorrent", self.FIELDS)["password"], "${QBITTORRENT_PASSWORD}")

    def test_sin_secreto_conserva_el_del_servidor(self):
        want = {"name": "qBittorrent", "tags": [], "fields": {"password": "${QBITTORRENT_PASSWORD}"}}
        body, missing = arr.build_provider(want, {"fields": self.FIELDS}, {}, {})
        self.assertEqual((body["fields"][1]["value"], missing), ("********", ["QBITTORRENT_PASSWORD"]))
        body, missing = arr.build_provider(want, {"fields": self.FIELDS}, {}, {"QBITTORRENT_PASSWORD": "s3creto"})
        self.assertEqual((body["fields"][1]["value"], missing), ("s3creto", []))

    def test_detecta_fuga(self):
        self.assertEqual(arr.leaked("a s3creto1 b", {"X_PASSWORD": "s3creto1", "TZ": "a s3cr"}), ["X_PASSWORD"])

    def test_json_versionados_sin_secretos(self):
        for f in (ROOT / "config").glob("*.json"):
            text = f.read_text()
            json.loads(text)
            self.assertIsNone(re.search(r'"(apiKey|password|username)": "(?!\$\{)[^"]+"', text), f.name)
            self.assertIsNone(re.search(r"\b[0-9a-f]{32}\b", text), f.name)


if __name__ == "__main__":
    unittest.main()
