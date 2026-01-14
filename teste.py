from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options

caminho = r"C:\Users\Usuario\.wdm\drivers\chromedriver\win64\142.0.7444.175\chromedriver-win32\chromedriver.exe"

chrome_options = Options()
chrome_options.add_argument("--start-maximized")

service = Service(caminho)
driver = webdriver.Chrome(service=service, options=chrome_options)

driver.get("https://www.google.com")
print("Chrome abriu!")
