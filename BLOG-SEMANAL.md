# Blog semanal (cada lunes)

Cada lunes se añade una noticia a cada blog:
- GreenGroup (`part: "gg"`): servicios auxiliares y controladores de acceso.
- Green Seguridad (`part: "gs"`): seguridad privada, sobre todo vigilantes de seguridad.

Pasos:
1. Buscar noticias reales y recientes del sector en España (preferiblemente Cataluña). No inventar datos.
2. Añadir dos entradas al principio de `src/blog.json` (id `gb`/`sb` + fecha AAAAMMDD del lunes, slug, fecha, título, resumen, foto, texto de 4 párrafos con palabras propias, fuentes con enlace).
   - Fotos: solo fotos de Green que ya están en `dist/assets/` (gg-* para GreenGroup, gs-* para Green Seguridad). Variar respecto a las últimas entradas.
   - No mencionar otras empresas de seguridad o de servicios como colaboradoras.
   - Los servicios auxiliares no son seguridad privada: no decir que un auxiliar vigila.
3. Ejecutar `bash construir.sh`.
4. Hacer commit y push a `main`. Netlify publica la carpeta `deploy/` sola.

## Cómo elegir el tema (lo que le gusta al cliente)

Prioridad, en este orden:
1. **Temporada y fechas que se acercan** en las próximas 2-4 semanas: Navidad y Fin de Año, rebajas, Semana Santa, verano y festivales, fiestas mayores, Sant Joan, Black Friday, vuelta al cole, cierres por vacaciones… Enfocarlo a qué necesita el cliente esas fechas (controladores y auxiliares para celebraciones y eventos; vigilantes para comercios, eventos e instalaciones que se quedan vacías).
2. **Noticias del sector que afectan al cliente**: convenios colectivos, normativa y reglamento, pruebas de habilitación, falta de personal en fechas fuertes.
3. Siempre con **consejos prácticos** para el cliente y un cierre ofreciendo el servicio de Green.

Ejemplos que gustaron: falta de controladores de acceso en fechas fuertes; convenio de servicios auxiliares; prueba de habilitación de controladores; vigilantes en Navidad para comercios; reglamento de seguridad privada pendiente; nuevo convenio de seguridad privada; «Celebraciones navideñas, cenas de empresa y Fin de Año»; «Vacaciones de Navidad: instalaciones que se quedan vacías».

Ejemplos que NO gustaron (no repetir este tipo de tema):
- Temas legales o administrativos de comunidades de vecinos (juntas, mayorías, cómo se reparte el coste del conserje).
- Artículos genéricos sobre el sector o el empleo con estadísticas («el nuevo perfil del vigilante»).

Estilo:
- Tratar siempre de usted.
- Palabras: no usar «cotillones»; decir «celebraciones navideñas», «cenas de empresa», «Fin de Año» o «fiestas de Nochevieja».
- No repetir el tema de las últimas 4 semanas del mismo blog.
