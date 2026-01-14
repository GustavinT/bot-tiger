import imaplib
import email
from email.header import decode_header
import time
import re

# --------------------------------------------
# CONFIGURAÇÃO DO GMAIL (USANDO SENHA DE APP)
# --------------------------------------------
IMAP_SERVER = "imap.gmail.com"
EMAIL_USER = "tiggerbot2025@gmail.com"
EMAIL_PASS = "scieduqfqqyqnjhl"  # senha de app do Gmail

# --------------------------------------------
# Extrai qualquer código de 6 dígitos no texto
# --------------------------------------------
def extrair_codigo(texto):
    if not texto:
        return None
    match = re.search(r"\b(\d{6})\b", texto)
    return match.group(1) if match else None

# --------------------------------------------
# LÊ O E-MAIL E ENCONTRA O CÓDIGO 2FA
# --------------------------------------------
def ler_codigo_email():
    print("📨 Lendo código no Gmail via IMAP...")

    try:
        mail = imaplib.IMAP4_SSL(IMAP_SERVER)
        mail.login(EMAIL_USER, EMAIL_PASS)
        mail.select("inbox")
    except Exception as e:
        print(f"❌ Erro ao conectar no Gmail: {e}")
        return None

    # TENTA 20 VEZES (aprox. 40s total)
    for tentativa in range(20):
        print(f"🔎 Tentando ({tentativa + 1}/20)...")

        try:
            status, messages = mail.search(None, 'UNSEEN')
        except:
            time.sleep(2)
            continue

        if status == "OK" and messages[0]:
            ids = messages[0].split()

            for num in ids:
                try:
                    status, msg_data = mail.fetch(num, "(RFC822)")
                    if status != "OK":
                        continue

                    msg = email.message_from_bytes(msg_data[0][1])

                    # ----- título do e-mail -----
                    subject, encoding = decode_header(msg["Subject"])[0]
                    if isinstance(subject, bytes):
                        subject = subject.decode(encoding or "utf-8", errors="ignore")

                    # só processa se for um e-mail de código
                    if not any(keyword in subject.lower() for keyword in ["código", "validação", "verificação", "confirmar"]):
                        continue

                    # ----- corpo do e-mail -----
                    texto_email = ""

                    if msg.is_multipart():
                        for part in msg.walk():
                            ctype = part.get_content_type()
                            if ctype in ["text/plain", "text/html"]:
                                try:
                                    texto_email += part.get_payload(decode=True).decode(errors="ignore")
                                except:
                                    pass
                    else:
                        try:
                            texto_email = msg.get_payload(decode=True).decode(errors="ignore")
                        except:
                            pass

                    # tenta extrair código
                    codigo = extrair_codigo(texto_email)

                    if codigo:
                        print(f"✅ Código encontrado: {codigo}")

                        # opcional: marcar como lido
                        try:
                            mail.store(num, '+FLAGS', '\\Seen')
                        except:
                            pass

                        return codigo

                except Exception as e:
                    print(f"⚠ Erro lendo email: {e}")

        time.sleep(2)

    print("❌ Não achei código no e-mail.")
    return None
