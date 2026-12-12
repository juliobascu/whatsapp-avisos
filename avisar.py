"""Reenvía por WhatsApp (CallMeBot) los avisos de Claude que llegan a tu Gmail.

Solo manda WhatsApp cuando hay un correo NUEVO: a cada correo reenviado le pone
la etiqueta de Gmail "whatsapp-enviado", y la búsqueda deja fuera esa etiqueta.
Las claves se leen de variables de entorno (secretos de GitHub), nunca del código.
"""
import email
import imaplib
import os
import sys
import urllib.parse
import urllib.request
from email.header import decode_header, make_header

GMAIL_USER = os.environ["GMAIL_USER"]
GMAIL_APP_PASSWORD = os.environ["GMAIL_APP_PASSWORD"]
PHONE = os.environ["CALLMEBOT_PHONE"]          # ej. +56912345678
APIKEY = os.environ["CALLMEBOT_APIKEY"]
# Qué correos reenviar (sintaxis de búsqueda de Gmail). Se puede cambiar en el workflow.
FILTRO = os.environ.get("FILTRO", "from:(anthropic.com OR claude.ai) newer_than:2d")
ETIQUETA = "whatsapp-enviado"
MAX_CHARS = 1200


def texto_plano(msg):
    if msg.is_multipart():
        for parte in msg.walk():
            if parte.get_content_type() == "text/plain" and not parte.get_filename():
                return parte.get_payload(decode=True).decode(parte.get_content_charset() or "utf-8", "replace")
        return ""
    return msg.get_payload(decode=True).decode(msg.get_content_charset() or "utf-8", "replace")


def enviar_whatsapp(texto):
    url = "https://api.callmebot.com/whatsapp.php?" + urllib.parse.urlencode(
        {"phone": PHONE, "text": texto, "apikey": APIKEY}
    )
    with urllib.request.urlopen(url, timeout=30) as r:
        return r.status == 200


def main():
    imap = imaplib.IMAP4_SSL("imap.gmail.com")
    imap.login(GMAIL_USER, GMAIL_APP_PASSWORD)
    imap.select('"[Gmail]/All Mail"')
    consulta = f"{FILTRO} -label:{ETIQUETA}"
    estado, datos = imap.uid("SEARCH", "X-GM-RAW", f'"{consulta}"')
    uids = datos[0].split() if estado == "OK" and datos[0] else []
    if not uids:
        print("Nada nuevo.")
        return
    enviados = 0
    for uid in uids:
        estado, partes = imap.uid("FETCH", uid, "(RFC822)")
        if estado != "OK":
            continue
        msg = email.message_from_bytes(partes[0][1])
        asunto = str(make_header(decode_header(msg.get("Subject", ""))))
        cuerpo = " ".join(texto_plano(msg).split())
        texto = f"*{asunto}*\n\n{cuerpo}"[:MAX_CHARS]
        if enviar_whatsapp(texto):
            imap.uid("STORE", uid, "+X-GM-LABELS", f"({ETIQUETA})")
            enviados += 1
    print(f"Reenviados: {enviados} de {len(uids)}")
    imap.logout()


if __name__ == "__main__":
    try:
        main()
    except Exception as e:  # el workflow muestra el error en GitHub
        print(f"Error: {e}")
        sys.exit(1)
