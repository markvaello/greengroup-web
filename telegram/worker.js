/**
 * GREEN GROUP — reenvío del formulario de contacto a Telegram
 * Cloudflare Worker (plan gratuito).
 *
 * Variables que hay que crear en el Worker (Settings → Variables and Secrets):
 *   TELEGRAM_BOT_TOKEN  (tipo "Secret")  → la llave que da @BotFather
 *   TELEGRAM_CHAT_ID    (tipo "Text")    → el número del chat o grupo que recibirá los avisos
 *   ALLOWED_ORIGIN      (opcional)       → p. ej. https://www.greengroupsl.com
 *                                          (si no se pone, acepta envíos desde cualquier web)
 */

const FIELDS = [
  ['nombre', 'Nombre'],
  ['empresa', 'Empresa'],
  ['email', 'Email'],
  ['telefono', 'Teléfono'],
  ['servicio_texto', 'Servicio'],
  ['fecha', 'Fecha aproximada'],
  ['idioma', 'Idioma de la web'],
];

function esc(s) {
  return String(s == null ? '' : s)
    .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
    .slice(0, 1500);
}

function cors(env, req) {
  const allowed = (env.ALLOWED_ORIGIN || '*').trim();
  const origin = req.headers.get('Origin') || '';
  return {
    'Access-Control-Allow-Origin': allowed === '*' ? '*' : (origin === allowed ? origin : allowed),
    'Access-Control-Allow-Methods': 'POST, OPTIONS',
    'Access-Control-Allow-Headers': 'Accept, Content-Type',
    'Vary': 'Origin',
  };
}

function json(body, status, headers) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json; charset=utf-8', ...headers },
  });
}

export default {
  async fetch(req, env) {
    const h = cors(env, req);
    if (req.method === 'OPTIONS') return new Response(null, { status: 204, headers: h });
    if (req.method !== 'POST') return json({ ok: false, error: 'method' }, 405, h);

    const allowed = (env.ALLOWED_ORIGIN || '*').trim();
    if (allowed !== '*' && req.headers.get('Origin') !== allowed) {
      return json({ ok: false, error: 'origin' }, 403, h);
    }
    if (!env.TELEGRAM_BOT_TOKEN || !env.TELEGRAM_CHAT_ID) {
      return json({ ok: false, error: 'config' }, 500, h);
    }

    let data;
    try {
      const fd = await req.formData();
      data = Object.fromEntries(fd.entries());
    } catch (e) {
      return json({ ok: false, error: 'body' }, 400, h);
    }

    // Campo trampa anti-bots: si viene relleno, se ignora en silencio.
    if (data._gotcha) return json({ ok: true }, 200, h);
    if (!data.nombre || !data.email || !data.mensaje) {
      return json({ ok: false, error: 'fields' }, 400, h);
    }

    const lines = ['<b>🛡️ Nueva solicitud de presupuesto — GREEN GROUP</b>', ''];
    for (const [key, label] of FIELDS) {
      const v = (data[key] || '').toString().trim();
      lines.push(`<b>${label}:</b> ${v ? esc(v) : '—'}`);
    }
    lines.push('', '<b>Mensaje:</b>', esc(data.mensaje));
    lines.push('', `Acepta la política de privacidad: ${data.privacidad ? 'sí' : 'no'}`);
    if (data.consentimiento) lines.push(`Fecha de envío: ${esc(data.consentimiento)}`);

    const tg = await fetch(`https://api.telegram.org/bot${env.TELEGRAM_BOT_TOKEN}/sendMessage`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        chat_id: env.TELEGRAM_CHAT_ID,
        text: lines.join('\n'),
        parse_mode: 'HTML',
        disable_web_page_preview: true,
      }),
    });

    if (!tg.ok) return json({ ok: false, error: 'telegram' }, 502, h);
    return json({ ok: true }, 200, h);
  },
};
