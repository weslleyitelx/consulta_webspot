import os
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from dotenv import load_dotenv

# Carregar variáveis do arquivo .env
load_dotenv()

# Configurações do .env
USERNAME = os.getenv('USERNAME_LOGIN')
PASSWORD = os.getenv('PASSWORD_LOGIN')
DATA_INICIAL = os.getenv('DATA_INICIAL')
DATA_FINAL = os.getenv('DATA_FINAL')
DOWNLOAD_DIR = os.getenv('DOWNLOAD_DIR', os.getcwd())

# URLs - PAJUCARA EXPRESS
BASE_URL = "https://pajucaraexpress.gdi.net.br/"
RELATORIO_URL = "https://pajucaraexpress.gdi.net.br/login/member-index.php?governanca=governanca_relatorio_limpeza"

# XPaths
XPATH_USERNAME = "/html/body/div/div/div[2]/div/div[1]/div[1]/form/div[1]/input"
XPATH_PASSWORD = "/html/body/div/div/div[2]/div/div[1]/div[1]/form/div[2]/input"
XPATH_DATA_INICIAL = "/html/body/div[3]/div/div[2]/div[2]/div/div/div/div/form/div/div[2]/div/div[1]/div/div[5]/div[1]/div/div/input"
XPATH_DATA_FINAL = "/html/body/div[3]/div/div[2]/div[2]/div/div/div/div/form/div/div[2]/div/div[1]/div/div[5]/div[2]/div/div/input"
XPATH_BAIXAR_XLSX = "/html/body/div[3]/div/div[2]/div[2]/div/div/div/div/form[2]/div/div[2]/div/div[1]/div[2]/div/button[3]"

def configurar_driver():
    """Configura o driver do Chrome com opções de download"""
    chrome_options = Options()
    
    # Configurar diretório de download
    prefs = {
        "download.default_directory": DOWNLOAD_DIR,
        "download.prompt_for_download": False,
        "download.directory_upgrade": True,
        "safebrowsing.enabled": True
    }
    chrome_options.add_experimental_option("prefs", prefs)
    
    driver = webdriver.Chrome(options=chrome_options)
    driver.maximize_window()
    
    return driver

def encontrar_elemento(driver, wait, xpath, nome_campo):
    """Tenta encontrar elemento usando diferentes estratégias"""
    try:
        elemento = wait.until(EC.presence_of_element_located((By.XPATH, xpath)))
        return elemento
    except:
        print(f"⚠️ Não encontrou {nome_campo} pelo XPath, tentando outras estratégias...")
        
        if "input" in xpath.lower():
            try:
                if nome_campo == "usuário":
                    inputs = driver.find_elements(By.CSS_SELECTOR, "input[type='text'], input[name*='user'], input[name*='login'], input[id*='user'], input[id*='login']")
                    if inputs:
                        print(f"✓ Encontrado {nome_campo} por CSS selector alternativo")
                        return inputs[0]
                
                if nome_campo == "senha":
                    inputs = driver.find_elements(By.CSS_SELECTOR, "input[type='password']")
                    if inputs:
                        print(f"✓ Encontrado {nome_campo} por CSS selector alternativo")
                        return inputs[0]
            except:
                pass
        
        raise Exception(f"❌ Não foi possível encontrar o elemento: {nome_campo}")

def fazer_login(driver):
    """Realiza o login no sistema"""
    print("📝 Acessando página de login...")
    driver.get(BASE_URL)
    
    wait = WebDriverWait(driver, 20)
    time.sleep(2)
    
    print(f"👤 Preenchendo usuário: {USERNAME}")
    campo_usuario = encontrar_elemento(driver, wait, XPATH_USERNAME, "usuário")
    campo_usuario.clear()
    campo_usuario.send_keys(USERNAME)
    
    print("🔒 Preenchendo senha...")
    campo_senha = encontrar_elemento(driver, wait, XPATH_PASSWORD, "senha")
    campo_senha.clear()
    campo_senha.send_keys(PASSWORD)
    
    print("🚀 Realizando login...")
    campo_senha.submit()
    
    time.sleep(5)
    print("✅ Login realizado com sucesso!")

def acessar_relatorio(driver):
    """Acessa a página do relatório"""
    print("📊 Acessando página de relatórios...")
    driver.get(RELATORIO_URL)
    time.sleep(2)
    print("✅ Página de relatórios carregada!")

def preencher_campo_com_javascript(driver, elemento, valor):
    """Preenche um campo usando JavaScript"""
    try:
        driver.execute_script("arguments[0].removeAttribute('readonly')", elemento)
        driver.execute_script("arguments[0].removeAttribute('disabled')", elemento)
        driver.execute_script("arguments[0].click()", elemento)
        time.sleep(0.3)
        
        try:
            elemento.clear()
            elemento.send_keys(valor)
        except:
            driver.execute_script(f"arguments[0].value = '{valor}'", elemento)
            
        driver.execute_script("arguments[0].dispatchEvent(new Event('input', { bubbles: true }))", elemento)
        driver.execute_script("arguments[0].dispatchEvent(new Event('change', { bubbles: true }))", elemento)
        
        return True
    except Exception as e:
        print(f"⚠️ Erro ao preencher com JavaScript: {e}")
        return False

def filtrar_periodo(driver):
    """Preenche os campos de data inicial e final"""
    wait = WebDriverWait(driver, 20)
    
    print(f"📅 Preenchendo data inicial: {DATA_INICIAL}")
    try:
        campo_data_inicial = wait.until(EC.presence_of_element_located((By.XPATH, XPATH_DATA_INICIAL)))
    except:
        print("⚠️ Tentando encontrar campo de data inicial por CSS...")
        campos_data = driver.find_elements(By.CSS_SELECTOR, "input[type='text'], input[type='date']")
        if len(campos_data) >= 2:
            campo_data_inicial = campos_data[0]
        else:
            raise Exception("Campo de data inicial não encontrado")
    
    preencher_campo_com_javascript(driver, campo_data_inicial, DATA_INICIAL)
    time.sleep(1)
    
    print(f"📅 Preenchendo data final: {DATA_FINAL}")
    try:
        campo_data_final = driver.find_element(By.XPATH, XPATH_DATA_FINAL)
    except:
        print("⚠️ Tentando encontrar campo de data final por CSS...")
        campos_data = driver.find_elements(By.CSS_SELECTOR, "input[type='text'], input[type='date']")
        if len(campos_data) >= 2:
            campo_data_final = campos_data[1]
        else:
            raise Exception("Campo de data final não encontrado")
    
    preencher_campo_com_javascript(driver, campo_data_final, DATA_FINAL)
    time.sleep(1)
    
    print("✅ Período preenchido!")

def clicar_buscar(driver):
    """Clica no botão Buscar para processar o filtro"""
    wait = WebDriverWait(driver, 20)
    
    print("🔍 Clicando no botão Buscar...")
    
    botao_buscar = None
    
    try:
        botao_buscar = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "button.btn-success[type='submit']")))
        print("✓ Botão Buscar encontrado!")
    except:
        try:
            botoes = driver.find_elements(By.XPATH, "//button[.//i[contains(@class, 'la-search')]]")
            if botoes:
                botao_buscar = botoes[0]
                print("✓ Botão Buscar encontrado por ícone!")
        except:
            pass
    
    if not botao_buscar:
        try:
            botao_buscar = driver.find_element(By.XPATH, "//button[contains(normalize-space(.), 'Buscar')]")
            print("✓ Botão Buscar encontrado por texto!")
        except:
            raise Exception("Botão Buscar não encontrado")
    
    try:
        driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", botao_buscar)
        time.sleep(1)
    except:
        pass
    
    try:
        botao_buscar.click()
    except:
        driver.execute_script("arguments[0].click();", botao_buscar)
    
    print("⏳ Aguardando processamento da busca...")
    time.sleep(5)
    print("✅ Busca realizada!")

def baixar_xlsx(driver):
    """Clica no botão para baixar o arquivo XLSX"""
    wait = WebDriverWait(driver, 20)
    
    print("⬇️ Iniciando download do arquivo XLSX...")
    time.sleep(2)
    
    botao_baixar = None
    
    try:
        print("🔍 Tentando encontrar botão pelo XPath fornecido...")
        botao_baixar = wait.until(EC.element_to_be_clickable((By.XPATH, XPATH_BAIXAR_XLSX)))
        print("✓ Botão encontrado pelo XPath!")
    except:
        pass
    
    if not botao_baixar:
        try:
            print("🔍 Tentando encontrar botão por texto...")
            botoes = driver.find_elements(By.XPATH, "//button[contains(translate(text(), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'xlsx') or contains(translate(text(), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'excel')]")
            if botoes:
                botao_baixar = botoes[0]
                print("✓ Botão encontrado por texto!")
        except:
            pass
    
    if not botao_baixar:
        try:
            print("🔍 Listando todos os botões...")
            todos_botoes = driver.find_elements(By.TAG_NAME, "button")
            for botao in todos_botoes:
                try:
                    texto = botao.text.strip()
                    if any(palavra in texto.lower() for palavra in ['xlsx', 'excel', 'exportar', 'baixar', 'xls']):
                        botao_baixar = botao
                        print(f"✓ Botão selecionado: '{texto}'")
                        break
                except:
                    continue
        except:
            pass
    
    if not botao_baixar:
        raise Exception("❌ Botão de download XLSX não encontrado")
    
    try:
        driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", botao_baixar)
        time.sleep(1)
    except:
        pass
    
    try:
        botao_baixar.click()
    except:
        driver.execute_script("arguments[0].click();", botao_baixar)
    
    print("⏳ Aguardando conclusão do download...")
    time.sleep(10)
    
    print(f"✅ Download concluído! Arquivo salvo em: {DOWNLOAD_DIR if DOWNLOAD_DIR else os.getcwd()}")

def main():
    """Função principal"""
    driver = None
    
    try:
        print("=" * 60)
        print("🤖 Pajucara Express - Download de Relatório")
        print("=" * 60)
        
        driver = configurar_driver()
        
        fazer_login(driver)
        acessar_relatorio(driver)
        filtrar_periodo(driver)
        clicar_buscar(driver)
        baixar_xlsx(driver)
        
        print("=" * 60)
        print("🎉 Processo concluído com sucesso!")
        print("=" * 60)
        
    except Exception as e:
        print(f"❌ Erro: {str(e)}")
        
        try:
            screenshot_path = os.path.join(DOWNLOAD_DIR if DOWNLOAD_DIR else os.getcwd(), "erro_express.png")
            driver.save_screenshot(screenshot_path)
            print(f"📸 Screenshot salvo em: {screenshot_path}")
        except:
            pass
        
        raise
        
    finally:
        if driver:
            print("🔚 Fechando navegador...")
            time.sleep(2)
            driver.quit()

if __name__ == "__main__":
    main()
