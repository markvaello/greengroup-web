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
