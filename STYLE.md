# Guía de estilo

Reglas de traducción de este juego. Cada regla tiene un número para que los revisores la citen en sus hallazgos. Las reglas técnicas (códigos, saltos, cajas, bytes, caracteres) están en [TECH.md](TECH.md) y los términos fijos, en [GLOSSARY.md](GLOSSARY.md).

**Alcance en este proyecto:** todo texto que tenga correspondencia en *NieR Replicant ver.1.22474487139* (Steam) se porta al 100 % sin modificar, salvo ajustes estrictamente técnicos exigidos por la versión de PS3 ([TECH.md](TECH.md)). Las reglas de esta guía aplican únicamente a las líneas que haya que traducir desde cero por no existir en *ver. 1.22*. [DECISIONS 2026-12-02]

Al final de cada regla se indica de dónde sale:
- **[Encargo §N]**: el encargo de 11 secciones, cuyo resumen está en el METHOD.md del kit.
- **[THL]**: la guía de estilo de The Hundred Line.
- **[IVA]**: una decisión del usuario en *SMT IV: Apocalypse*, que vale para cualquier juego.
- **[PLAN]** o **[DECISIONS fecha]**: una decisión de este proyecto.

Aquí no se agrega ninguna regla sin fuente. Los números borrados de la base del kit (`E-10` a `E-13`, correspondientes al español neutro) quedan libres y no se reutilizan.

## Base

- **E-1** Todo texto presente en *NieR Replicant ver.1.22474487139* (Steam) se toma tal cual de su traducción oficial al español (emparejando desde su japonés original) sin modificarlo. Solo las líneas que no existan en *ver. 1.22* se traducen desde el japonés original de PS3, frase por frase, con el mismo sentido y manteniendo el español de España (es-ES), el tono y la terminología de *ver. 1.22*. [DECISIONS 2026-12-02]
- **E-2** Naturalidad antes que literalidad. Fidelidad: no se añade ni se quita información. Calidad literaria: ritmo, sin repeticiones y sin sinónimos artificiales. [Encargo §1]
- **E-3** No se agregan palabras que el original no dice. Si el original no lo dice y el español no lo necesita, no se añade. [THL]
- **E-4** Se lee el contexto: quién habla, a quién y qué pasó antes. Si algo es ambiguo, se señala; nunca se inventa contexto. [Encargo §7]
- **E-5** Se cambia solo con motivo: error, literalidad, artificialidad, fluidez, intención, localización, inconsistencia o género. Lo que ya está bien se deja, y no se inventan errores para justificar un cambio. [Encargo §10, §11]

## Localización y voz

- **E-20** Modismos, juegos de palabras, humor, sarcasmo, referencias culturales e insultos llevan un equivalente natural; no se conserva lo literal por fidelidad a las palabras. [Encargo §2] [THL]
- **E-21** Cada personaje habla como en el original y en coherencia con su voz oficial en *ver. 1.22*: formalidad, vocabulario, humor, trato y peculiaridades. Lo de cada uno está en su ficha ([characters/](characters)). [Encargo §3] [DECISIONS 2026-12-02]
- **E-22** Los tics van según el original: cortes, tartamudeos, jerga, muletillas y groserías. Las groserías no se suavizan ni se intensifican: igualan la intensidad del original. [THL]
- **E-23** Frases delicadas (juegos de palabras, muletillas, referencias, acertijos): se traducen desde el original con una solución provisional y se anotan en [PENDING.md](PENDING.md). No se agregan datos que el original no tiene. [THL]

## Trato

- **E-30** El trato (*tú*, *usted*, *vosotros*) sigue la relación oficial de los personajes en *ver. 1.22* y su ficha ([characters/](characters)). [THL] [DECISIONS 2026-12-02]
- **E-31** Los honoríficos japoneses (*-san*, *-sama*, *-kun*, *-chan*, *-sensei*, *-senpai*, *-dono*) no se conservan: el respeto pasa al trato (E-30), a un tratamiento en español o al nombre solo, según *ver. 1.22* y la ficha. [THL]

## Género

- **E-40** Género y concordancia, con prioridad máxima:
  - Se revisan artículos, adjetivos, pronombres y participios.
  - El género no se deduce por el nombre ni se asume masculino.
  - Si hay duda, la línea queda pendiente.

  [Encargo §4]
- **E-41** Si una misma línea la dicen personajes de distinto género, no puede marcar el género de quien habla: *¡Qué cansancio!*, no *Estoy cansado*. [IVA]
- **E-42** Los nombres que el juego inserta (personaje, objeto, cantidad) van sin artículo ni participios con género, con fórmulas como *Obtienes: X*. [IVA]

## Gramática y formato

- **E-50** Gramática, ortografía, puntuación, mayúsculas, tiempos y preposiciones según las convenciones actuales del español (es-ES, coherente con *ver. 1.22*); se evitan las construcciones posibles pero poco naturales. [Encargo §5] [DECISIONS 2026-12-02]
- **E-51** *y* → *e* ante el sonido /i/ (*e iglesia*, *e hijo*); *o* → *u* ante /o/ (*u otro*), también al inicio de la oración. [THL]
- **E-52** Signos de apertura obligatorios: `¿` y `¡`. Si la línea continúa una frase de la anterior (empieza en minúscula), el signo de apertura va en la anterior. [THL]
- **E-53** `?!` del original → `¡¿...?!`. Varios signos de cierre llevan la misma cantidad de apertura: `¡¡FUERA!!`. [THL]
- **E-54** Puntos suspensivos: tres puntos `...`, sin espacio antes. Sin espacios dobles ni espacio antes de un signo. [THL]
- **E-55** Tartamudeo: `P-Por favor`, con la mayúscula repetida si la palabra la lleva. [THL]
- **E-56** Gritos en MAYÚSCULAS, como el original. [THL]
- **E-57** Porcentajes y formatos numéricos: siguen la convención de *ver. 1.22*. [DECISIONS 2026-12-02]
- **E-58** Comillas donde el original las usa para una cita: se usan comillas rectas ASCII (`"..."`), coherentes con *ver. 1.22* y la fuente del juego (TECH.md, T-5). El punto final va fuera de las comillas; `?`, `!` y `...` van dentro si son de lo citado. [THL] [DECISIONS 2026-12-02]
- **E-59** Lugares y términos comunes del juego van en minúscula a media frase. Llevan mayúscula al inicio de la oración, en las etiquetas de menú y mapa, y en los nombres propios. [THL]

## Método

- **E-60** Las líneas traducidas desde cero se revisan en siete pasadas: fidelidad, naturalidad, localización, gramática, género (aparte, al final), consistencia y lectura final. [Encargo §9] [DECISIONS 2026-12-02]
- **E-61** El glosario manda: nombres, habilidades y términos de *ver. 1.22* no se cambian por gusto, y lo que debe quedar sin traducir no se traduce. Una inconsistencia se señala, no se corrige por cuenta propia. [Encargo §6] [DECISIONS 2026-12-02]
