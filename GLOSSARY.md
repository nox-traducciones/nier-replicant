# Glosario

Términos fijos de la traducción. La guía de estilo está en [STYLE.md](STYLE.md).

## Reglas

- **G-1** Los términos compartidos con *NieR Replicant ver.1.22474487139* (Steam) llevan siempre el nombre oficial en español de esa versión, también cuando el texto japonés de PS3 presente variantes menores (`DECISIONS 2026-12-02`). [IVA]
- **G-2** Lo propio de la versión de PS3 que no tenga equivalente en *ver. 1.22* se decide aquí. Hasta que esté decidido, va a [PENDING.md](PENDING.md) con una propuesta. [IVA]
- **G-3** Un término de esta tabla se usa igual en todo el juego. `loc.py check` avisa cuando el original lo tiene y la traducción no (`glosario`). [Encargo §6]

## Cómo se arma

1. El terminólogo revisa los candidatos (de *ver. 1.22* y del sistema de PS3) y propone las filas: *oficial* si viene de *ver. 1.22*, o *por decidir* si es propio de PS3.
2. Las filas aprobadas entran a las tablas de abajo. Lo que requiere verificación en pantalla o decisión queda en [PENDING.md](PENDING.md).

## Términos

Por sección. *Oficial* (G-1) o *decidido* por el usuario (G-2), con fecha. La primera columna es el original en japonés; `loc.py` lee toda tabla cuya cabecera empiece por `| Japonés |`.

### Personajes

| Japonés | Español | Fuente | Nota |
|---|---|---|---|
| 白の書 | Grimoire Weiss | Oficial (ver. 1.22, 2026-12-02) | Grimorio aliado. Si se abrevia (`シロ`), ver convenciones fuera de tabla. |
| 黒の書 | Grimoire Noir | Oficial (ver. 1.22, 2026-12-02) | Grimorio antagonista. |
| ヨナ | Yonah | Oficial (ver. 1.22, 2026-12-02) | Personaje principal. Aviso G-3: `サヨナラ` contiene `ヨナ` (revisar excepción si aparece). |
| カイネ | Kainé | Oficial (ver. 1.22, 2026-12-02) | Personaje principal. |
| エミール | Emil | Oficial (ver. 1.22, 2026-12-02) | Personaje principal. |
| デボル | Devola | Oficial (ver. 1.22, 2026-12-02) | Personaje de la aldea. |
| ポポル | Popola | Oficial (ver. 1.22, 2026-12-02) | Personaje de la aldea. |
| フィーア | Fyra | Oficial (ver. 1.22, 2026-12-02) | Personaje de Fachada. |
| 仮面の王子 | Príncipe de Fachada | Oficial (ver. 1.22, 2026-12-02) | Título en Fachada; va antes que `仮面の王`. |
| 仮面の王 | Rey de Fachada | Oficial (ver. 1.22, 2026-12-02) | Gobernante de Fachada. |
| 仮面の副官 | Consejero | Oficial (ver. 1.22, 2026-12-02) | Etiqueta de hablante en Fachada. |
| 仮面の人 | Persona enmascarada | Oficial (ver. 1.22, 2026-12-02) | Etiqueta fija de hablante; admite plural. |
| 仮面の兵士 | Soldado enmascarado | Oficial (ver. 1.22, 2026-12-02) | Etiqueta fija de hablante; admite plural. |
| Ｐ３３ | P-33 | Oficial (ver. 1.22, 2026-12-02) | Enemigo/máquina. |
| テュラン | Tyrann | Oficial (ver. 1.22, 2026-12-02) | Nombre propio de personaje. |
| グレーテル | Gretel | Oficial (ver. 1.22, 2026-12-02) | Nombre propio de enemigo. |
| 魔王 | Señor de las sombras | Oficial (ver. 1.22, 2026-12-02) | «sombras» en minúscula en el oficial; enmascarado dentro de `魔王の城`. |
| 防衛システム | Sistema de defensa | Oficial (ver. 1.22, 2026-12-02) | Etiqueta de hablante/sistema. |

### Lugares

| Japonés | Español | Fuente | Nota |
|---|---|---|---|
| 東京 | Tokio | Oficial (ver. 1.22, 2026-12-02) | Nombre propio de ciudad. |
| 北平原 | Llanuras del norte | Oficial (ver. 1.22, 2026-12-02) | Zona; minúscula en texto corrido (E-59). |
| 南平原 | Llanuras del sur | Oficial (ver. 1.22, 2026-12-02) | Zona; minúscula en texto corrido (E-59). |
| 東街道 | Carretera del este | Oficial (ver. 1.22, 2026-12-02) | Zona; minúscula en texto corrido (E-59). |
| 仮面の街 | Fachada | Oficial (ver. 1.22, 2026-12-02) | Ciudad del desierto. |
| 仮面の墓地 | Cementerio de Fachada | Oficial (ver. 1.22, 2026-12-02) | Etiqueta de mapa. |
| 砂漠入口 | Entrada al desierto | Oficial (ver. 1.22, 2026-12-02) | Etiqueta de mapa. |
| 砂漠の井戸 | Pozo de arena | Oficial (ver. 1.22, 2026-12-02) | Marcador de mapa. |
| 砂の神殿　大広間 | Templo Árido: sala principal | Oficial (ver. 1.22, 2026-12-02) | Subzona de mapa. |
| 砂の神殿 | Templo Árido | Oficial (ver. 1.22, 2026-12-02) | Zona. |
| 石の神殿への裏道 | Santuario Perdido: Camino tra. | Oficial (ver. 1.22, 2026-12-02) | Etiqueta abreviada de mapa. |
| 石の神殿　屋上 | Santuario Perdido: tejado | Oficial (ver. 1.22, 2026-12-02) | Subzona de mapa. |
| 石の神殿　裏口 | Santuario Perdido: entrada trasera | Oficial (ver. 1.22, 2026-12-02) | Subzona de mapa. |
| 石の神殿　1F | Santuario Perdido: primer piso | Oficial (ver. 1.22, 2026-12-02) | Subzona de mapa. |
| 石の神殿　2F | Santuario Perdido: segundo piso | Oficial (ver. 1.22, 2026-12-02) | Subzona de mapa. |
| 石の神殿　3F | Santuario Perdido: tercer piso | Oficial (ver. 1.22, 2026-12-02) | Subzona de mapa. |
| 石の神殿　祭壇の間 | Santuario Perdido: altar | Oficial (ver. 1.22, 2026-12-02) | Subzona de mapa. |
| 石の神殿　周囲 | Santuario Perdido: exterior | Oficial (ver. 1.22, 2026-12-02) | Subzona de mapa. |
| 石の神殿 | Santuario Perdido | Oficial (ver. 1.22, 2026-12-02) | Zona. |
| 海岸の街 | Ciudad Costera | Oficial (ver. 1.22, 2026-12-02) | Ciudad costera. |
| ロボット山　付近 | Chatarrería: exterior | Decidido (ver. 1.22, 2026-12-02) | Adopta `ロボット山　外部` de ver. 1.22 (`DECISIONS 2026-12-02`). |
| ロボット山　1F | Chatarrería: primer piso | Oficial (ver. 1.22, 2026-12-02) | Subzona de mapa. |
| ロボット山　2F | Chatarrería: segundo piso | Oficial (ver. 1.22, 2026-12-02) | Subzona de mapa. |
| ロボット山　B1F | Chatarrería: sótano 1 | Oficial (ver. 1.22, 2026-12-02) | Subzona de mapa. |
| ロボット山　B2F | Chatarrería: sótano 2 | Oficial (ver. 1.22, 2026-12-02) | Subzona de mapa. |
| ロボット山　最深部 | Chatarrería: profundidades | Oficial (ver. 1.22, 2026-12-02) | Subzona de mapa. |
| ロボット山　兵器試験場 | Chatarrería: zona de prueba de armas | Oficial (ver. 1.22, 2026-12-02) | Subzona de mapa. |
| ロボット山 | Chatarrería | Oficial (ver. 1.22, 2026-12-02) | Zona. |
| 洋館　書庫 | Mansión: estudio | Oficial (ver. 1.22, 2026-12-02) | Subzona de mapa. |
| 洋館 | Mansión | Oficial (ver. 1.22, 2026-12-02) | Zona; minúscula en texto corrido (E-59). |
| 地下施設 1 | Instalaciones subterráneas: sótano 1 | Oficial (ver. 1.22, 2026-12-02) | Subzona de mapa. |
| 地下施設 2 | Instalaciones subterráneas: sótano 2 | Oficial (ver. 1.22, 2026-12-02) | Subzona de mapa. |
| 地下施設 3 | Instalaciones subterráneas: sótano 3 | Oficial (ver. 1.22, 2026-12-02) | Subzona de mapa. |
| 地下施設 最深部 | Instalaciones subterráneas: profundidades | Oficial (ver. 1.22, 2026-12-02) | Subzona de mapa. |
| 地下施設 | Instalaciones subterráneas | Oficial (ver. 1.22, 2026-12-02) | Zona. |
| 崖の村 | Nido del Águila | Oficial (ver. 1.22, 2026-12-02) | Poblado. |
| 神話の森 | Bosque de las Leyendas | Oficial (ver. 1.22, 2026-12-02) | Zona. |
| 魔王の城 1 | Castillo del Señor de las sombras 1 | Oficial (ver. 1.22, 2026-12-02) | Subzona de mapa. |
| 魔王の城 2 | Castillo del Señor de las sombras 2 | Oficial (ver. 1.22, 2026-12-02) | Subzona de mapa. |
| 魔王の城 3 | Castillo del Señor de las sombras 3 | Oficial (ver. 1.22, 2026-12-02) | Subzona de mapa. |
| 魔王の城 4 | Castillo del Señor de las sombras 4 | Oficial (ver. 1.22, 2026-12-02) | Subzona de mapa. |
| 魔王の城 | Castillo del Señor de las sombras | Oficial (ver. 1.22, 2026-12-02) | Zona; enmascara a `魔王`. |
| 兄弟の店 | Armería de los hermanos | Oficial (ver. 1.22, 2026-12-02) | Tienda de Chatarrería. |

### Magias y sistema

| Japonés | Español | Fuente | Nota |
|---|---|---|---|
| 黒の弾 | Explosión oscura | Oficial (ver. 1.22, 2026-12-02) | Verso sellado. |
| 黒の幻影 | Fantasma oscuro | Oficial (ver. 1.22, 2026-12-02) | Verso sellado. |
| 黒の手 | Mano oscura | Oficial (ver. 1.22, 2026-12-02) | Verso sellado. |
| 黒の槍 | Lanza oscura | Oficial (ver. 1.22, 2026-12-02) | Verso sellado. |
| 黒の旋舞 | Remolino oscuro | Oficial (ver. 1.22, 2026-12-02) | Verso sellado. |
| 黒の暴食 | Voracidad oscura | Oficial (ver. 1.22, 2026-12-02) | Verso sellado. |
| 黒の轟壁 | Muro oscuro | Oficial (ver. 1.22, 2026-12-02) | Verso sellado. |
| 黒の処刑 | Ejecución oscura | Oficial (ver. 1.22, 2026-12-02) | Verso sellado. |
| 封印されし言葉 | Verso sellado | Oficial (ver. 1.22, 2026-12-02) | Conjunto de magias (acepta plural «Versos sellados»). |
| Word Edit | Editar palabras | Oficial (ver. 1.22, 2026-12-02) | Opción del menú principal. |
| ワード一覧 | Lista de palabras | Oficial (ver. 1.22, 2026-12-02) | Submenú de Palabras. |
| ワード収集率 | Colección de palabras: | Oficial (ver. 1.22, 2026-12-02) | Etiqueta fija de porcentaje en UI. |
| ワード | Palabra | Oficial (ver. 1.22, 2026-12-02) | Término de sistema (acepta plural «Palabras»). |
| 体術 | Artes marciales | Oficial (ver. 1.22, 2026-12-02) | Categoría de habilidades físicas. |
| ノックバック耐久度 | Resistencia de guardia | Decidido (ver. 1.22, 2026-12-02) | Adopta `ガード耐久度` de ver. 1.22 (`DECISIONS 2026-12-02`). |
| 魔法消費量 | Coste de PM | Decidido (ver. 1.22, 2026-12-02) | Adopta `MP消費量` de ver. 1.22; enmascara a `魔法` (`DECISIONS 2026-12-02`). |
| 魔法攻撃力 | Poder mágico | Oficial (ver. 1.22, 2026-12-02) | Estadística en menú; enmascara a `魔法`. |
| 魔法防御力 | Defensa mágica | Oficial (ver. 1.22, 2026-12-02) | Estadística en menú; enmascara a `魔法`. |
| 魔法 | Magia | Oficial (ver. 1.22, 2026-12-02) | Categoría/sistema (`term_rx` acepta «mágico/a»). |
| アーマーブレイク攻撃力 | Ruptura de armadura | Oficial (ver. 1.22, 2026-12-02) | Estadística de Palabras/sistema. |
| ガードブレイク攻撃力 | Ruptura de guardia | Oficial (ver. 1.22, 2026-12-02) | Estadística de Palabras/sistema. |
| 腕力 | Fuerza física | Oficial (ver. 1.22, 2026-12-02) | Estadística de Palabras/sistema. |
| 物理防御力 | Defensa física | Oficial (ver. 1.22, 2026-12-02) | Estadística de Palabras/sistema. |
| 経験値アップ | Tasa de EXP | Oficial (ver. 1.22, 2026-12-02) | Efecto de Palabra. |
| アイテムドロップ率 | Tasa de aparición de objetos | Oficial (ver. 1.22, 2026-12-02) | Efecto de Palabra. |
| MP回復量アップ | Tasa de recuperación de PM | Oficial (ver. 1.22, 2026-12-02) | Efecto de Palabra. |
| HP吸収 | Extraer PV | Oficial (ver. 1.22, 2026-12-02) | Efecto especial de Palabra. |
| MP吸収 | Extraer PM | Oficial (ver. 1.22, 2026-12-02) | Efecto especial de Palabra. |
| セーブポイント | Punto de guardado | Oficial (ver. 1.22, 2026-12-02) | Marcador/sistema de guardado. |
| カレントマップ | Mapa local | Oficial (ver. 1.22, 2026-12-02) | Etiqueta de menú/mapa. |
| ワールドマップ | Mapamundi | Oficial (ver. 1.22, 2026-12-02) | Etiqueta de menú/mapa. |
| カレントクエスト | Misión actual | Oficial (ver. 1.22, 2026-12-02) | Etiqueta de menú. |
| 回復アイテム | Objetos de recuperación | Oficial (ver. 1.22, 2026-12-02) | Pestaña de inventario. |
| だいじなもの | Objetos clave | Oficial (ver. 1.22, 2026-12-02) | Pestaña de inventario. |
| 記録帳 | Documentos | Oficial (ver. 1.22, 2026-12-02) | Pestaña de menú. |
| コスチューム | Vestimenta | Decidido (ver. 1.22, 2026-12-02) | Etiqueta UI PS3 alineada con ver. 1.22 (`DECISIONS 2026-12-02`). |
| ノーマル | Estándar | Decidido (ver. 1.22, 2026-12-02) | Etiqueta UI PS3 alineada con `通常` de ver. 1.22 (`DECISIONS 2026-12-02`). |
| Donload Content | Contenido descargable | Decidido (ver. 1.22, 2026-12-02) | Corrige errata de PS3 y adopta ver. 1.22 (`DECISIONS 2026-12-02`). |

### Objetos, trasfondo y enemigos clave

| Japonés | Español | Fuente | Nota |
|---|---|---|---|
| 子マモノ | Sombra joven | Oficial (ver. 1.22, 2026-12-02) | Variante de enemigo/hablante; va antes que `マモノ`. |
| 母マモノ | Sombra madre | Oficial (ver. 1.22, 2026-12-02) | Variante de enemigo/hablante; va antes que `マモノ`. |
| マモノ | Sombra | Oficial (ver. 1.22, 2026-12-02) | Enemigo fijo; incluye plural «Sombras». |
| 傾奇者 | Kabuki | Oficial (ver. 1.22, 2026-12-02) | Vestimenta descargable. |
| 鎧武者 | Samurái | Oficial (ver. 1.22, 2026-12-02) | Vestimenta descargable. |
| 記憶1 | Recuerdo 1 | Oficial (ver. 1.22, 2026-12-02) | Archivo clave. |
| 記憶2 | Recuerdo 2 | Oficial (ver. 1.22, 2026-12-02) | Archivo clave. |
| 記憶3 | Recuerdo 3 | Oficial (ver. 1.22, 2026-12-02) | Archivo clave. |
| 届かぬ手紙 | Carta a un amante | Decidido (ver. 1.22, 2026-12-02) | Título de misión alineado con ver. 1.22 (`DECISIONS 2026-12-02`). |
| ジョンの薬草 | Hierbas de Max | Oficial (ver. 1.22, 2026-12-02) | Objeto de misión; va antes que `薬草`. |
| 薬草 | planta medicinal | Oficial (ver. 1.22, 2026-12-02) | Objeto curativo (acepta plural «plantas medicinales»). |
| 月の涙 | Lágrima lunar | Oficial (ver. 1.22, 2026-12-02) | Flor (acepta plural «Lágrimas lunares»). |
| 黒文病 | necrosis rúnica | Oficial (ver. 1.22, 2026-12-02) | Enfermedad del mundo del juego. |
| 白塩化症候群 | síndrome de cloración blanca | Oficial (ver. 1.22, 2026-12-02) | Término de documentos/trasfondo. |
| ゲシュタルト計画 | proyecto Gestalt | Oficial (ver. 1.22, 2026-12-02) | Enmascara a `ゲシュタルト`. |
| ゲシュタルト | Gestalt | Oficial (ver. 1.22, 2026-12-02) | Término de trasfondo (acepta plural). |
| レプリカント | replicante | Oficial (ver. 1.22, 2026-12-02) | Término de trasfondo (acepta plural). |
| イニシエの歌 | Canción de los ancestros | Oficial (ver. 1.22, 2026-12-02) | Canción dentro del mundo del juego. |
| レギオン | Legión | Oficial (ver. 1.22, 2026-12-02) | Denominación en documentos/trasfondo. |
| 忠誠のケルベロス | Cancerbero fiel | Oficial (ver. 1.22, 2026-12-02) | Nombre de fragmento de llave. |
| 機械の理 | La ley de la robótica | Oficial (ver. 1.22, 2026-12-02) | Nombre de fragmento de llave. |
| 記憶する樹 | El árbol de la memoria | Oficial (ver. 1.22, 2026-12-02) | Nombre de fragmento de llave. |
| ６号 | Número 6 | Oficial (ver. 1.22, 2026-12-02) | Denominación en archivos/historia. |
| ７号 | Número 7 | Oficial (ver. 1.22, 2026-12-02) | Denominación en archivos/historia. |

## Convenciones de referencia (fuera de G-3 automático)

No llevan cabecera `| Japonés |` para evitar falsos positivos en `loc.py check` (etiquetas con `<NIER>` o palabras de 1–2 caracteres):

- **Protagonista y lugares con código:** `ニーア` → `<NIER>`; `<NIER>の村` → `Aldea de <NIER>` (`aldea de <NIER>` en texto corrido, E-59); `<NIER>の村図書館` → `Biblioteca de la aldea de <NIER>`.
- **Apodos breves:** `シロ` → `Weiss`; `クロ` → `Noir`.
- **Etiquetas fijas de menú y estados:** `HP` → `PV`, `MP` → `PM`, `混乱` → `Confusión`, `毒` → `Veneno`, `弱体化` → `Debilitación`, `麻痺` → `Paralizar`, `図書館` → `Biblioteca`, `砂漠` → `Desierto`, `ポスト` → `Oficina de correos` (mapa) / `buzón` (diálogo), `船着場` → `Muelles`.
