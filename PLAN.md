# Plan

## Decisiones

Se cierran en la fase 0, porque son caras de cambiar después.

- **Variante:** español de España (es-ES), conservando al 100 % sin modificar la traducción oficial de *NieR Replicant ver.1.22474487139* (Steam). Las líneas que no existan en esa versión se traducen en la misma variante y estilo para mantener la coherencia.
- **Original:** *NieR Replicant* (PlayStation 3, Japón, japonés; versión exacta por confirmar en la fase 1 desde la ROM).
- **Fuente principal en español y apoyo:** *NieR Replicant ver.1.22474487139* (Steam), usando tanto su japonés como su español oficial para emparejar líneas 1 a 1 sin adaptarlas ni reescribirlas (E-1).
- **Nombres:** los de la traducción oficial al español de *NieR Replicant ver.1.22474487139*.
- **Texto en inglés dentro del original y DLC/gráficos:** se adopta tal cual lo que traiga *ver. 1.22*; lo que no exista en la versión de Steam se traduce en su momento con el kit.
- **Terminología oficial:** la traducción oficial al español de *NieR Replicant ver.1.22474487139* (G-1).
- **Pruebas:** emulador RPCS3 (la instalación del parche se definirá en la fase 1 según la estructura de archivos de PS3).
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

- [ ] Extraer los archivos del juego, a una carpeta fuera del repo.
- [ ] Adaptador: exportar el texto al formato común (`source` de `loc.json`) e importarlo de vuelta.
- [ ] Ida y vuelta idéntica: exportar e importar sin cambios da los mismos archivos.
- [ ] Caracteres: si la fuente tiene las letras españolas, o cómo se agregan (T-5).
- [ ] Límites: bytes, ancho y renglones de cada tipo de texto (T-3, T-4), y sus chequeos en `hooks`.
- [ ] Pseudolocalización: todo el texto más largo y con letras españolas, en el juego, para ver cortes y glifos que faltan.
- [ ] Completar TECH.md y `loc.json` (`codes`, `fixed_break`, `excluded`, `sections`).

### Fase 2. Inventario y costo

- [ ] Volumen por sección (`loc.py progress`).
- [ ] Costo estimado por sección, antes de empezarla.

### Fase 3. Glosario y fichas

- [ ] Glosario: el terminólogo propone las filas.
- [ ] Fichas de personajes: el perfilador, antes de cada sección.
- [ ] DECISIONS.md y PENDING.md al día.

### Fase 4. Set de oro

Obligatorio: sin él, `loc.py prepare` no arma lotes.

- [ ] Elegir con el usuario los casos reales (al menos uno de cada tipo; mejor dos o tres).
- [ ] Aprobarlo (`loc.py golden approve`).
- [ ] Probar a los agentes (`loc.py golden prepare`, traductor, revisor y corrector, `loc.py golden score`) hasta que pase.

### Fase 5. Piloto

- [ ] Un primer lote de cada tipo de texto con el equipo completo.
- [ ] Ajustar documentos y roles con lo que salga (y volver a pasar el set de oro si cambia un prompt).

### Fase 6. Traducción

- [ ] (una casilla por sección de `loc.json`: la pone `loc.py progress --readme`, y la marca cuando la sección llega al 100 %)

### Fase 7. Prueba en el juego

- [ ] Jugar con la traducción completa y anotar cortes, cajas que se pasan, glifos que faltan y texto que quedó sin traducir.

### Fase 8. Entrega

- [ ] Instalador o parche, probado con una copia limpia del juego.
- [ ] `project.json` completo: plataforma, requisitos, pasos de instalación y descargas (REPO.md).
- [ ] CHANGELOG.md y versión: `0.x` mientras sea de prueba (beta), `1.0` cuando esté lista (REPO.md, «Versiones»).
- [ ] Publicación en GitHub (release con la etiqueta `vX.Y.Z`).
