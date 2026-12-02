# Herramientas

Scripts propios para extraer, validar y reimportar los textos de *NieR Replicant* (PS3, `BLJM60223`). Los archivos del juego y los resultados temporales van siempre fuera del repo, en `../local/nier-replicant/`.

- `install.py` / `install.bat`: instalador para usuarios finales (acepta una imagen `.iso` descifrada de PS3, la carpeta del juego o `STABLE.SDAT` directamente; extrae los textos originales en memoria y genera una copia traducida sin tocar la original).
- `tools/build_exe.bat`: compila `build/exe/nier-replicant-esp-install.exe` en Windows usando PyInstaller en un entorno temporal aislado (incluye `translation/` y `cryptography`, sin archivos del juego).
- `tools/iso.py`: localizador puro en Python de `PS3_GAME/USRDIR/MEDIA/STABLE.SDAT` dentro de imágenes `.iso` descifradas de PS3 (ISO 9660 nivel 3 con soporte multi-extent >4 GiB y detección de `.iso` cifradas).
- `tools/sdat.py`: descifra, verifica (CMAC de cabecera, tabla de metadatos y bloques) y re-cifra contenedores PS3 SDAT v2 (`STABLE.SDAT`, 64 bits, con soporte de parcheo incremental por bloques de 16 KiB y `base_offset` para imágenes `.iso`).
- `tools/cpk.py`: lee y parchea archivos Criware CPK dentro de `STABLE.SDAT` (in-place cuando caben en su ranura alineada a 2048 bytes, o reubicando al final del contenido y actualizando `TOC` y `ETOC`).
- `tools/adapter.py`: adaptador del juego al formato común del kit (`export`, `import`, `roundtrip` y `patch-sdat`, con opción `--pseudo` para pseudolocalización y `--use-western-font` para usar la fuente latina compacta incluida en el disco).
- `tools/hooks.py`: chequeos específicos del proyecto para `loc.py check` (cobertura de glifos de `FONT_MAIN_JP.PS3.BIN`, exclusión de marcadores internos de desarrollo y prohibición de `\t`/`\r` dentro de celdas TSV).
