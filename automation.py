from bot import fazer_login
from ia import ler_codigo_email
from selenium.webdriver.common.by import By

driver = None  # será iniciado depois pelo bot


def iniciar_sessao():
    """
    Inicia o login no sistema Entrego e guarda o driver global.
    """
    global driver
    driver = fazer_login(
        email="tiggerbot2025@gmail.com",
        senha="tigger2025",
        codigo_verificacao_callback=ler_codigo_email
    )
    print("✅ Sessão iniciada com sucesso!")


# =============================
# FUNÇÕES DO SISTEMA
# =============================

def incluir_entregador(nome):
    global driver
    if driver is None:
        raise Exception("Driver não iniciado — chame iniciar_sessao().")

    print(f"➕ Incluindo entregador: {nome}")

    # Aqui vamos colocar o Selenium depois


def remover_entregador(nome):
    global driver
    if driver is None:
        raise Exception("Driver não iniciado — chame iniciar_sessao().")

    print(f"➖ Removendo entregador: {nome}")

    # Aqui vamos colocar o Selenium depois


def substituir_entregador(origem, destino):
    global driver
    if driver is None:
        raise Exception("Driver não iniciado — chame iniciar_sessao().")

    print(f"🔄 Substituindo {origem} por {destino}")

    # Aqui vamos colocar o Selenium depois
