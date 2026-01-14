import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

from selenium_turnos import incluir_entregador, remover_entregador, login_plataforma
import re
import time

# -------------------------------------------------------------------
# CONFIGURAÇÃO DO TELEGRAM
# -------------------------------------------------------------------
TOKEN = "COLOQUE_SEU_TOKEN_AQUI"

logging.basicConfig(
    format="%(asctime)s — %(name)s — %(levelname)s — %(message)s",
    level=logging.INFO
)


# -------------------------------------------------------------------
# RESPOSTA AUTOMÁTICA / START
# -------------------------------------------------------------------
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🤖 *Bot de Turnos iniciado!*\n\n"
        "Comandos disponíveis:\n"
        "• `/incluir CPF PRAÇA SUBPRAÇA TURNO`\n"
        "• `/remover CPF PRAÇA SUBPRAÇA TURNO`\n\n"
        "Exemplo:\n"
        "`/incluir 12345678900 CAMPO GRANDE MONTEIRO M9`\n",
        parse_mode="Markdown"
    )


# -------------------------------------------------------------------
# PARSER DE COMANDOS
# -------------------------------------------------------------------
def parse_args(text):
    """
    Transforma:
    /incluir 12345678900 CAMPO GRANDE MONTEIRO M9

    em:
    cpf='12345678900'
    praca='CAMPO GRANDE'
    sub='MONTEIRO'
    turno='M9'
    """
    partes = text.split()

    if len(partes) < 5:
        return None

    cpf = partes[1]
    praca = partes[2]
    subpraca = partes[3]
    turno = partes[4]

    return cpf, praca, subpraca, turno


# -------------------------------------------------------------------
# COMANDO: INCLUIR
# -------------------------------------------------------------------
async def cmd_incluir(update: Update, context: ContextTypes.DEFAULT_TYPE):

    args = parse_args(update.message.text)
    if not args:
        await update.message.reply_text(
            "⚠ Formato inválido!\nUse:\n`/incluir CPF PRAÇA SUBPRAÇA TURNO`",
            parse_mode="Markdown"
        )
        return

    cpf, praca, subpraca, turno = args

    await update.message.reply_text("⏳ Incluindo entregador...")

    # chama o Selenium
    res = incluir_entregador(cpf, praca, subpraca, turno)

    if res["success"]:
        await update.message.reply_text(f"✅ *Incluído com sucesso!*\n\n{res['message']}", parse_mode="Markdown")
    else:
        await update.message.reply_text(f"❌ *Erro ao incluir:*\n\n{res['message']}", parse_mode="Markdown")


# -------------------------------------------------------------------
# COMANDO: REMOVER
# -------------------------------------------------------------------
async def cmd_remover(update: Update, context: ContextTypes.DEFAULT_TYPE):

    args = parse_args(update.message.text)
    if not args:
        await update.message.reply_text(
            "⚠ Formato inválido!\nUse:\n`/remover CPF PRAÇA SUBPRAÇA TURNO`",
            parse_mode="Markdown"
        )
        return

    cpf, praca, subpraca, turno = args

    await update.message.reply_text("⏳ Removendo entregador...")

    res = remover_entregador(cpf, praca, subpraca, turno)

    if res["success"]:
        await update.message.reply_text(f"🗑️ *Removido com sucesso!*\n\n{res['message']}", parse_mode="Markdown")
    else:
        await update.message.reply_text(f"❌ *Erro ao remover:*\n\n{res['message']}", parse_mode="Markdown")


# -------------------------------------------------------------------
# MENSAGEM PADRÃO (caso o usuário fale algo sem ser comando)
# -------------------------------------------------------------------
async def fallback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🤖 Não entendi!\nUse os comandos:\n"
        "• `/incluir`\n"
        "• `/remover`\n",
        parse_mode="Markdown"
    )


# -------------------------------------------------------------------
# INICIALIZAÇÃO DO BOT
# -------------------------------------------------------------------
def main():

    print("🤖 Iniciando bot dos turnos...")

    # garante que o Selenium já está logado
    print("🔐 Abrindo sessão Selenium...")
    login_plataforma(EMAIL_LOGIN, SENHA_LOGIN)
    print("✔ Selenium pronto!")

    # inicia bot
    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("incluir", cmd_incluir))
    app.add_handler(CommandHandler("remover", cmd_remover))

    app.add_handler(MessageHandler(filters.TEXT, fallback))

    print("🤖 Bot rodando! Aguardando mensagens...")
    app.run_polling()


if __name__ == "__main__":
    main()

    login_plataforma(EMAIL_LOGIN, SENHA_LOGIN)
