Tengo que el objetivo de hacer de esto un ecosistema de proyectos. 

- Siguiendo la idea de ahora, en la que tenemos proyectos dockerizados, vamos a ampliarla. Subiremos un nivel mas alla, teniendo un macro repo de estructura. 
- Cada proyecto será un repositorio, de forma que media-server pasara a ser un sub repositorio de la matriz.
- Un proyecto, de wiki, acumulara toda la informacion de cada proyecto, por paginas. Se tratará de una web wiki.
- Estandarizaremos los procedimientos. Se diseñara un flujo para features y bugfixes. 
- Metricas de gasto de token (puro desarrollo, documentacion...) con el objetivo de optimizar ese gasto
Cada proyecto tendrá de base, por arquitectura:
- CI/CD (a la idea de control-panel)
- Un container de docker, diseñado para funcionar al levantar y minimizar configuraciones.
- Testing automatico
- Una pagina en la wiki con una explicacion del proyecto, una subpagina de explicacion técnica y un historico de cambios, cada uno asociado a una PR.

Un flujo de desarrollo basado en IA:
- Dada una funcionalidad a realizar, se dispararán de forma automatica los procedimientos de implementacion. 
- Una planificacion basada en la informacion
- Unas condiciones de ok claras.
- Trabajo en una rama de GIT independiente
- Desarrollo con el principio de cambios minimos
- Testing automatico de las condiciones de ok
- Documentacion de desarrollo (capturas de pantalla y explicacion) y metrica de gasto de token en la wiki.

Proyectos presentes y a futuro
- Media Center
-- - Pendiente de depurar la descarga y calidad
-- - Subitulos desincronizados
-- - Optimizacion adhoc para LG OLED

- Web-scrapper
- Wiki
- Web para ROL (estilo Rol20)

Estrategia para gastar menos 
Contexto pequeño. Claude Code envía toda la conversación en cada petición, así que usa /clear entre tareas distintas. code.claude.com
CLAUDE.md corto. Mantenlo por debajo de 200 líneas y mueve los flujos específicos a skills, que solo se cargan al invocarlas. code.claude.com
Modelo y esfuerzo ajustados. Usa Sonnet para tareas ligeras y acotadas, model: haiku en subagentes simples y baja el /effort cuando no haga falta razonar mucho. code.claude.com
Hooks que filtran salida. Un hook puede quedarse solo con las líneas ERROR de un log antes de que Claude lo lea. En tu servidor sirve para los logs de Docker y Jellyfin. code.claude.com
CLI mejor que MCP. Herramientas como gh son más eficientes en contexto que los servidores MCP. Usa docker y gh directamente. code.claude.com
Evita los equipos de agentes. Usan en torno a 7 veces más tokens que una sesión normal. code.claude.com
Cuidado con los bucles. Una tarea programada de sesión se dispara aunque estés inactivo y envía todo el contexto cada vez. Para tareas recurrentes es mejor una tarea en la nube con un prompt corto y concreto. code.claude.com

---

# Plan de acción

Estado de partida (verificado en el repo, 2026-12-20):
- `control-panel` ya es submódulo de `media-server` y tiene CI en `.github/workflows/build-and-push.yml`. Es la referencia para el CI/CD.
- `web-scrapper-manager` **no** es submódulo: es una carpeta normal. Tiene `Dockerfile`, tests e2e (Playwright) y bastante documentación ad hoc en `docs/` (plan, tareas, histórico, preguntas). No tiene CI propio.
- `.gitmodules` solo declara `control-panel`. Radarr, Sonarr, Prowlarr, Bazarr, Jellyfin, etc. son carpetas dentro de `media-server`.
- No existe ningún `CLAUDE.md` en el repo.
- Ficheros sin trackear: `project-ecosystem-plan.md` y los `docs/` de web-scrapper-manager.
- Convención de commits ya en uso: `feat(scope): descripción (Tnn)`, con ID de tarea.

## Fase 0 — Decisiones previas (bloquean el resto)

- [ ] D1. Definir qué es la **matriz** (ver dudas 1–2).
- [ ] D2. Elegir la herramienta de wiki (ver duda 3).
- [ ] D3. Confirmar alojamiento: GitHub para repos y CI, servidor propio para despliegue de contenedores.
- [ ] D4. Confirmar visibilidad de los repos (ver duda 8).

## Fase 1 — Estructura de la matriz

- [ ] 1.1 Crear el repo matriz (p. ej. `ecosystem`) con: `README.md`, `CLAUDE.md` corto, `docs/` de procedimientos globales, y `.gitmodules` con todos los proyectos.
- [ ] 1.2 Convertir `media-server` en submódulo de la matriz. Dejarlo sin cambios de contenido para no romper nada.
- [ ] 1.3 Documentar la clonación: `git clone --recurse-submodules`. Incluir la configuración del host SSH alias `github.com-controlpanel`, que es necesaria en otras máquinas.
- [ ] 1.4 Decidir qué pasa con `docker-compose.yml` raíz: se queda en `media-server` o se mueve a la matriz (ver duda 4).

## Fase 2 — Plantilla de proyecto base

Crear un **template repository** de GitHub con:
- [ ] 2.1 `Dockerfile` multi-etapa y `docker-compose.yml` con valores por defecto. Debe arrancar con `docker compose up` sin configuración manual. Las variables van en `.env.example`.
- [ ] 2.2 Workflows de CI/CD. Partir de `control-panel/.github/workflows/build-and-push.yml` y convertirlo en **workflow reutilizable** (`workflow_call`) en un repo `ecosystem-workflows`. Cada proyecto solo llama a ese workflow.
- [ ] 2.3 Pipeline de tests: lint, unitarios y e2e (Playwright, como en web-scrapper-manager). Debe bloquear el merge si falla.
- [ ] 2.4 Plantilla de PR y de issue (ver Fase 3).
- [ ] 2.5 Esqueleto de la página de wiki del proyecto (ver Fase 4).
- [ ] 2.6 `CLAUDE.md` corto (< 200 líneas) con reglas del proyecto. Los flujos largos van a skills.

## Fase 3 — Flujo estándar de features y bugfixes

- [ ] 3.1 Definir el ciclo: **issue → plan → rama → implementación → tests → PR → revisión humana → merge → entrada en wiki**.
- [ ] 3.2 Plantilla de issue con campos obligatorios: contexto, **criterios de OK** (checklist verificable), alcance y "fuera de alcance".
- [ ] 3.3 Convención de ramas: `feat/<id>-<slug>` y `fix/<id>-<slug>`. Commits Conventional Commits con ID de tarea, como hasta ahora.
- [ ] 3.4 Principio de cambios mínimos: el plan debe listar los ficheros a tocar y el PR debe justificar cualquier fichero fuera de esa lista.
- [ ] 3.5 Plantilla de PR con: enlace a la issue, criterios de OK marcados, capturas, resumen para wiki y métricas de tokens.
- [ ] 3.6 Skills de Claude Code: `/feature` y `/bugfix` con el flujo anterior. Así el `CLAUDE.md` se mantiene corto.
- [ ] 3.7 Disparo automático: una issue con etiqueta `ai-feature` lanza un workflow que ejecuta Claude Code (p. ej. `claude-code-action`) sobre una rama nueva y abre un PR en borrador. **El merge siempre lo hace una persona.**
- [ ] 3.8 Conexion con Claude en tfn movil. (Añadida por mi). Desde el chat se podrá hacer una peticion de feature que se ejecuta en el servidor.

## Fase 4 — Wiki

- [ ] 4.1 Ver duda 3. Recomendación: **docs-as-code** (MkDocs Material o Docusaurus) en un repo `wiki`, desplegado en GitHub Pages o en un contenedor propio. Así la wiki también pasa por PR.
- [ ] 4.2 Estructura por proyecto: `Explicación` (página principal), `Técnica` (subpágina) e `Historial` (un bloque por cambio, con enlace a la PR).
- [ ] 4.3 Automatizar el historial: generar la entrada desde la PR (p. ej. release-drafter o un script) para no escribirla a mano.
- [ ] 4.4 Sección de **métricas de tokens** y de **capturas** por tarea (ver Fase 5 y Fase 3.5).
- [ ] 4.5 Migrar el contenido de `web-scrapper-manager/docs/` a la estructura de wiki.

## Fase 5 — Métricas de gasto de tokens

- [ ] 5.1 Extraer el uso de tokens por sesión desde los registros de Claude Code (transcripciones en `~/.claude/projects/`). Verificar primero el formato actual antes de depender de él.
- [ ] 5.2 Etiquetar cada sesión con categoría (`desarrollo`, `documentación`, `revisión`, `diagnóstico`) y con el proyecto y la tarea.
- [ ] 5.3 Script que agrega los datos y genera una tabla en la wiki por tarea y por proyecto.
- [ ] 5.4 Aplicar las reglas de ahorro de la sección anterior (/clear, Sonnet para tareas simples, sin equipos de agentes) y comparar métricas antes y después.

## Fase 6 — Hooks de filtrado de logs

- [ ] 6.1 Hook que filtra logs de Docker y Jellyfin a líneas `ERROR`/`WARN` antes de que Claude los lea. Se incluye en la plantilla como hook opcional.

## Fase 7 — Migración de proyectos

Orden propuesto, de menor a mayor riesgo:
- [ ] 7.1 **Piloto: web-scrapper-manager.** Ya tiene Dockerfile, tests y tareas numeradas. Validar plantilla, CI, wiki y flujo completo aquí.
- [ ] 7.2 **Wiki** (el propio proyecto de wiki), una vez validada la herramienta.
- [ ] 7.3 **Media Center** (media-server). Antes de migrar, resolver la duda 4 sobre `docker-compose.yml`.
- [ ] 7.4 **Web para ROL.** Empezar desde la plantilla, sin migración.

## Orden de ejecución recomendado

Fase 0 → 1 → 2 (solo 2.1, 2.2, 2.6) → 3 → 7.1 (piloto) → resto de la Fase 2 y 4 → 5 → 6 → 7.2 a 7.4.

Las fases 5 y 6 pueden hacerse en paralelo con la 7, porque no dependen de la migración.

---

# Dudas y aclaraciones

1. **¿Qué contiene exactamente la matriz?** ¿Solo submódulos y documentación global, o también orquesta el despliegue de todos los contenedores? Mi propuesta: solo estructura y procedimientos. Cada proyecto se despliega por su cuenta.
Respuesta: Solo estructura y procedimientos. Contendra todas las reglas de juego (skills de Claude, hooks) asi como la informacion de los flujos de desarrollo y de CI CD.
2. **¿La matriz es también un proyecto con wiki?** En el texto, "Wiki" aparece tanto como proyecto como servicio transversal. Confirmar si la wiki es un repo propio (propuesta) o parte de la matriz.
Respuesta: Ya que la wiki servira como portfolio y tendra su propio flujo de CI CD, sera su propio repo. 
3. **¿Qué tipo de wiki?** Opciones:
   - *Docs-as-code* (MkDocs/Docusaurus): versionada, revisable por PR, encaja con "página por PR". **Recomendada.**
   - *Wiki autohospedada* (Wiki.js, BookStack, Outline): más cómoda para editar en el navegador, pero el historial no va ligado a PRs de forma natural.
Respuesta: Una wiki autohospedada. La idea es que la propia wiki sea un proyecto en sí, con una interfaz atractiva que me permita tener control. Haremos que el historial de los cambios vaya ligado a PRs como parte del flujo.
4. **¿Dónde vive el `docker-compose.yml` raíz?** Hoy agrupa servicios del Media Center. Decidir entre dejarlo en `media-server` o dividirlo por proyecto.
Respuesta: Cada `docker-compose.yml` vive en el repo de su proyecto, y la matriz no tiene ninguno propio (como mucho, uno opcional que agrupe con `include`).
- Cada proyecto se levanta solo con `docker compose up`, sin depender de la matriz.
- `media-server` conserva su compose en su raíz. Al ser submódulo, el fichero viaja con el repo y no hay que tocar los servicios que ya funcionan.
- Para levantar todo de una vez, un compose en la matriz puede usar `include:` (Docker Compose 2.20+) apuntando a los de los submódulos. La matriz es el punto de entrada, pero no es dueña de la configuración.
- Las redes compartidas entre proyectos se declaran como redes externas con nombre fijo, no dependiendo del nombre de carpeta.
- El `.env` también es local a cada proyecto: cada uno tiene su `.env.example` y el real queda fuera de git.

5. **¿Qué significa "disparo automático"?** Opciones: issue con etiqueta (propuesta), comando manual en Claude Code, o tarea programada. Confirmar el nivel de autonomía. Propuesta: la IA implementa y abre PR en borrador; una persona revisa y hace merge.
Respuesta: La IA implementa y abre PR en borrador. Claude puede crear una issue con etiqueta ai- dado una peticion de chat, o directamente empezar la tarea y hacer la PR desde chat. Esa PR quedara para mergear en los proyectos convenientes. Idea: En el proyecto WIKI, permitir a Claude libertad total y que añada las features y fixes por aceptar, añadiendo un boton de aceptar revision directamente desde la wiki.
6. **¿Presupuesto por tarea de IA?** ¿Se quiere un tope de tokens o de coste en USD por tarea? Si el disparo es automático, sin tope puede gastar mucho en una tarea mal definida.
Respuesta: Añadir salva guardas de analisis de tarea y scope. Si una tarea esta mal definida, esa tarea no se inicia. 
7. **Formato de "condiciones de OK".** ¿Checklist en la issue, fichero en el repo, o un test automático por criterio? Propuesta: checklist en la issue y, cuando sea posible, un test que lo verifique.
Respuesta: checklist en la issue y, cuando sea posible, un test que lo verifique.
8. **¿Repos públicos o privados?** Los repos y la wiki pueden contener IPs, rutas, nombres de dispositivos o configuración del servidor. Recomendación: privados, o revisar que `.env` no se versiona nunca (ya está en `.gitignore`, verificar).
Respuesta: Se elige al principio del proyecto. Todos los datos sensibles iran en el .env no versionado. Los repositorios son solo carcasas para poder replicar el proyecto o tener un control de cambios.
9. **Changelog.** ¿Entrada manual o generada desde la PR? Propuesta: generada, con revisión humana.
Respuesta: generada, con revisión humana.
10. **Media Center y LG OLED.** ¿"Optimización ad hoc para LG OLED" es un proyecto aparte o una tarea dentro del Media Center?
Respuesta: Es una tarea
11. **Web-scrapper: nombre.** En el documento aparece como "Web-scrapper", en el repo como `web-scrapper-manager`. Confirmar el nombre canónico del proyecto.
Respuesta: Ambos nombres hacen referencia a lo mismo, pero haremos que el oficial sea web-scrapper por comodidad.
12. **Métricas.** ¿Se necesita coste en USD, solo tokens, o ambos? ¿Granularidad por tarea, por proyecto, o por categoría?
Respuesta: Solo tokens. Recolectaremos los datos para cada tarea segun la distribucion que has hecho. Luego, a posteriori, dado que para cada proyecto tendremos la distribucion por tareas, podremos calcular el resto.
13. **Estado de `docs/` de web-scrapper-manager.** Hay varios ficheros de planificación (`plan-implementacion.md`, `historico-tareas.md`, `preguntas-y-supuestos.md`, etc.). ¿Se conservan como están, se migran a la wiki o se archivan?
Respuesta: Cuando los leas, los analizas y agarras lo que merezca la pena y lo pones en la wiki organizado
14. **Ficheros sin trackear.** `project-ecosystem-plan.md` y los `docs/` de web-scrapper-manager no están en git. ¿Se añaden en un commit de la Fase 1?
Respuesta: Si, añadelos a git
15. **Dependencia del host SSH alias.** El submódulo `control-panel` usa `git@github.com-controlpanel`. Esto no funciona en otra máquina sin configuración. ¿Se documenta o se cambia a HTTPS?
Respuesta: Cambiar la URL a `git@github.com:DavidVerduin/media-stack-control-panel.git`, usando la clave SSH por defecto de la máquina, que debe tener acceso al repo. Se elimina el alias `github.com-controlpanel` de `.gitmodules`.

# Mejoras propuestas al plan

- **Definition of Done común** para todos los proyectos: tests en verde, PR revisada, entrada en wiki, métricas de tokens registradas, sin secretos en el diff.
Respuesta: Aceptada
- **Revisión humana obligatoria** antes de cualquier merge generado por IA. Está implícito en el plan, pero conviene dejarlo escrito en la plantilla.
Respuesta: Aceptada salvo para Wiki
- **Presupuesto de tokens por tarea** (ver duda 6), con aviso o corte automático.
Respuesta: Cancelada. De hecho, si una tarea para por falta de tokens, añadir proceso para que continue cuando vuelva a haber tokens (supuestame claude puede hacerlo desde la version no se cual)
- **ADRs** (registros de decisiones de arquitectura) en la wiki. Evitan volver a discutir decisiones y dan contexto a la IA.
Respuesta: Aceptada
- **Un solo lugar para la convención**: el `CLAUDE.md` de la matriz, y cada proyecto lo hereda o lo amplía.
Respuesta: Aceptada
- **Gestión de secretos**: GitHub Secrets para CI, `.env.example` en el repo, nunca `.env`.
Respuesta: Aceptada
- **Copias de seguridad** de la wiki y de los volúmenes de Docker de los proyectos.
Respuesta: Copia en una carpeta separada en el mismo equipo, sin copia remota. Se aplica el método 3: parar brevemente el contenedor antes de copiar, o usar la copia nativa de la aplicación cuando exista. Se incluye lo que está fuera de git: los `.env` de cada proyecto, la base de datos y los uploads de la wiki, y las configuraciones de los servicios. Quedan fuera las imágenes Docker y el código. Pendiente de decidir: si los contenidos multimedia entran en la copia.
- **Versionado semántico** por proyecto, con tags que enlazan con la wiki.
Respuesta: Aceptada
- **Reducir la duplicación** entre `docs/` de web-scrapper-manager y la futura wiki: una sola fuente de verdad.
Respuesta: Aceptada
- **Medir antes de optimizar.** Antes de aplicar las reglas de ahorro, registrar una línea base durante 1–2 semanas de uso normal. Sin ella no se puede saber si el ahorro es real.
Respuesta: Aceptada
- **Piloto con criterio de salida.** Migrar web-scrapper-manager solo cuando la plantilla, el CI y el flujo de PR funcionen de punta a punta en una tarea real.
Respuesta: Aceptada

---

# Plan completo (v2)

Este plan sustituye al "Plan de acción" (v1) y recoge las respuestas de las dudas y mejoras.

**Leyenda de autonomía**
- 🟢 **A — Autónoma.** La hago yo y la verifico con tests o comprobaciones. No necesita tu intervención.
- 🟡 **R — Revisión tuya.** La hago yo, pero debes revisar el resultado antes de darla por buena (diff, PR, captura, prueba manual).
- 🔴 **D — Decisión o acceso tuyo.** No puedo completarla sin ti: credenciales, interfaces web de GitHub o del servidor, una decisión, o una acción difícil de revertir.

## Fase 0 — Decisiones pendientes (bloquean partes del plan)

- [ ] D1. 🔴 Elegir la wiki autohospedada: Wiki.js, BookStack u Outline. Propongo evaluar Wiki.js primero, porque tiene almacenamiento en Git, pero hay que verificarlo antes de decidir.
- Respuesta. Aplicacion web sin librerias. Se usara una base de datos local sqlite.
- [ ] D2. 🔴 Visibilidad de cada repo. Se decide al empezar cada proyecto (duda 8).
Respuesta: Por defecto todos van a ser publicos
- [ ] D3. 🔴 Prefijo de la etiqueta de disparo: `ai-feature` / `ai-bugfix` (la respuesta 5 dice `ai-`, hay que confirmarlo).
Respuesta: correcto, esos son
- [ ] D4. 🔴 Cómo se acepta una revisión en la wiki. Ver incoherencia I1.
Respuesta: Automaticamente, no se acepta.
- [ ] D5. 🔴 Nombre canónico: ¿renombrar la carpeta y el repo a `web-scrapper`, o solo cambiar el nombre en la documentación? Renombrar el repo afecta a remotos y referencias.
Respuesta: De momento no cambiar nombre hasta que no se haga la reestructuracion
- [ ] D6. 🔴 Ubicación de la matriz. Propongo `~/ecosystem/` con `media-server` dentro, pero mover la carpeta puede romper rutas absolutas (ver I3).
Respuesta: Identificar que rutas absolutas se pueden romper, porque vamos a crear una carpeta /projects (no ecosystem) con media-server dentro.
- [ ] D7. 🔴 Si los contenidos multimedia entran en la copia de seguridad (Fase 8).
Respuesta: No
- [ ] D8. 🟢 Investigar si Claude puede enviar peticiones desde el chat móvil y reanudar tareas cuando se acaban los tokens. Lo verifico en la documentación de Claude Code antes de diseñar nada.

## Fase 1 — Matriz `ecosystem`

- [ ] 1.1 🟢 Crear la estructura local: `README.md`, `CLAUDE.md` corto, `docs/` de procedimientos globales, `skills/` y `hooks/` (duda 1).
- [ ] 1.2 🔴 Crear el repo en GitHub. Es una acción visible fuera del equipo, así que la confirmas tú.
Respuesta: Intenta hacer el maximo trabajo local y prepara todas las tareas que necesitaras que yo haga en el mundo exterior.
- [ ] 1.3 🔴 Mover `media-server` dentro de la matriz y registrarlo como submódulo (ver I3). Antes hago la copia de seguridad de la Fase 8.
Respuesta: Intenta hacer el maximo trabajo local y prepara todas las tareas que necesitaras que yo haga en el mundo exterior.
- [ ] 1.4 🟡 Cambiar la URL de `control-panel` a SSH sin alias (duda 15). Compruebo con `git ls-remote`, pero depende de tu clave SSH por defecto.
Respuesta: Intenta hacer el maximo trabajo local y prepara todas las tareas que necesitaras que yo haga en el mundo exterior.
- [ ] 1.5 🟢 Documentar en el README la clonación con `git clone --recurse-submodules`.
- [ ] 1.6 🟢 Añadir a git `project-ecosystem-plan.md` y los `docs/` de web-scrapper-manager (duda 14). Hago el commit con el mensaje que indica la convención, sin hacer push.
- [ ] 1.7 🟢 Confirmar que `docker-compose.yml` queda en `media-server` (duda 4). No hay que mover nada.

## Fase 2 — Plantilla de proyecto `project-template`

- [ ] 2.1 🟢 `Dockerfile` multi-etapa, `docker-compose.yml` con valores por defecto y `.env.example`. Lo verifico con `docker compose up` en local.
- [ ] 2.2 🟢 Convertir el workflow de `control-panel` en workflow reutilizable (`workflow_call`) en `ecosystem-workflows`.
- [ ] 2.3 🟡 Probar el workflow en GitHub. Requiere hacer push, así que lo confirmas tú antes.
- [ ] 2.4 🟢 Pipeline de tests: lint, unitarios y e2e con Playwright. Está escrito y probado en local.
- [ ] 2.5 🔴 Activar la protección de rama que exige que los tests pasen antes del merge. Se hace en la interfaz de GitHub o con `gh api`, y lo confirmas tú.
Respuesta: Intenta hacer el maximo trabajo local y prepara todas las tareas que necesitaras que yo haga en el mundo exterior.
- [ ] 2.6 🟢 Plantillas de issue y PR (ver Fase 3).
- [ ] 2.7 🟢 Esqueleto de la página de wiki del proyecto (ver Fase 4).
- [ ] 2.8 🟢 `CLAUDE.md` corto (< 200 líneas). Los flujos largos van en skills.
- [ ] 2.9 🔴 Secretos de GitHub por proyecto: yo genero la lista de nombres necesarios (`ANTHROPIC_API_KEY`, claves de despliegue...). Los valores los introduces tú.
Respuesta: Intenta hacer el maximo trabajo local y prepara todas las tareas que necesitaras que yo haga en el mundo exterior.
- [ ] 2.10 🟢 Hook de filtrado de logs (ERROR/WARN) para Docker y Jellyfin, incluido como opcional en la plantilla. Lo pruebo con un log de ejemplo.

## Fase 3 — Flujo de features y bugfixes

- [ ] 3.1 🟢 Documentar el ciclo: **issue → análisis → plan → rama → implementación → tests → PR → revisión → merge → entrada en wiki**.
- [ ] 3.2 🟢 Plantilla de issue: contexto, criterios de OK (checklist verificable, con test cuando sea posible), alcance y fuera de alcance.
- [ ] 3.3 🟢 **Salvaguarda de análisis (respuesta 6):** antes de empezar, un paso comprueba que la issue tiene criterios de OK y alcance. Si no los tiene, comenta lo que falta y no inicia la tarea. Lo pruebo con issues bien y mal definidas.
- [ ] 3.4 🟢 Ramas `feat/<id>-<slug>` y `fix/<id>-<slug>`. Commits Conventional Commits con ID de tarea.
- [ ] 3.5 🟢 Cambios mínimos: el plan lista los ficheros a tocar. Un check compara los ficheros cambiados con esa lista.
- [ ] 3.6 🟢 Plantilla de PR con: enlace a la issue, criterios marcados, capturas, resumen para wiki y métricas de tokens.
- [ ] 3.7 🟢 Skills `/feature` y `/bugfix` en la matriz.
- [ ] 3.8 🟡 Disparo automático: issue con etiqueta → `claude-code-action` → rama nueva → PR en borrador. La primera ejecución la supervisas, porque consume tokens reales.
- [ ] 3.9 🟡 Reanudar la tarea cuando se acaban los tokens. Depende de D8. Si no es posible, la tarea queda en un estado documentado en la issue para continuarla a mano.
- [ ] 3.10 🔴 Disparo desde el chat móvil (respuesta 5). Requiere tu cuenta y tu configuración.
Respuesta: Vamos a usar la misma cuenta claude que usara el chat.
- [ ] 3.11 🟡 Revisión humana: obligatoria en todos los proyectos salvo la wiki, según D4. Ver I1.

## Fase 4 — Wiki (repo `wiki`, autohospedada)

- [ ] 4.1 🔴 Elegir herramienta (D1) y desplegarla en contenedor en tu servidor. Yo escribo el compose; el despliegue lo haces tú o me das acceso.
Respuesta: Intenta hacer el maximo trabajo local y prepara todas las tareas que necesitaras que yo haga en el mundo exterior.
- [ ] 4.2 🟢 Estructura por proyecto: `Explicación`, `Técnica` e `Historial`.
- [ ] 4.3 🟡 Historial automático: al hacer merge, un script añade una entrada con el enlace a la PR y las métricas. Necesita un token de la API de la wiki (🔴) y una prueba real (🟡).
- [ ] 4.4 🟢 Sección de métricas de tokens y de capturas por tarea.
- [ ] 4.5 🟢 CI/CD propio de la wiki, con el mismo flujo que el resto (respuesta 2).
- [ ] 4.6 🟡 Migrar `web-scrapper-manager/docs/` (duda 13): yo leo los ficheros y propongo qué conservar y cómo organizarlo. Tú decides qué se queda.
- [ ] 4.7 🟡 Botón de aceptación de revisión desde la wiki (respuesta 5). Depende de D4.
- [ ] 4.8 🟢 Portfolio: separar lo público (descripción, historial, capturas) de lo privado (IPs, rutas, configuración del servidor). Ver I4.

## Fase 5 — Métricas de tokens (solo tokens, respuesta 12)

- [ ] 5.1 🟢 Comprobar el formato de las transcripciones en `~/.claude/projects/` antes de depender de ellas.
- [ ] 5.2 🟡 Definir cómo etiquetar cada sesión con categoría (`desarrollo`, `documentación`, `revisión`, `diagnóstico`), proyecto y tarea. Propongo un identificador de tarea en el nombre de la sesión; lo revisas.
- [ ] 5.3 🟢 Script que agrega los datos y genera la tabla de la wiki por tarea y por proyecto.
- [ ] 5.4 🟢 Calcular por proyecto a partir de la distribución por tareas (respuesta 12).
- [ ] 5.5 🟡 Línea base de 1–2 semanas de uso normal. La recojo yo, pero el uso lo haces tú.
- [ ] 5.6 🟡 Aplicar las reglas de ahorro (`/clear`, Sonnet en tareas simples, sin equipos de agentes) y comparar con la línea base.

## Fase 6 — Piloto: web-scrapper

- [ ] 6.1 🔴 Resolver D5 (nombre) antes de tocar nada.
Respuesta: Intenta hacer el maximo trabajo local y prepara todas las tareas que necesitaras que yo haga en el mundo exterior.
- [ ] 6.2 🟢 Aplicar la plantilla: Dockerfile, CI, `CLAUDE.md`, página de wiki.
- [ ] 6.3 🟡 Ejecutar una tarea real de punta a punta con `ai-feature`. Revisas el PR y las métricas.
- [ ] 6.4 🟡 Criterio de salida: tests en verde, PR aprobada y mergeada por ti, entrada de wiki generada, métricas registradas. Solo entonces se pasa a la Fase 7.

## Fase 7 — Resto de proyectos

- [ ] 7.1 🟡 Wiki: migrar después de elegir herramienta (4.1) y validar el piloto.
- [ ] 7.2 🟡 Media Center (media-server): migrar y convertir los pendientes en tareas del flujo: descarga y calidad, subtítulos desincronizados, optimización LG OLED (respuesta 10). Son buenos primeros candidatos para el flujo automático. Para cada una, tú revisas la issue antes de que se dispare.
- [ ] 7.3 🟢 Web para ROL: crear desde la plantilla, sin migración.
- [ ] 7.4 🔴 Definir el alcance de la web ROL antes de implementarla.

## Fase 8 — Copias de seguridad (mejora "Copias de seguridad")

- [ ] 8.1 🟢 Script que copia a una carpeta separada en el mismo equipo: `.env` de cada proyecto, base de datos y uploads de la wiki, y configuraciones de los servicios. Aplica el método 3 (parar el contenedor antes de copiar, o usar la copia nativa de la aplicación).
- [ ] 8.2 🟡 Programar la ejecución con un timer de systemd o cron. Tocar el sistema lo revisas tú.
- [ ] 8.3 🟡 Prueba de restauración en una carpeta temporal, con cada mes.
- [ ] 8.4 🔴 Decidir si los contenidos multimedia entran en la copia (D7).
Respuesta: No entran
- [ ] 8.5 🟢 Dejar fuera de la copia las imágenes Docker y el código, que ya están reconstruibles desde el repo.

## Orden de ejecución

1. **Fase 0** — decisiones D1, D3, D5, D6, D7 y la investigación D8.
2. **Fase 8.1 y 8.3** — copia de seguridad antes de mover nada.
3. **Fase 1** — matriz, incluido el movimiento de `media-server`.
4. **Fase 2** — plantilla (2.1, 2.2, 2.4, 2.6, 2.8 primero).
5. **Fase 3** — flujo y salvaguardas.
6. **Fase 6** — piloto con web-scrapper.
7. **Fase 4 y 5** — wiki y métricas, en paralelo si hay tiempo.
8. **Fase 7** — resto de proyectos.

## Incoherencias y riesgos detectados

- **I1. Revisión humana frente a la wiki.** La mejora dice "aceptada salvo para wiki", pero la idea 5 habla de un botón de aceptación. ¿En la wiki Claude mergea sin revisión, o tú aceptas con un botón? Hay que decidirlo en D4.
- **I2. Wiki como portfolio frente a repos privados.** Si la wiki es pública, su contenido no puede incluir datos del servidor. La separación de la tarea 4.8 lo resuelve, pero la visibilidad hay que decidirla antes de publicar.
- **I3. Mover `media-server` puede romper rutas absolutas.** Hay que buscar en `media-stack.sh`, `docker-compose.yml`, cron y los servicios las referencias a `/home/ogavirt/media-server`. Esa búsqueda la hago yo (🟢); el movimiento lo confirmas tú (🔴).
- **I4. Documentación de la wiki y `docs/` de web-scrapper.** La tarea 4.6 depende de tu criterio sobre qué merece la pena conservar.
Respuesta: La documentacion la has generado tu asi que te dejo decidir.
- **I5. Reanudar tareas sin tokens.** Es una capacidad que no he verificado (D8). Si no existe, el plan se apoya en un estado documentado en la issue.
- **I6. Doble referencia a la wiki.** La v1 recomendaba docs-as-code; tu respuesta eligió wiki autohospedada. Esta v2 sigue tu respuesta.

## Resumen: qué puedo hacer solo y qué necesita tu revisión

**Puedo hacer sin supervisión (🟢):** la mayor parte de la plantilla, las plantillas de issue y PR, la salvaguarda de análisis, los skills, el hook de logs, el script de copias de seguridad, el script de métricas, la estructura de la wiki y la búsqueda de rutas absolutas. En todos ellos verifico el resultado con tests o con ejecuciones en local.

**Necesitan tu revisión (🟡):** cualquier cosa que haga push o que se ejecute contra la API real (CI en GitHub, disparo automático de IA, historial automático de la wiki), la programación de tareas del sistema, la migración de contenido de la wiki y la prueba del piloto.

**Necesitan tu decisión o acceso (🔴):** elegir la herramienta de wiki, crear repos en GitHub, mover `media-server`, renombrar el proyecto, configurar protección de ramas y secretos, desplegar la wiki en el servidor, y decidir la visibilidad y la copia multimedia.

---

# Estado de avance (actualizado 2026-12-21)

## Hecho (🟢 local, sin push)

| Tarea | Resultado | Dónde |
|---|---|---|
| 1.6 Añadir a git plan y docs | Hecho | `media-server` commit `71c2866` |
| 1.1 Estructura de la matriz | README, CLAUDE.md corto, docs (flujo, DoD, rutas I3, tareas manuales), carpetas `skills/` `hooks/` `scripts/` (vacías las dos primeras) | `~/projects` (commit `2434355`) |
| 1.4 URL de control-panel | `.gitmodules` sin alias SSH. **No verificado con `git ls-remote`** | `media-server` commit `5366d7d` |
| 1.5 README de clonación | Hecho | `~/projects/README.md` |
| 1.7 compose queda en media-server | Confirmado, sin cambios | — |
| I3 Rutas absolutas | Analizado: 7 volúmenes `~/media-server/...` en el compose, `MEDIA_SERVER_DIR` en `media-stack.sh`, textos en READMEs. Sin cron/systemd | `~/projects/docs/rutas-absolutas-i3.md` |
| 8.1 Script de copia | `scripts/backup.sh` (método 3, `--no-stop`, `--dry-run`) | `~/projects/scripts/` |
| 8.3 Prueba de restauración | `scripts/restore-test.sh`. Copia real hecha (300 MB) en `~/ecosystem-backups/`. `sqlite3` no instalado: integridad de la BD sin comprobar | idem |
| 8.5 Exclusiones | Imágenes Docker, código y multimedia fuera de la copia | `backup.sh` |
| 2.1 Dockerfile + compose + `.env.example` | Verificado: `docker compose up` → contenedor healthy | `~/projects/project-template` |
| 2.2 Workflows reutilizables | `docker-build`, `test`, `issue-guard`, `ai-task`. **No probados en GitHub** | `~/projects/ecosystem-workflows` |
| 2.4 Pipeline de tests | lint (secretos), unitario, e2e de humo: pasan en contenedor Node 22. Playwright no incluido | template |
| 2.6 Plantillas issue y PR | Hecho | template `.github/` |
| 2.7 Esqueleto de wiki | `explicacion`, `tecnica`, `historial` | template `wiki/` |
| 2.8 CLAUDE.md corto | Hecho | template |
| 2.10 Hook de logs | Script probado con log de ejemplo. **No registrado en settings** | template `.claude/hooks/` |
| 3.3 Salvaguarda de análisis | Escrita en `issue-guard.yml`. **No probada con issues reales** | ecosystem-workflows |

## Pendiente de hacer yo (🟢)

- 3.7 Skills `/feature` y `/bugfix`.
- 3.5 Check de "cambios mínimos" (ficheros del diff vs plan).
- 5.1 / 5.3 / 5.4 Métricas de tokens (formato de transcripciones, script, tabla por tarea y proyecto).
- 4.2 / 4.4 / 4.5 Estructura de la wiki propia (app web sin librerías, SQLite) y su CI.
- 4.8 Separación público/privado del portfolio.
- Preparar el cambio de rutas del compose y `media-stack.sh` (a relativas) para cuando muevas `media-server`.
- D8 Investigar reanudación de tareas sin tokens y petición desde el móvil.
- 6.2 Aplicar la plantilla a web-scrapper (sin renombrar hasta la reestructuración).
- 4.6 Leer `web-scrapper-manager/docs/` y proponer qué va a la wiki.

## Tareas tuyas (🔴 / 🟡)

1. 🔴 **Crear repos vacíos en GitHub:** `ecosystem`, `ecosystem-workflows`, `project-template` (marcar como *template repository*), `wiki`, y el repo remoto de `media-server`.
2. 🔴 **Comprobar acceso SSH** de tu clave por defecto: `git ls-remote git@github.com:DavidVerduin/media-stack-control-panel.git`.
3. 🔴 **Autor de los commits de `~/projects`:** usan el email placeholder `x@x`. Reescribir antes de subir: `git rebase --root --exec 'git commit --amend --reset-author --no-edit'`.
4. 🔴 **Mover `media-server`** a `~/projects/media-server`: repetir `backup.sh`, `./media-stack.sh stop`, mover, aplicar el cambio de rutas (yo lo preparo), `docker compose up -d`.
5. 🔴 **Registrar submódulos** en `~/projects`: `media-server`, `ecosystem-workflows`, `project-template`.
6. 🔴 **Subir (push)** los repos y 🟡 **probar los workflows en GitHub** (hasta entonces las referencias `DavidVerduin/ecosystem-workflows@main` no resuelven).
7. 🔴 **Secretos** `ANTHROPIC_API_KEY` por repo y **protección de rama** (tests obligatorios antes del merge).
8. 🟡 **Primera ejecución de `ai-feature`**: supervisar, consume tokens reales.
9. 🟡 **Programar la copia** (systemd timer o cron) tras revisar `backup.sh`; instalar `sqlite3` para el check de integridad.
10. 🟡 **Línea base de tokens** (1–2 semanas de uso normal) antes de aplicar las reglas de ahorro.
11. 🔴 **Desplegar la wiki** en el servidor cuando esté lista, y definir el alcance de la web de ROL.
12. 🟡 **Revisar** la propuesta de migración de docs de web-scrapper a la wiki.
