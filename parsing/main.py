import re
import requests
from bs4 import BeautifulSoup as BS

URL = 'https://fortnite.gg/player-count'
HEADERS = {
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8',
    'Accept-Language': 'ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7',
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
}


def get_html(url, params=None):
    return requests.get(url, headers=HEADERS, params=params)


def get_data(html):
    bs = BS(html, features='html.parser')

    labels = [
        'ONLINE NOW',
        'IN-MATCH NOW',
        '24-HOUR IN-MATCH PEAK',
        'ALL-TIME PEAK YESTERDAY'
    ]
    top_stats = {}

    for label_text in labels:
        label_node = bs.find(string=re.compile(rf'^{label_text}$', re.IGNORECASE))
        if label_node and label_node.parent:
            block_text = label_node.parent.parent.get_text(' ', strip=True)
            match = re.search(r'[\d,]+', block_text)
            top_stats[label_text] = match.group(0) if match else 'Не найдено'

    return top_stats


def parsing_fortnite():
    response = get_html(URL)
    if response.status_code == 200:
        top_stats = get_data(response.text)
        for name, value in top_stats.items():
            print(f'{name}: {value}')
    else:
        raise Exception(f'Ошибка парсинга! Код: {response.status_code}')


if __name__ == '__main__':
    parsing_fortnite()