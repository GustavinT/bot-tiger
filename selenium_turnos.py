from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service

import time
import re
from ia import ler_codigo_email

# ================================
# CONFIG
# ================================
CHROME_DRIVER_PATH = r"C:\chromedriver\chromedriver.exe"
EMAIL_LOGIN = "tiggerbot2025@gmail.com"
SENHA_LOGIN = "Ventilador22@"

driver = None

# ================================
# HELPERS
# ================================
def _create_driver():
    options = webdriver.ChromeOptions()

    # 🔐 PERFIL FIXO (ESSENCIAL)
    options.add_argument(r"--user-data-dir=C:\selenium-profile")
    options.add_argument("--profile-directory=Default")

    options.add_argument("--start-maximized")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("--disable-infobars")
    options.add_argument("--disable-extensions")

    return webdriver.Chrome(
        service=Service(CHROME_DRIVER_PATH),
        options=options
    )

def _wait(by, value, timeout=25):
    return WebDriverWait(driver, timeout).until(
        EC.presence_of_element_located((by, value))
    )

def _wait_clickable(by, value, timeout=25):
    return WebDriverWait(driver, timeout).until(
        EC.element_to_be_clickable((by, value))
    )

def _format_cpf(cpf):
    cpf = re.sub(r"\D", "", cpf)
    if len(cpf) == 11:
        return f"{cpf[:3]}.{cpf[3:6]}.{cpf[6:9]}-{cpf[9:]}"
    return cpf

# ================================
# LOGIN (CORRIGIDO)
# ================================
def login_plataforma():
    global driver

    try:
        if driver:
            driver.title
            return driver
    except:
        driver = None

    driver = _create_driver()
    driver.get("https://franqueado.entregolog.com/login")

    try:
        # EMAIL
        email_input = _wait(By.NAME, "email")
        email_input.clear()
        email_input.send_keys(EMAIL_LOGIN)
        _wait_clickable(By.XPATH, "//button[contains(.,'Continuar')]").click()

        # SENHA
        pwd = _wait(By.NAME, "password")
        pwd.clear()
        pwd.send_keys(SENHA_LOGIN)
        _wait_clickable(By.XPATH, "//button[contains(.,'Continuar')]").click()

        # POPUP
        try:
            ok_btn = WebDriverWait(driver, 5).until(
                EC.element_to_be_clickable((By.XPATH, "//button[contains(.,'OK')]"))
            )
            ok_btn.click()
        except:
            pass

        # CÓDIGO 2FA
        code_input = _wait(By.XPATH, "//input[@inputmode='numeric']")
        codigo = ler_codigo_email()
        if not codigo:
            return None

        code_input.send_keys(codigo)
        _wait_clickable(By.XPATH, "//button[contains(.,'Confirmar')]").click()

        # ✅ ESPERA O LOGIN FINALIZAR (PASSO CRÍTICO)
        WebDriverWait(driver, 30).until(
            lambda d: "login" not in d.current_url.lower()
        )

        # ✅ ESPERA O REACT CARREGAR
        WebDriverWait(driver, 30).until(
            EC.presence_of_element_located((By.TAG_NAME, "body"))
        )

        time.sleep(2)

        print("✅ Sessão autenticada com sucesso")
        return driver

    except Exception as e:
        print("❌ ERRO LOGIN:", e)
        return None


# ================================
# IR PARA GESTOR
# ================================
def ir_para_gestor_escalas():
    try:
        driver.get("https://franqueado.entregolog.com/logistic-operator/shift-schedule")

        WebDriverWait(driver, 30).until(
            EC.presence_of_element_located(
                (By.XPATH, "//*[contains(text(),'Gestor de Escalas')]")
            )
        )
        return True, "ok"

    except Exception as e:
        return False, f"Erro abrindo Gestor: {e}"

# ================================
# FILTROS (ESTÁVEL)
# ================================
def aplicar_filtros_praca_sub_turno(praca, subpraca, turno):
    try:
        btn = _wait_clickable(By.XPATH, "//button[contains(.,'Filtros')]")
        driver.execute_script("arguments[0].click();", btn)

        # PRAÇA
        ip = _wait(By.XPATH, "//input[contains(@placeholder,'praça')]")
        ip.send_keys(praca)
        _wait_clickable(By.XPATH, "//div[@role='option']").click()

        # SUB
        isb = _wait(By.XPATH, "//input[contains(@placeholder,'sub')]")
        isb.send_keys(subpraca)
        _wait_clickable(By.XPATH, "//div[@role='option']").click()

        # TURNO
        it = _wait(By.XPATH, "//input[contains(@placeholder,'Turno')]")
        it.send_keys(turno.split()[0])
        _wait_clickable(By.XPATH, "//div[@role='option']").click()

        _wait_clickable(By.XPATH, "//button[contains(.,'Aplicar')]").click()
        time.sleep(2)

        return True, "ok"

    except Exception as e:
        return False, f"Erro aplicando filtros: {e}"

# ================================
# ABRIR LINHA
# ================================
def abrir_linha_primeira_visivel(turno, subpraca):
    linhas = driver.find_elements(By.XPATH, "//tbody/tr")
    for tr in linhas:
        txt = tr.text.upper()
        if turno.split()[0].upper() in txt and subpraca.upper() in txt:
            seta = tr.find_element(By.XPATH, ".//button | .//a")
            driver.execute_script("arguments[0].click();", seta)
            time.sleep(1)
            return True, "ok"
    return False, "Linha não encontrada"

# ================================
# INCLUIR
# ================================
def incluir_entregador(cpf, praca, subpraca, turno):
    cpf = re.sub(r"\D", "", cpf)

    ok, msg = ir_para_gestor_escalas()
    if not ok:
        return {"success": False, "message": msg}

    ok, msg = aplicar_filtros_praca_sub_turno(praca, subpraca, turno)
    if not ok:
        return {"success": False, "message": msg}

    ok, msg = abrir_linha_primeira_visivel(turno, subpraca)
    if not ok:
        return {"success": False, "message": msg}

    _wait_clickable(By.XPATH, "//button[contains(.,'Prosseguir')]").click()

    campo = _wait_clickable(By.XPATH, "//input[contains(@placeholder,'CPF')]")
    campo.send_keys(cpf)

    campo.find_element(By.XPATH, "following::button[1]").click()

    try:
        _wait_clickable(By.XPATH, "//button[contains(.,'Concluir')]", 5).click()
    except:
        pass

    return {"success": True, "message": "Incluído com sucesso"}

# ================================
# REMOVER
# ================================
def remover_entregador(cpf, praca, subpraca, turno, motivo=None):
    cpf = re.sub(r"\D", "", cpf)

    ok, msg = ir_para_gestor_escalas()
    if not ok:
        return {"success": False, "message": msg}

    _wait_clickable(By.XPATH, "//button[contains(.,'Filtros')]").click()
    campo = _wait_clickable(By.XPATH, "//input[contains(@placeholder,'CPF')]")
    campo.send_keys(cpf)
    _wait_clickable(By.XPATH, "//button[contains(.,'Aplicar')]").click()

    ok, msg = abrir_linha_primeira_visivel(turno, subpraca)
    if not ok:
        return {"success": False, "message": msg}

    _wait_clickable(By.XPATH, "//button[contains(.,'Prosseguir')]").click()

    item = _wait(By.XPATH, f"//*[contains(text(),'{cpf}') or contains(text(),'{_format_cpf(cpf)}')]")
    item.find_element(By.XPATH, ".//button").click()

    _wait_clickable(By.XPATH, "//button[contains(.,'Confirmar') or contains(.,'Remover')]").click()

    try:
        _wait_clickable(By.XPATH, "//button[contains(.,'Concluir')]", 5).click()
    except:
        pass

    return {"success": True, "message": "Removido com sucesso"}
