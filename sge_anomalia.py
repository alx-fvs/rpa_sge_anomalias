import os
import time
from pathlib import Path

from dotenv import load_dotenv
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from webdriver_manager.chrome import ChromeDriverManager

load_dotenv()  # Carrega URLs e credenciais do usuário robótico

DOWNLOAD_DIR = Path(os.getenv("DOWNLOAD_DIR", "C:/Users/Public/Downloads"))
REPORT_GLOB = os.getenv("REPORT_GLOB", "REPORT_EVENTS_*.xlsx")
OUTPUT_FILENAME = os.getenv("OUTPUT_FILENAME", "anomalias.xlsx")


def build_driver(download_dir: Path) -> webdriver.Chrome:
    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_experimental_option(
        "prefs", {"download.default_directory": str(download_dir.resolve())}
    )
    service = Service(ChromeDriverManager().install())
    return webdriver.Chrome(service=service, options=chrome_options)


def wait_and_click(wait: WebDriverWait, xpath: str) -> None:
    wait.until(EC.element_to_be_clickable((By.XPATH, xpath))).click()


def wait_for_download(download_dir: Path, pattern: str, timeout: int = 30) -> Path:
    deadline = time.time() + timeout
    while time.time() < deadline:
        matches = sorted(download_dir.glob(pattern), key=lambda p: p.stat().st_mtime, reverse=True)
        if matches:
            return matches[0]
        time.sleep(1)
    raise TimeoutError(f"Arquivo correspondente a '{pattern}' não encontrado em {timeout}s.")


def main() -> None:
    DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)
    driver = build_driver(DOWNLOAD_DIR)
    wait = WebDriverWait(driver, 20)

    try:
        # Login no portal corporativo
        driver.get(os.environ["APP_URL"])
        wait.until(
            EC.presence_of_element_located(
                (By.XPATH, "/html/body/form/div[3]/div[2]/div[1]/center/table/tbody/tr[2]/td/div/div/table/tbody/tr[1]/td[2]/input")
            )
        ).send_keys(os.environ["APP_USER"])
        driver.find_element(
            By.XPATH, "/html/body/form/div[3]/div[2]/div[1]/center/table/tbody/tr[2]/td/div/div/table/tbody/tr[2]/td[2]/input"
        ).send_keys(os.environ["APP_PASSWORD"])
        wait_and_click(wait, "/html/body/form/div[3]/div[2]/div[1]/center/table/tbody/tr[2]/td/div/div/center/div[1]/div")

        # Acesso à tela de exportação do relatório em Excel
        driver.get(os.environ["EXPORT_URL"])
        wait_and_click(wait, "/html/body/form/div[4]/div[2]/table/tbody/tr[2]/td/table[1]/tbody/tr[2]/td/table[1]/tbody/tr[2]/td/div/table/tbody/tr/td[1]/table/tbody/tr/td[2]/img")  # Tipo de análise
        wait_and_click(wait, "/html/body/form/div[4]/div[2]/table/tbody/tr[2]/td/div[2]/div/div[1]/div/table/tbody/tr[1]/td/input")  # Mostrar todos
        wait_and_click(wait, "/html/body/form/div[4]/div[2]/table/tbody/tr[2]/td/div[2]/div/div[2]/div/table/tbody/tr/td[1]/div/div/span")  # Botão OK
        wait_and_click(wait, "/html/body/form/div[4]/div[2]/table/tbody/tr[1]/td[1]/div/div[1]/ul/li/div/span")  # Menu Ferramentas
        wait_and_click(wait, "/html/body/form/div[4]/div[2]/table/tbody/tr[1]/td[1]/div/div[2]/div/ul/li[3]/div[1]/span")  # Opção Exportar
        wait_and_click(wait, "/html/body/form/div[4]/div[2]/table/tbody/tr[1]/td[1]/div/div[4]/div/ul/li[3]/div/span")  # Dados brutos (.xlsx)

        # Aguarda o download e padroniza o arquivo para a próxima etapa do ETL
        downloaded_file = wait_for_download(DOWNLOAD_DIR, REPORT_GLOB, timeout=30)
        target_file = DOWNLOAD_DIR / OUTPUT_FILENAME
        if target_file.exists():
            target_file.unlink()
        downloaded_file.rename(target_file)
    finally:
        driver.quit()


if __name__ == "__main__":
    main()
