# Recibir el formulario de la web en Telegram

Cada vez que un cliente envíe el formulario de Contacto, te llegará un mensaje de tu bot de Telegram con todos sus datos (nombre, empresa, email, teléfono, servicio, fecha y mensaje).

La llave de tu bot se guarda en secreto en Cloudflare, no dentro de la web, así que nadie puede verla ni usar tu bot. Son unos 15 minutos y todo es gratis.

---

## Paso 1. Crear el bot en Telegram

1. En Telegram, busca **@BotFather** (tiene la marca azul de verificado) y ábrelo.
2. Escribe `/newbot`.
3. Ponle un nombre, por ejemplo `Avisos Green`.
4. Ponle un nombre de usuario que termine en `bot`, por ejemplo `green_avisos_bot`.
5. BotFather te responderá con una **llave (token)** parecida a `7123456789:AAH...`. Cópiala y guárdala en un sitio seguro. **No la compartas con nadie**, tampoco por este chat.

## Paso 2. Saber a qué chat debe escribir el bot

**Si quieres recibir los avisos tú solo:**

1. Abre tu bot nuevo en Telegram y pulsa **Iniciar** (o escribe cualquier cosa).
2. En el navegador, abre esta dirección cambiando `TU_TOKEN` por tu llave:
   `https://api.telegram.org/botTU_TOKEN/getUpdates`
3. Busca en el texto `"chat":{"id":` y copia el número que va detrás (por ejemplo `123456789`). Ese es tu **Chat ID**.

**Si quieres que los avisos lleguen a un grupo del equipo:**

1. Crea el grupo (o usa uno que ya tengáis) y añade el bot como miembro.
2. Escribe un mensaje en el grupo.
3. Abre la misma dirección del punto anterior y copia el `"chat":{"id":`. En los grupos el número empieza por un guion, por ejemplo `-1001234567890`. Cópialo con el guion.

## Paso 3. Crear el intermediario en Cloudflare (gratis)

1. Entra en **dash.cloudflare.com** y crea una cuenta gratuita si no tienes.
2. En el menú de la izquierda, entra en **Workers & Pages** (o **Compute → Workers**) y pulsa **Create → Create Worker**.
3. Ponle un nombre, por ejemplo `green-formulario`, y pulsa **Deploy**.
4. Pulsa **Edit code**. Borra todo el código de ejemplo, pega el contenido completo del archivo **worker.js** que te he enviado y pulsa **Deploy**.
5. Vuelve al Worker y entra en **Settings → Variables and Secrets**. Añade:
   - `TELEGRAM_BOT_TOKEN`, de tipo **Secret**, con la llave del paso 1.
   - `TELEGRAM_CHAT_ID`, de tipo **Text**, con el número del paso 2.
   - *(Opcional, cuando la web esté publicada en vuestro dominio)* `ALLOWED_ORIGIN`, de tipo **Text**, con la dirección de vuestra web, por ejemplo `https://www.greengroupsl.com`. Así solo vuestra web podrá enviar mensajes al bot.
6. Pulsa **Deploy** o **Save** para aplicar los cambios.
7. Copia la dirección del Worker. Aparece arriba y es parecida a:
   `https://green-formulario.tunombre.workers.dev`

## Paso 4. Enviarme la dirección

Pásame por el chat **solo la dirección del Worker** del paso 3.7, nunca la llave del bot. Yo la conecto al formulario de la web y lo dejo funcionando.

---

### Bueno saber

- **Mientras la web está en Claude**, el visor puede bloquear el envío a direcciones externas. Si eso pasa, el formulario sigue funcionando como ahora: abre el correo del cliente con el mensaje ya escrito. Cuando la web esté en vuestro dominio, irá directamente a Telegram.
- **Si un envío a Telegram falla** por cualquier motivo, el formulario pasa automáticamente al correo para no perder la solicitud.
- **Los bots que rellenan formularios automáticamente** se filtran con un campo oculto y no llegan a Telegram.
- **Si algún día cambias la llave del bot** (en BotFather, `/revoke`), solo tienes que actualizar `TELEGRAM_BOT_TOKEN` en Cloudflare. No hace falta tocar la web.
