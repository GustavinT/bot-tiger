# bot_turnos.py
# BOT DE TURNOS — Integrado com selenium_turnos.py
# Compatível com python-telegram-bot v20.x

import os
import json
import re
import logging
from datetime import datetime, timedelta
from pathlib import Path

from selenium_turnos import (
    incluir_entregador,
    remover_entregador,
    driver,
    login_plataforma
)

from telegram import (
    Update, InlineKeyboardButton, InlineKeyboardMarkup, ForceReply
)
from telegram.ext import (
    ApplicationBuilder, ContextTypes, CommandHandler,
    CallbackQueryHandler, MessageHandler, filters, ConversationHandler
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

DATA_FILE = Path("turnos_data.json")


# ===========================================================
# CONFIG PRAÇAS / TURNOS
# ===========================================================
CONFIG = {
    "PRAÇAS": {
        "ZONA SUL": {
            "Ipanema": [
                "M7 - 06:00 às 10:59",
                "MANHÃ - 07:00 às 11:00",
                "M6 - 09:00 às 11:00",
                "ALMOÇO - 11:00 às 14:00",
                "LANCHE - 14:00 às 18:00",
                "JANTAR - 18:00 às 22:00",
                "JANTAR 2230 - 18:00 às 22:30",
                "J5 - 22:00 às 00:00",
                "MADRUGADA - 00:00 às 02:00"
            ],
            "Copacabana": [
                "M7 - 06:00 às 10:59",
                "MANHÃ - 07:00 às 11:00",
                "M6 - 09:00 às 11:00",
                "ALMOÇO - 11:00 às 14:00",
                "LANCHE - 14:00 às 18:00",
                "JANTAR - 18:00 às 22:00",
                "JANTAR 2230 - 18:00 às 22:30",
                "J5 - 22:00 às 00:00",
                "MADRUGADA - 00:00 às 02:00"
            ],
            "Botafogo": [
                "M7 - 06:00 às 10:59",
                "MANHÃ - 07:00 às 11:00",
                "M6 - 09:00 às 11:00",
                "ALMOÇO - 11:00 às 14:00",
                "LANCHE - 14:00 às 18:00",
                "JANTAR - 18:00 às 22:00",
                "JANTAR 2230 - 18:00 às 22:30",
                "J5 - 22:00 às 00:00",
                "MADRUGADA - 00:00 às 02:00"
            ],
            "Centro": [
                "MANHÃ - 07:00 às 11:00",
                "M6 - 09:00 às 11:00",
                "ALMOÇO - 11:00 às 14:00",
                "LANCHE - 14:00 às 18:00",
                "JANTAR - 18:00 às 22:00",
                "J5 - 22:00 às 00:00"
            ],
            "Vila Isabel": [
                "M7 - 06:00 às 10:59",
                "MANHÃ - 07:00 às 11:00",
                "M6 - 09:00 às 11:00",
                "ALMOÇO - 11:00 às 14:00",
                "LANCHE - 14:00 às 18:00",
                "JANTAR - 18:00 às 22:00",
                "JANTAR 2230 - 18:00 às 22:30",
                "J5 - 22:00 às 00:00"
            ],
            "São Cristovão": [
                "M7 - 06:00 às 10:59",
                "MANHÃ - 07:00 às 11:00",
                "M6 - 09:00 às 11:00",
                "ALMOÇO - 11:00 às 14:00",
                "LANCHE - 14:00 às 18:00",
                "JANTAR - 18:00 às 22:00",
                "JANTAR 2230 - 18:00 às 22:30",
                "J5 - 22:00 às 00:00"
            ],
            "Cachambi": [
                "MANHÃ - 07:00 às 11:00",
                "M6 - 09:00 às 11:00",
                "ALMOÇO - 11:00 às 14:00",
                "LANCHE - 14:00 às 18:00",
                "JANTAR - 18:00 às 22:00",
                "JANTAR 2230 - 18:00 às 22:30",
                "J5 - 22:00 às 00:00"
            ]
        },

        "MADUREIRA": {
            "Penha": [
                "M9 MANHÃ - 08:00 às 10:59",
                "ALMOÇO - 11:00 às 15:00",
                "LANCHE - 15:00 às 18:00",
                "J6 JANTAR - 18:00 às 22:59"
            ],
            "Rocha Miranda": [
                "M9 MANHÃ - 08:00 às 10:59",
                "ALMOÇO - 11:00 às 15:00",
                "LANCHE - 15:00 às 18:00",
                "J6 JANTAR - 18:00 às 22:59"
            ],
            "Irajá": [
                "M9 MANHÃ - 08:00 às 10:59",
                "ALMOÇO - 11:00 às 15:00",
                "LANCHE - 15:00 às 18:00",
                "J6 JANTAR - 18:00 às 22:59"
            ]
        },

        "CAMPO GRANDE": {
            "Monteiro": [
                "M9 MANHÃ - 08:00 às 10:59",
                "ALMOÇO - 11:00 às 15:00",
                "LANCHE - 15:00 às 18:00",
                "J6 JANTAR - 18:00 às 22:59"
            ],
            "Santa Cruz": [
                "M9 MANHÃ - 08:00 às 10:59",
                "ALMOÇO - 11:00 às 15:00",
                "LANCHE - 15:00 às 18:00",
                "J6 JANTAR - 18:00 às 22:59"
            ],
            "Centro de Campo Grande": [
                "M9 MANHÃ - 08:00 às 10:59",
                "ALMOÇO - 11:00 às 15:00",
                "LANCHE - 15:00 às 18:00",
                "J6 JANTAR - 18:00 às 22:59"
            ]
        }
    },

    "ADMINS": [],
    "SUPORTE": "@Operacional_Entrega_RJ_Centro"
}


# ===========================================================
# MOTIVOS DE SAÍDA
# ===========================================================
MOTIVOS = [
    "Problema mecânico 🔧",
    "Problema pessoal 🙋‍♂️",
    "Emergência familiar 🚨",
    "Problema de saúde 🏥",
    "Chuva forte / clima 🌧️",
    "Outro motivo ✏️"
]


# ===========================================================
# UTILS & PERSISTÊNCIA
# ===========================================================
def load_data():
    if DATA_FILE.exists():
        return json.loads(DATA_FILE.read_text(encoding="utf-8"))
    else:
        data = {"usuarios": {}, "historico": []}
        DATA_FILE.write_text(json.dumps(data, indent=2, ensure_ascii=False))
        return data


def save_data(data):
    DATA_FILE.write_text(json.dumps(data, indent=2, ensure_ascii=False))


data_store = load_data()


def validar_cpf(text):
    cpf = re.sub(r"\D", "", text or "")
    return len(cpf) == 11, cpf


def registrar_log(cpf, action, praca=None, subpraca=None, turno=None, motivo=None, telegram_user=None):
    entry = {
        "timestamp": datetime.now().isoformat(timespec='seconds'),
        "cpf": cpf,
        "action": action,
        "praca": praca,
        "subpraca": subpraca,
        "turno": turno,
        "motivo": motivo,
        "user": telegram_user
    }
    data_store.setdefault("historico", []).append(entry)
    save_data(data_store)


def adicionar_registro_usuario(cpf, registro):
    u = data_store.setdefault("usuarios", {}).setdefault(cpf, {"registrations": []})
    u["registrations"].append(registro)
    save_data(data_store)


def remover_registro_usuario(cpf, registro):
    u = data_store.get("usuarios", {}).get(cpf)
    if not u:
        return False

    for i, r in enumerate(u["registrations"]):
        if r == registro:
            u["registrations"].pop(i)
            save_data(data_store)
            return True

    return False


def get_registros_por_cpf(cpf):
    u = data_store.get("usuarios", {}).get(cpf)
    if not u:
        return []
    return u.get("registrations", [])


def parse_turno(turno_texto):
    horas = re.findall(r"(\d{2}:\d{2})", turno_texto)
    if len(horas) != 2:
        return None, None

    h_inicio, h_fim = horas
    hoje = datetime.now().date()

    inicio = datetime.strptime(f"{hoje} {h_inicio}", "%Y-%m-%d %H:%M")
    fim = datetime.strptime(f"{hoje} {h_fim}", "%Y-%m-%d %H:%M")

    # 🔥 TURNO DA MADRUGADA (vira o dia)
    # Se começa entre 00:00 e 04:59 → pertence ao DIA SEGUINTE
    if inicio.hour <= 4:
        inicio += timedelta(days=1)
        fim += timedelta(days=1)

    return inicio, fim




def turno_permitido(turno):
    now = datetime.now()
    inicio, fim = parse_turno(turno)

    if not inicio:
        return True

    # antes do início → permitido
    if now < inicio:
        return True

    # até 20 minutos após o início → permitido
    if now <= inicio + timedelta(minutes=20):
        return True

    return False



# ===========================================================
# GARANTIR SELENIUM VIVO
# ===========================================================
def garantir_selenium():
    global driver

    try:
        if driver is None:
            print("🔄 Selenium iniciando...")
            login_plataforma()
            return

        _ = driver.title
    except:
        print("♻ Selenium caiu, reiniciando...")
        login_plataforma()


# ===========================================================
# FLUXO DO BOT
# ===========================================================
START, CPF, SELECT_PRACA, SELECT_SUBPRACA, SELECT_TURNO, CONFIRM, SAIDA_ESCOLHE_TURNO, SAIDA_MOTIVO, SAIDA_MOTIVO_OUTRO = range(9)


def teclado_principal():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("Logar na Praça 🚀", callback_data="logar")],
        [InlineKeyboardButton("Deslogar da Praça 🕺", callback_data="sair")],
        [InlineKeyboardButton("Como Usar 📘", callback_data="help")],
        [InlineKeyboardButton("Suporte 💬", callback_data="suporte")]
    ])


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Olá! Como posso ajudar? 👋", reply_markup=teclado_principal())
    return START


# ===========================================================
# MENU PRINCIPAL
# ===========================================================
async def menu_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()

    if q.data == "logar":
        context.user_data["acao"] = "logar"
        await q.message.reply_text("Envie seu CPF:", reply_markup=ForceReply())
        return CPF

    if q.data == "sair":
        context.user_data["acao"] = "sair"
        await q.message.reply_text("Envie seu CPF:", reply_markup=ForceReply())
        return CPF

    if q.data == "help":
        await q.message.reply_text("Use o menu para logar/deslogar dos turnos.")
        return START

    if q.data == "suporte":
        await q.message.reply_text(f"Suporte: {CONFIG['SUPORTE']}")
        return START


# ===========================================================
# CPF
# ===========================================================
async def cpf_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    cpf_raw = update.message.text
    ok, cpf = validar_cpf(cpf_raw)

    if not ok:
        await update.message.reply_text("CPF inválido! Envie os 11 dígitos.")
        return CPF

    context.user_data["cpf"] = cpf
    context.user_data["telegram_user"] = update.effective_user.username or update.effective_user.full_name

    acao = context.user_data.get("acao", "logar")

    if acao == "sair":
        registros = get_registros_por_cpf(cpf)

        if not registros:
            await update.message.reply_text("Você não está em nenhum turno ainda.")
            return START

        botoes = []
        for r in registros:
            texto = f"{r['praca']} / {r['subpraca']} — {r['turno']}"
            botoes.append([
                InlineKeyboardButton(texto,
                    callback_data=f"sairturno|{r['praca']}|{r['subpraca']}|{r['turno']}")
            ])

        await update.message.reply_text("Escolha o turno:", reply_markup=InlineKeyboardMarkup(botoes))
        return SAIDA_ESCOLHE_TURNO

    botoes = []
    for p in CONFIG["PRAÇAS"]:
        botoes.append([InlineKeyboardButton(p, callback_data=f"praca|{p}")])

    await update.message.reply_text("Escolha a Praça:", reply_markup=InlineKeyboardMarkup(botoes))
    return SELECT_PRACA


# ===========================================================
# PRAÇA
# ===========================================================
async def praca_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()

    _, praca = q.data.split("|")
    context.user_data["praca"] = praca

    botoes = [
        [InlineKeyboardButton(sub, callback_data=f"sub|{sub}")]
        for sub in CONFIG["PRAÇAS"][praca]
    ]

    await q.message.reply_text("Escolha a Subpraça:", reply_markup=InlineKeyboardMarkup(botoes))
    return SELECT_SUBPRACA


# ===========================================================
# SUBPRAÇA
# ===========================================================
async def subpraca_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()

    _, sub = q.data.split("|")
    context.user_data["subpraca"] = sub

    turnos = CONFIG["PRAÇAS"][context.user_data["praca"]][sub]

    botoes = [
        [InlineKeyboardButton(t, callback_data=f"turno|{t}")]
        for t in turnos
    ]

    await q.message.reply_text("Escolha o turno:", reply_markup=InlineKeyboardMarkup(botoes))
    return SELECT_TURNO


# ===========================================================
# TURNO
# ===========================================================
async def turno_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()

    _, turno = q.data.split("|")
    context.user_data["turno"] = turno

    if not turno_permitido(turno):
        await q.message.reply_text("⛔ Não é possível entrar neste turno (passou do tempo).")
        return START

    texto = (
        f"Confirme:\n\n"
        f"CPF: {context.user_data['cpf']}\n"
        f"Praça: {context.user_data['praca']}\n"
        f"Subpraça: {context.user_data['subpraca']}\n"
        f"Turno: {turno}"
    )

    botoes = [
        [InlineKeyboardButton("Confirmar ✅", callback_data="confirmar")],
        [InlineKeyboardButton("Cancelar ❌", callback_data="cancelar")]
    ]

    await q.message.reply_text(texto, reply_markup=InlineKeyboardMarkup(botoes))
    return CONFIRM


# ===========================================================
# CONFIRMAR LOGAR
# ===========================================================
async def confirmar_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()

    if q.data == "cancelar":
        await q.message.reply_text("Cancelado.", reply_markup=teclado_principal())
        return START

    cpf = context.user_data["cpf"]
    praca = context.user_data["praca"]
    sub = context.user_data["subpraca"]
    turno = context.user_data["turno"]
    user = context.user_data["telegram_user"]

    garantir_selenium()

    resultado = incluir_entregador(cpf, praca, sub, turno)

    if resultado.get("success"):
        adicionar_registro_usuario(cpf, {"praca": praca, "subpraca": sub, "turno": turno})
        registrar_log(cpf, "logar", praca, sub, turno, telegram_user=user)
        await q.message.reply_text("✔ Escalado com sucesso!", reply_markup=teclado_principal())
    else:
        await q.message.reply_text(f"❌ Erro: {resultado.get('message')}", reply_markup=teclado_principal())

    return START


# ===========================================================
# SAIR DO TURNO
# ===========================================================
async def sair_turno_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()

    _, praca, sub, turno = q.data.split("|")

    context.user_data["turno_sair"] = {
        "praca": praca,
        "subpraca": sub,
        "turno": turno
    }

    botoes = [
        [InlineKeyboardButton(m, callback_data=f"motivo|{m}")]
        for m in MOTIVOS
    ]

    await q.message.reply_text("Escolha o motivo:", reply_markup=InlineKeyboardMarkup(botoes))
    return SAIDA_MOTIVO


# ===========================================================
# PROCESSAR MOTIVO
# ===========================================================
async def motivo_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()

    _, motivo = q.data.split("|")

    if motivo.startswith("Outro"):
        await q.message.reply_text("Digite o motivo:", reply_markup=ForceReply())
        return SAIDA_MOTIVO_OUTRO

    return await processar_saida(update, context, motivo)


async def motivo_outro_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    motivo = update.message.text
    return await processar_saida(update, context, motivo)


async def processar_saida(update_or_callback, context, motivo):
    cpf = context.user_data["cpf"]
    t = context.user_data["turno_sair"]
    user = context.user_data["telegram_user"]

    garantir_selenium()

    resultado = remover_entregador(cpf, t["praca"], t["subpraca"], t["turno"], motivo)

    if isinstance(update_or_callback, Update):
        send = update_or_callback.message.reply_text
    else:
        send = update_or_callback.callback_query.message.reply_text

    if resultado.get("success"):
        remover_registro_usuario(cpf, t)
        registrar_log(cpf, "deslogar", t["praca"], t["subpraca"], t["turno"], motivo, telegram_user=user)
        await send(f"✔ Removido!\nMotivo: {motivo}", reply_markup=teclado_principal())
    else:
        await send(f"❌ Erro ao remover: {resultado.get('message')}", reply_markup=teclado_principal())

    return START


# ===========================================================
# /id — pegar ID do chat
# ===========================================================
async def cmd_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        f"📌 ID deste chat: `{update.effective_chat.id}`",
        parse_mode="Markdown"
    )


# ===========================================================
# MAIN — INICIAR BOT
# ===========================================================
def main():
    TOKEN = os.environ.get("TG_BOT_TOKEN")

    if not TOKEN:
        raise RuntimeError("Defina a variável TG_BOT_TOKEN.")

    app = ApplicationBuilder().token(TOKEN).build()

    conv = ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            START: [CallbackQueryHandler(menu_handler)],
            CPF: [MessageHandler(filters.TEXT & ~filters.COMMAND, cpf_handler)],
            SELECT_PRACA: [CallbackQueryHandler(praca_handler, pattern="^praca\\|")],
            SELECT_SUBPRACA: [CallbackQueryHandler(subpraca_handler, pattern="^sub\\|")],
            SELECT_TURNO: [CallbackQueryHandler(turno_handler, pattern="^turno\\|")],
            CONFIRM: [CallbackQueryHandler(confirmar_handler, pattern="^(confirmar|cancelar)$")],
            SAIDA_ESCOLHE_TURNO: [CallbackQueryHandler(sair_turno_handler, pattern="^sairturno\\|")],
            SAIDA_MOTIVO: [CallbackQueryHandler(motivo_handler, pattern="^motivo\\|")],
            SAIDA_MOTIVO_OUTRO: [MessageHandler(filters.TEXT & ~filters.COMMAND, motivo_outro_handler)],
        },
        fallbacks=[CommandHandler("start", start)],
        allow_reentry=True
    )

    app.add_handler(conv)
    app.add_handler(CommandHandler("id", cmd_id))

    logger.info("🤖 Bot iniciado!")
    app.run_polling()


if __name__ == "__main__":
    main()
