# Cambios

Una entrada por versión, de la más nueva a la más vieja (REPO.md del kit, «Versiones»). La web de las traducciones la muestra en «Cambios»: el título es la primera línea, y cada viñeta, un cambio. Sin spoilers.

## 0.9.3 — 2026-12-02

Instalador más limpio, sin archivos auxiliares.

- El instalador ya no crea el archivo temporal `install.json` junto al ejecutable.

## 0.9.2 — 2026-12-02

Ajuste de nombre de salida para imágenes `.dec.iso` en el instalador.

- El instalador ahora conserva la extensión compuesta al nombrar la copia traducida (`NOMBRE (Español).dec.iso` en lugar de `NOMBRE.dec (Español).iso`).

## 0.9.1 — 2026-12-02

Soporte directo para imágenes `.iso` descifradas de PS3 en el instalador.

- El instalador (`nier-replicant-esp-install.exe` e `install.py`) ahora parchea directamente imágenes `.iso` descifradas (`*.iso` / `*.desc.iso`) creando al lado `NOMBRE (Español).iso` sin modificar la original, además de seguir aceptando carpetas descomprimidas y `STABLE.SDAT`.
- Compactación local en `STABLE.SDAT` para mantener exactamente el mismo tamaño original byte a byte (0 archivos reubicados), compatible con ISO 9660 nivel 3 (multi-extent >4 GiB), RPCS3 y PS3 con CFW/HEN.

## 0.9.0 — 2026-12-02

Primera versión de prueba (beta).

- Todo el juego en español (14.615 líneas: interfaz, objetos y equipo, lugares, historia y misiones secundarias), todavía en prueba en el juego.
- Instalador autónomo para Windows (`nier-replicant-esp-install.exe`) y script multiplataforma (`install.py`) que generan una copia traducida sin modificar la original.
