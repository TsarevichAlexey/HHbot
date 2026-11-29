from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

import requests
import traceback

from config import *

def send_text(html, source_url):
    send_response = requests.post(SERVER, json={
        'source_url': source_url,
        'html': html
    }, headers={

        "Authorization": f"Bearer {SECRET}",
    },
    verify="/root/hh/server.crt",
    timeout=(5, 120))
    send_response.raise_for_status()
    print("Receiver response:", send_response.json())
def main():

    url_hh = [f'https://spb.hh.ru/search/vacancy?ored_clusters=true&area=2&search_field=name&search_field=company_name&search_field=description&enable_snippets=false&hhtmSourceLabel=vacancy_search_list&text=python&accept_temporary=false&experience=noExperience&experience=between1And3&page={i}' for i in range (1,4)]

    # блокирует, если использовать обычный get
    # Добавляет полный набор заголовков

    # Создает TCP соединение, которое хранит куки и заголовки, 
    # позволяет добавить настройки
    
    session = requests.Session()

    # Политика повторных подключений
    retry =  Retry( 
        total =3, # 3 повтора
        connect = 3, # 3 повтора на ошибки соединения
        backoff_factor = 1.5, # экспоненциальная пауза между попытками
        status_forcelist=[429, 500, 502, 503, 504],  # на какие HTTP-коды повторять
    )
    session.headers.update({
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
    "Accept-Language": "ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7", 
        })
    

    adapter = HTTPAdapter(max_retries=retry)
    # Применяет политики подключения к обоим типам запросов
    session.mount('https://',adapter)
    session.mount('http://',adapter)
    
    for url_on in url_hh:
        try:  
            response = session.get(url_on, timeout=30)
            response.raise_for_status()
            
            send_text(response.text, url_on)

        except requests.exceptions.ConnectionError as e:
            msg =  f"⚠️ Соединение оборвано\nURL: {url_on}\n{type(e).__name__}: {e}"
            print(msg)
            continue
        except requests.exceptions.Timeout:
            msg = f"⏱ Таймаут запроса\nURL: {url_on}"
            print(msg)
            continue
        except Exception as e:
            msg = f"❌ Ошибка в main()\nURL: {url_on}\n{type(e).__name__}: {e}"
            print(msg)
            traceback.print_exc()
            continue

main()