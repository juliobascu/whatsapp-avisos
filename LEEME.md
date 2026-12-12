# Avisos de Claude por WhatsApp

Cada 15 minutos revisa tu Gmail. Si llegó un aviso nuevo de tus rutinas de Claude, te lo manda por WhatsApp. Si no hay nada nuevo, no manda nada.

## Pasos (una sola vez)

1. **CallMeBot:** agrega el número de CallMeBot a tus contactos y mándale por WhatsApp el mensaje que indica su página (búscala como "CallMeBot WhatsApp API"). Te responde con tu clave (apikey).
2. **Contraseña de aplicación de Gmail:** en tu cuenta de Google, Seguridad, activa la verificación en dos pasos y crea una "contraseña de aplicación". No uses tu contraseña normal.
3. En el repositorio, Settings > Secrets and variables > Actions, crea 4 secretos: GMAIL_USER, GMAIL_APP_PASSWORD, CALLMEBOT_PHONE (con código de país, ej. +569XXXXXXXX) y CALLMEBOT_APIKEY.
4. En la pestaña Actions, abre "Avisos por WhatsApp" y toca **Run workflow** para probarlo.

## Cómo evita repetir

A cada correo que reenvía le pone la etiqueta `whatsapp-enviado` en Gmail, y nunca vuelve a mandar uno con esa etiqueta.

## Qué correos reenvía

Los que vienen de Anthropic/Claude en los últimos 2 días. Si los avisos llegan desde otra dirección, cambia `FILTRO` en `avisar.py`.
