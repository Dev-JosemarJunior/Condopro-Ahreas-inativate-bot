from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from time import sleep
from secret import URL_LOGIN, URL_BASE


# --- CONFIGURAÇÕES ---


IGNORAR = {"0001", "0011", "0014", "0030", "0059", "0120", "0133", "0138", "0178", "0279",
           "0281", "0338", "0339", "0429", "0504", "0507", "0675", "1001", "9999"}

# --- CONFIGURAÇÃO DO CHROME ---
options = Options()
options.add_argument("--start-maximized")

driver = webdriver.Chrome(options=options)
wait = WebDriverWait(driver, 12)  # timeout padrão

def try_click_locators(driver, wait, locators, clickable=True, short_timeout=4):
    """
    Tenta vários localizadores (lista de tuples (By, selector)).
    Se clickable=True usa element_to_be_clickable, senão presence_of_element_located.
    Retorna True se clicou em algum, False caso contrário.
    """
    for by, sel in locators:
        try:
            if clickable:
                el = WebDriverWait(driver, short_timeout).until(EC.element_to_be_clickable((by, sel)))
            else:
                el = WebDriverWait(driver, short_timeout).until(EC.presence_of_element_located((by, sel)))
            try:
                el.click()
            except Exception:

                driver.execute_script("arguments[0].click();", el)
            return True
        except Exception:
            continue
    return False

def click_radio_or_label_for_text(driver, wait, text_variants):
    """
    Tenta localizar um label contendo o texto (por exemplo 'não era para publicar')
    e clicar no input associado (via for=) ou no próprio input dentro do label.
    """
    for text in text_variants:

        xpath_label = f"//label[contains(normalize-space(string(.)), '{text}')]"
        try:
            lbl = WebDriverWait(driver, 3).until(EC.presence_of_element_located((By.XPATH, xpath_label)))

            for_attr = lbl.get_attribute("for")
            if for_attr:
                try:
                    inp = driver.find_element(By.ID, for_attr)
                    driver.execute_script("arguments[0].click();", inp)
                    return True
                except Exception:
                    pass

            try:
                inp = lbl.find_element(By.XPATH, ".//input")
                driver.execute_script("arguments[0].click();", inp)
                return True
            except Exception:

                try:
                    driver.execute_script("arguments[0].click();", lbl)
                    return True
                except Exception:
                    pass
        except Exception:
            continue
    return False

# --- LOGIN MANUAL ---
print("🔐 Abrindo página de login...")
driver.get(URL_LOGIN)
print("⏳ Aguarde 15 segundos para fazer login manualmente...")
sleep(15)

print("✅ Login presumido concluído. Iniciando o processo de abertura das páginas...")

range_inicial = 1
range_final = 855

for codigo in range(range_inicial, range_final):
    codigo_str = str(codigo).zfill(4)
    if codigo_str in IGNORAR:
        print(f"⏭ Ignorando {codigo_str}")
        continue

    url = f"{URL_BASE}{codigo_str}"
    driver.get(url)
    print(f"Abrindo {url}")

    try:
        wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
    except Exception:
        pass

    try:
        radio_nao = driver.find_element(By.XPATH, "//input[@type='radio' and @value='Não era para publicar']")
        driver.execute_script("arguments[0].click();", radio_nao)
        print(f"✔ [{codigo_str}] selecionou 'Não era para publicar'")
    except Exception:
        print(f"✖ [{codigo_str}] NÃO encontrou a opção 'Não era para publicar'")

    sleep(0.5)  

    try:
        btn_confirmar = driver.find_element(By.XPATH, "//input[@type='submit' and @value='Confirmar']")
        driver.execute_script("arguments[0].click();", btn_confirmar)
        print(f"✔ [{codigo_str}] clicou em 'Confirmar'")
    except Exception:
        print(f"✖ [{codigo_str}] NÃO encontrou o botão 'Confirmar'")

    print(f"⏱ [{codigo_str}] aguardando 5s para processamento...")
    sleep(2.5)


print("🏁 Processo concluído com sucesso.")
driver.quit()
