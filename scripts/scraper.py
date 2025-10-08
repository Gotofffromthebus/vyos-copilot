# Файл: scraper.py
import os
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import time

# --- НАСТРОЙКИ ---
BASE_URL = "https://docs.vyos.io/en/latest/"
OUTPUT_DIR = "vyos_knowledge_base" # Имя папки, куда будут сохраняться знания

# --- ОСНОВНЫЕ ФУНКЦИИ ---

def get_all_doc_links(start_url: str) -> set:
    """
    Находит все уникальные ссылки на страницы документации, начиная со стартовой.
    """
    print(f"[Link Collector] Начинаю поиск ссылок с {start_url}...")
    try:
        response = requests.get(start_url)
        response.raise_for_status() # Проверяем, что страница доступна
    except requests.exceptions.RequestException as e:
        print(f"[!] ОШИБКА: Не удалось скачать стартовую страницу: {e}")
        return set()

    soup = BeautifulSoup(response.text, 'html.parser')
    links = set()
    
    # Ищем все теги <a>, которые содержат ссылки
    for link in soup.find_all('a', href=True):
        href = link['href']
        
        # Превращаем относительные ссылки (e.g., '../firewall.html') в абсолютные
        full_url = urljoin(start_url, href)
        
        # Нам нужны только ссылки, которые ведут на другие страницы документации
        # и находятся в той же "директории" 'latest'. Исключаем внешние ссылки.
        if full_url.startswith(BASE_URL) and full_url.endswith('.html'):
            links.add(full_url)
            
    print(f"[Link Collector] Найдено {len(links)} уникальных ссылок на страницы документации.")
    return links

def scrape_and_save(url: str, output_dir: str):
    """
    Скачивает одну страницу, извлекает основной текст и сохраняет в файл.
    """
    try:
        response = requests.get(url)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Ищем основной контейнер с контентом. На сайте docs.vyos.io это тег <div role="main">.
        # Это позволяет нам игнорировать меню, навигацию и прочий "мусор".
        main_content = soup.find('div', attrs={'role': 'main'})
        
        if not main_content:
            print(f"  [Scraper] Не найден основной контент на странице: {url}")
            return

        # Извлекаем весь текст из этого контейнера
        text = main_content.get_text(separator='\n', strip=True)
        
        # Генерируем имя файла из URL, заменяя символы на '_'
        # Пример: .../configuration/firewall/nat.html -> configuration_firewall_nat.txt
        filename = url.replace(BASE_URL, "").replace("/", "_").replace(".html", ".txt")
        filepath = os.path.join(output_dir, filename)
        
        # Сохраняем текст в файл
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(text)
        
        print(f"  [Scraper] Сохранено: {filename}")

    except requests.exceptions.RequestException as e:
        print(f"  [!] ОШИБКА при скачивании {url}: {e}")

# --- ГЛАВНЫЙ БЛОК ---

if __name__ == "__main__":
    print("--- Запуск Сборщика Знаний VyOS ---")
    
    # Создаем папку для нашей базы знаний, если ее нет
    if not os.path.exists(OUTPUT_DIR):
        print(f"Создаю директорию: {OUTPUT_DIR}")
        os.makedirs(OUTPUT_DIR)
        
    # 1. Получаем список всех страниц для скачивания
    all_links = get_all_doc_links(BASE_URL)
    
    if not all_links:
        print("Не удалось найти ссылки. Завершаю работу.")
    else:
        # 2. Проходим по каждой ссылке и скачиваем ее содержимое
        print(f"\n[Scraper] Начинаю скачивание {len(all_links)} страниц...")
        for i, link in enumerate(all_links):
            print(f"Обрабатываю страницу {i+1}/{len(all_links)}: {link}")
            scrape_and_save(link, OUTPUT_DIR)
            time.sleep(0.1) # Небольшая задержка, чтобы не перегружать сервер
            
        print("\n[+] УСПЕХ! Сбор базы знаний завершен.")
        print(f"Все файлы сохранены в папку: {OUTPUT_DIR}")
