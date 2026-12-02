# Reglas técnicas

Lo que el juego necesita para que el texto no se rompa. Cada regla tiene un número para citarla, y la mayoría la controla `loc.py check` (el chequeo va entre paréntesis). Salen de la prueba técnica sobre *NieR Replicant* (PS3, `BLJM60223`, `APP_VER 01.00`) y de la sección 8 del encargo: una traducción nunca puede romper el archivo.

## Estructura de archivos (PS3)

- Todos los textos en ejecución viven dentro de `PS3_GAME/USRDIR/MEDIA/STABLE.SDAT` (contenedor PS3 SDAT v2 con flags `0x0100000c`, bloques de 16 KiB sin compresión, `4.368.319.440` bytes descifrados), que encapsula un archivo Criware **CPK** (`Align = 2048`, 6.049 entradas).
- Los **112 archivos de texto** que usa la versión japonesa están sin compresión en UTF-8 (sin BOM), en formato TSV con separador de fila CRLF (`\r\n`) y saltos de línea internos en LF (`\n`):
  - `TEXT/NIER_TEXT.TXD` (5 columnas: `ID`, `JP`, `EN`, `FR`, `DE`; se edita la columna 1).
  - `TEXT/TALK_TEXT/TALKER_NAME.PS3.TND` (5 columnas: `ID`, `JP`, `EN`, `FR`, `DE`; se edita la columna 1).
  - `TEXT/INFO_TEXT/INFOWINDOW.JA.INW` (14 columnas; título en col. 12 y cuerpo en col. 13).
  - `TEXT/RADIO_TEXT/RADIO_A.JA.RAW` y `RADIO_B.JA.RAW` (12 columnas; texto en col. 11).
  - `TEXT/TALK_TEXT/TALK_{A,B,C,D,COMMON}.JA.PS3.TKD` (16 columnas; texto en col. 15).
  - `TEXT/CAPTION_TEXT/CAPTION_SCRIPT.JA.PS3.CAP` y 101 archivos `EVENT/CAPTION/*.JA.PS3.CAP` (10 columnas; texto en col. 9).
- Los archivos `2D/*.2DV` contienen solo textos de maquetación que el motor sobreescribe en ejecución con `NIER_TEXT.TXD`.
- El adaptador (`tools/adapter.py`) verifica ida y vuelta 100 % idéntica byte a byte en los 112 archivos, y `tools/cpk.py` + `tools/sdat.py` parchean `STABLE.SDAT` re-cifrando únicamente los bloques de 16 KiB modificados.

## Códigos y saltos

- **T-1** Los códigos y etiquetas quedan intactos y en el mismo orden que en el original (`codes` en `loc.json`: `<[^>\r\n\t]+>` y `%%`). Nunca se insertan tabuladores (`\t`) ni retornos de carro (`\r`) dentro del texto porque rompen las columnas o filas del TSV (`hooks.check`: `tsv_delimitador`). (`codigos`)
  - `<NIER>`, `<ITEM>`, `<NUM>`, `<QUEST>`, `<TEXT>`, `<WORD_EDIT>`, `<TUTORIAL>`: variables insertadas por el motor (nombre del protagonista, objeto, cantidad, misión).
  - `<ICON=N>`: iconos de botones de PS3 (en *ver. 1.22* vienen como `\x01` + carácter y deben convertirse de vuelta al `<ICON=N>` correspondiente de PS3).
  - `<STOP>`, `<PAGE>`, `<WAIT=...>`, `<DEC_1>`, `<CANCEL=...>`: pausas, paginación y control del cuadro de diálogo.
  - `<LIST=N>...</LIST>`, `<ALT=...>...</ALT>`, `<@ALT=...>`: opciones de respuesta y ramificaciones.
  - `<CB=...>`: llamadas a scripts del juego (audio, animaciones, misiones, mapas); nunca deben modificarse ni omitirse.
  - `<FONT=ITALIC>...</FONT>`: cursiva.
  - `%%`: signo de porcentaje escapado en cadenas formateadas.
- **T-2** Saltos de línea: `fixed_break` queda en `null`. Los archivos usan `\n` (LF) dentro de las celdas TSV; el motor no exige conservar la posición exacta de los saltos del japonés, sino respetar los saltos que la traducción necesite para caber en pantalla (T-3). En la traducción importada de *ver. 1.22* se conservan sus saltos originales salvo que la prueba en RPCS3 muestre desbordes.

## Espacio

- **T-3** La caja: ningún renglón puede salirse de los cuadros de diálogo, subtítulos o menús en PS3.
  - En la prueba de pseudolocalización en RPCS3, los diálogos centrados de dos líneas largas, pantallas de carga, menús de opciones, radiales y avisos en pantalla caben sin desbordes.
  - La ficha de armas tiene columnas estrechas para etiquetas de estadísticas (`攻撃力`, `魔力`, `重量`, `Lv.`) y símbolos unitarios (`％`, `＋`, `−`): las etiquetas deben mantenerse breves y los símbolos en un solo carácter para evitar solapamientos con los valores numéricos.
  - Si la fuente japonesa (`FONT_MAIN_JP.PS3.BIN`) resulta demasiado ancha para el español, el propio disco incluye `FONT/FONT_MAIN.PS3.BIN` + `FONT/FONT_VRAM.PS3.BIN` (fuente latina proporcional ~20 % más compacta, usada en las versiones occidentales), sustituible con `--use-western-font`.
- **T-4** No hay límite duro de bytes por celda en los archivos TSV (UTF-8, longitud variable); si un archivo reconstruido supera su ranura original de 2048 bytes en el CPK, `tools/cpk.py` lo reubica al final del contenido y actualiza `TOC`, `ETOC` y `STABLE.SDAT` automáticamente.

## Caracteres

- **T-5** Solo se usan caracteres presentes en la fuente TNOF de PS3 (`FONT/FONT_MAIN_JP.PS3.BIN` y `FONT/FONT_MAIN.PS3.BIN`, ambas con exactamente el mismo repertorio no-CJK). (`hooks.missing_chars`: `caracteres`)
  - Ambas fuentes incluyen nativamente todo ASCII y el bloque Latin-1 completo (`U+00A0`–`U+00FF`): **`á é í ó ú ü ñ Á É Í Ó Ú Ü Ñ ¿ ¡ « » º ª ç Ç`**, además de `—` (`U+2014`), `…` (`U+2026`), `‘’` y `“”`.
  - Verificado en RPCS3 mediante pseudolocalización: los glifos españoles (`¡ ¿ á é í ó ú ñ ? !`), variables (`<NIER>`) e iconos de botones (`<ICON=N>`) se renderizan nítidamente sin glifos faltantes ni roturas de cuadro.
  - No incluye la semirraya `–` (`U+2013`); si aparece, se sustituye por `-` o `—`.

## Qué se traduce

- **T-6** Se excluyen mediante `hooks.excluded` los 156 marcadores de relleno sin usar en `TEXT/NIER_TEXT.TXD` (`レベル１武器説明`..`レベル４武器説明`, `貴重品５０`..`６２`, `貴重品の説明５０`..`６２`, `メモの文章６１`..`６３` y el símbolo aislado `×`) y las 162 líneas de glifos crípticos literales `〆☆＠＆％＊※` (intraducibles en todos los idiomas oficiales de *ver. 1.22*).
- **T-7** Solo se exportan y traducen las columnas de texto visible para el jugador; los IDs numéricos, etiquetas internas (`EID_*`, `SEID_*`, `IN_EID_*`, `NV_ID_*`), marcas de tiempo y columnas de idiomas no usados no se tocan.
- **T-8** Toda línea no excluida se traduce completa: ninguna queda vacía, igual al original japonés ni con texto japonés sin traducir mezclado. (`vacia`, `sin_traducir`, `japones_mezclado`)
