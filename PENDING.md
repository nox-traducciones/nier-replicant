# Pendientes

La cola del usuario: lo que ninguna regla cubre, las líneas delicadas con su solución provisional, los términos por decidir y los choques entre documentos. Nada de esto cambia el texto hasta que el usuario lo decide.

Formato: `- [ ] \`clave\` (rol, motivo): «fragmento» → «propuesta». Por qué.` `loc.py findings` agrega aquí, solo, los hallazgos sin regla de cada lote. Lo decidido pasa a DECISIONS.md y se borra de aquí. En la prueba en el juego, `loc.py pending --issue` copia la lista a un issue de GitHub para tenerla al lado mientras se juega.

## Para la prueba en el juego

Se deciden al ver la pantalla.

- [ ] `quests/nier_text#12831300` (terminólogo, indicación direccional divergente en PS3): «王の右を守る者» → «el que protege la derecha del rey» (PS3) vs «izquierda» (*ver. 1.22*). Comprobar en RPCS3 qué guarda activa realmente el avance de la misión en la versión de PS3.
- [ ] `ui/ps3-filters` (terminólogo, filtros exclusivos de PS3): «クエスト全部», «武器全部», «アイテム全部» → «Todas las misiones», «Todas las armas», «Todos los objetos». Verificar en pantalla si caben completos en los botones de filtro de PS3.
- [ ] `ui/ps3-english-labels` (terminólogo, etiquetas inglesas exclusivas de PS3): «ANIMAL», «KAINE», «EMIL», «MAN OF MASK», «CALL», «Push Start», «Push START button to Skip», «L O A D I N G» → comprobar en pantalla cuáles aparecen en menús visibles y si caben traducidas.
- [ ] `ui/ps3-item-templates` (terminólogo, plantillas exclusivas de PS3): «を手に入れた» / «はもう持てない» → comprobar en pantalla cómo concatena el motor el nombre del objeto en PS3 para evitar cortes o concordancias forzadas (E-42).

## De los lotes

### Lote secundarias-001 (2026-12-02)

- [ ] `quests/nier_text#12831300` (proofreader, sin regla): «"quien custodia la derecha del rey"» → ««quien custodia la derecha del rey»». Usa comillas rectas ASCII en lugar de comillas españolas («») o tipográficas (“”); TECH.md (T-5) admite todas y falta fijar en STYLE.md (E-58) cuál sigue ver. 1.22.

### Lote historia-002 (2026-12-02)

- [ ] `story/radio_b#R0476` (proofreader, sin regla): «botón B» → «botón o icono correspondiente de PS3 (verificar original japonés)». El proyecto es para PS3 (TECH.md), cuyos mandos no tienen botón B; conviene comprobar qué botón o etiqueta <ICON=N> corresponde en el original.

### Lote historia-005 (2026-12-02)

- [ ] `story/talk_b#R2674` (proofreader, sin regla): «casa de ○○.» → «casa de tal persona.». El marcador japonés «○○» para aludir a alguien indeterminado no es natural ni transparente en español y ninguna regla del proyecto indica cómo tratarlo.
