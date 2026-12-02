# Plan

## Decisiones

Se cierran en la fase 0, porque son caras de cambiar después.

- **Variante:** español de España (es-ES), conservando al 100 % sin modificar la traducción oficial de *NieR Replicant ver.1.22474487139* (Steam). Las líneas que no existan en esa versión se traducen en la misma variante y estilo para mantener la coherencia.
- **Original:** *NieR Replicant* (PlayStation 3, Japón, `BLJM60223`, `APP_VER 01.00`, japonés).
- **Fuente principal en español y apoyo:** *NieR Replicant ver.1.22474487139* (Steam), usando tanto su japonés como su español oficial para emparejar líneas 1 a 1 sin adaptarlas ni reescribirlas (E-1).
- **Nombres:** los de la traducción oficial al español de *NieR Replicant ver.1.22474487139*.
- **Texto en inglés dentro del original y DLC/gráficos:** se adopta tal cual lo que traiga *ver. 1.22*; lo que no exista en la versión de Steam se traduce en su momento con el kit.
- **Terminología oficial:** la traducción oficial al español de *NieR Replicant ver.1.22474487139* (G-1).
- **Pruebas:** emulador RPCS3, cargando la carpeta descomprimida con `PS3_GAME/USRDIR/MEDIA/STABLE.SDAT` parcheado.
- **Sin spoilers:** los documentos, los commits y el chat nombran zonas o archivos, nunca hechos de la historia.
- **Contenido del repo:** solo la traducción (`translation/`) y las herramientas propias (`tools/`); nunca archivos del juego (lo extraído de la ROM de PS3 y de Steam va en `../local/nier-replicant/`).

## Fases

Cada fase cierra con su pull request (sin firma; lo fusiona el usuario). `loc.py progress --readme` lee estas casillas: la primera sin marcar es la etapa actual del README, y el estado de cada fase va a `status.json`, para la web.

### Fase 0. Decisiones

- [x] Cerrar las decisiones de arriba con el usuario.
- [x] Revisar con el usuario la base de STYLE.md: lo que no aplique se borra.
- [x] Repo en GitHub con las reglas comunes (`loc.py repo --apply --github`, REPO.md del kit).

### Fase 1. Prueba técnica

Antes de esto no se decide nada más.

- [x] Extraer los archivos del juego, a una carpeta fuera del repo.
- [x] Adaptador: exportar el texto al formato común (`source` de `loc.json`) e importarlo de vuelta.
- [x] Ida y vuelta idéntica: exportar e importar sin cambios da los mismos archivos.
- [x] Caracteres: si la fuente tiene las letras españolas, o cómo se agregan (T-5).
- [x] Límites: bytes, ancho y renglones de cada tipo de texto (T-3, T-4), y sus chequeos en `hooks`.
- [x] Pseudolocalización: todo el texto más largo y con letras españolas, en el juego, para ver cortes y glifos que faltan.
- [x] Completar TECH.md y `loc.json` (`codes`, `fixed_break`, `excluded`, `sections`).

### Fase 2. Inventario y costo

> 14.777 líneas (11.574 únicas); ~89 % salen 1:1 de *ver. 1.22* y ~1.459 únicas (~8–10 lotes) pasan por agentes.

- [x] Volumen por sección (`loc.py progress`).
- [x] Costo estimado por sección, antes de empezarla.

Cruce de los 112 archivos de PS3 (14.777 líneas traducibles + 156 excluidas en `tools/hooks.py`) contra *NieR Replicant ver.1.22474487139* (Steam) y estimación de tokens por lote completo (4 agentes: traductor, revisor, corrector y editor; referencia de `METHOD.md`: ~100.000 tokens leídos y ~72.000 escritos cada 250 líneas únicas):

| Sección | Líneas | Únicas | 1:1 *ver. 1.22* | A agentes (únicas) | Lotes (~250) | Tokens leídos est. | Tokens escritos est. |
|---|---:|---:|---:|---:|---:|---:|---:|
| Interfaz | 1.429 | 1.216 | 1.362 | 65 | 1 | ~26.000 | ~19.000 |
| Objetos y equipo | 894 | 766 | 884 | 4 | 1 | ~4.000 | ~3.000 |
| Lugares | 54 | 50 | 53 | 1 | 1 | ~2.000 | ~1.500 |
| Secundarias | 810 | 752 | 736 | 71 | 1 | ~28.000 | ~20.000 |
| Historia | 11.590 | 8.845 | 10.115 | 1.318 | 6 | ~527.000 | ~380.000 |
| **Total Fase 6** | **14.777** | **11.574** | **13.150 (89,0 %)** | **1.459** | **8–10** | **~587.000** | **~423.500** |

Desglose de las 1.627 líneas (1.459 únicas) que no empatan 1:1 con español en *ver. 1.22*: 391 con retoque menor en el japonés de *ver. 1.22* (similitud ≥ 80 % y español oficial de referencia), 1.082 presentes en japonés de *ver. 1.22* pero con celda española vacía (bloques residuales o descartados en 2021) y 154 exclusivas de PS3 o con cambio sustancial. Fases previas estimadas: Fase 3 (terminólogo + perfilador, ~150.000–250.000 leídos / ~40.000–70.000 escritos) y Fase 4 (set de oro, ~35.000 leídos / ~15.000 escritos).

### Fase 3. Glosario y fichas

> 123 términos verificados en `GLOSSARY.md` y 20 fichas aprobadas en `characters/`; se adopta siempre *ver. 1.22* cuando difiere.

- [x] Glosario: el terminólogo propone las filas.
- [x] Fichas de personajes: el perfilador, antes de cada sección.
- [x] DECISIONS.md y PENDING.md al día.

### Fase 4. Set de oro

> 14 de 14 casos bien en `oro-001`; `golden.lock.json` y `kit.lock.json` vigentes.

Obligatorio: sin él, `loc.py prepare` no arma lotes.

- [x] Elegir con el usuario los casos reales (al menos uno de cada tipo; mejor dos o tres).
- [x] Aprobarlo (`loc.py golden approve`).
- [x] Probar a los agentes (`loc.py golden prepare`, traductor, revisor y corrector, `loc.py golden score`) hasta que pase.

### Fase 5. Piloto

> Portado 1:1 de *ver. 1.22* + 3 lotes piloto (`interfaz-001`, `secundarias-001`, `historia-001`); 4 de 5 secciones al 100 %.

- [x] Un primer lote de cada tipo de texto con el equipo completo.
- [x] Ajustar documentos y roles con lo que salga (y volver a pasar el set de oro si cambia un prompt).

### Fase 6. Traducción
- [x] Interfaz
- [x] Objetos y equipo
- [x] Lugares
- [x] Historia
- [x] Secundarias

### Fase 7. Prueba en el juego

- [x] Prueba de la 0.1: [#9](https://github.com/nox-traducciones/nier-replicant/issues/9).
- [ ] Jugar con la traducción completa y anotar cortes, cajas que se pasan, glifos que faltan y texto que quedó sin traducir.

### Fase 8. Entrega

- [ ] Instalador o parche, probado con una copia limpia del juego.
- [ ] `project.json` completo: plataforma, requisitos, pasos de instalación y descargas (REPO.md).
- [ ] CHANGELOG.md y versión: `0.x` mientras sea de prueba (beta), `1.0` cuando esté lista (REPO.md, «Versiones»).
- [ ] Publicación en GitHub (release con la etiqueta `vX.Y.Z`).
