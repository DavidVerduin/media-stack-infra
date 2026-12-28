# media-stack-infra

Orquestación (`docker-compose.yml`) del media center: Jellyfin, Sonarr, Radarr,
Prowlarr, Bazarr, Jellyseerr, qBittorrent+Gluetun (VPN), FlareSolverr,
Watchtower, y el panel de control.

El panel de control (`control-panel/`) es un **submodule** — un repo
independiente (`media-stack-control-panel`) con su propia CI/CD, solo
referenciado aquí para poder editarlo cómodamente (VS Code Remote-SSH, Codex,
etc.). El `docker-compose.yml` NUNCA construye desde esta carpeta: siempre usa
la imagen publicada en GHCR por el CI/CD de ese repo.

## Web Scrapper

`web-scrapper` es un proyecto independiente (repo `web-scrapper`, carpeta `~/projects/web-scrapper`), no forma parte de este stack. Si se usa su override `docker-compose.vpn.yml`, sale a Internet por el proxy de gluetun de este stack a través de la red `media-salida`, donde no hay nada más. Las redes y quién ve a quién se explican al principio de `docker-compose.yml`.

## Clonar este repo (primera vez, o en una máquina nueva)

```bash
git clone --recurse-submodules git@github.com:TU_USUARIO/media-stack-infra.git ~/projects/media-server
```

Si ya lo clonaste sin `--recurse-submodules` y `control-panel/` aparece vacío:

```bash
cd ~/projects/media-server
git submodule update --init --recursive
```

## Primer despliegue en el servidor

```bash
cd ~/projects/media-server
cp .env.example .env
nano .env   # pon tu PIN real

# Autenticarse en GHCR para poder tirar de la imagen privada del panel:
docker login ghcr.io -u TU_USUARIO_GITHUB
# (usa un Personal Access Token con permiso "read:packages" como contraseña)

# Completa en .env GITHUB_REPO_USER, GITHUB_REPO_NAME y las variables de gluetun

docker compose up -d
```

## Configuración de las aplicaciones en JSON

`config/*.json` guarda la configuración de Radarr, Sonarr, Prowlarr, Bazarr y Jellyseerr:
perfiles, formatos, tamaños, indexadores, conexiones e idiomas. No contiene secretos.

```bash
scripts/arr-config.py export            # del servidor al JSON (tras cambiar algo en la web)
scripts/arr-config.py diff              # qué cambiaría
scripts/arr-config.py apply radarr      # del JSON al servidor (sin nombre: todas)
```

`apply` crea y actualiza, pero no borra. El repo es público: `export` se niega a guardar si
detecta una clave o contraseña de `.env` o de las aplicaciones.

### Reconstruir desde cero

1. `docker compose up -d` y esperar a que arranquen: cada aplicación genera su clave de API.
2. En `.env`, rellenar `SERVARR_*`, `QBITTORRENT_*` y `OPENSUBTITLES_*`. La contraseña inicial de
   qBittorrent sale en `docker logs qbittorrent`; cámbiala en su web.
3. Crear `/mnt/storage/{movies,tv,downloads}`.
4. `scripts/arr-config.py apply radarr sonarr prowlarr bazarr`
5. A mano: asistente de Jellyfin (usuario y bibliotecas) y primer acceso a Jellyseerr.
6. `scripts/arr-config.py apply jellyseerr`

Se hace a mano porque no está en el JSON: usuarios, login de Bazarr, ajustes de Jellyfin y de
qBittorrent, y la lista de películas y series. Para recuperarlo todo, usar la copia de seguridad.

## Actualizar el panel de control (código)

1. Edita dentro de `control-panel/` normalmente (VS Code Remote-SSH, Codex, lo que uses).
2. `cd control-panel && git add . && git commit -m "..." && git push` — esto
   dispara el CI/CD de ESE repo, que reconstruye y publica en GHCR.
3. Vuelve a `~/projects/media-server` (la raíz) y actualiza el puntero del submodule
   para que quede registrado qué commit exacto de control-panel usa este repo:
   ```bash
   cd ~/projects/media-server
   git add control-panel
   git commit -m "Actualiza puntero de control-panel"
   git push
   ```
   Este paso 3 es solo para mantener el registro correcto — Watchtower ya
   habrá recogido la imagen nueva independientemente de si haces esto o no.

## Forzar una actualización inmediata del panel (sin esperar a Watchtower)

```bash
docker compose pull control-panel
docker compose up -d control-panel
```