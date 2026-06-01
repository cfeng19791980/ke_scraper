from src.scraper import BeikeScraper
from bs4 import BeautifulSoup

s = BeikeScraper(use_selenium=True, cookies_path='cookies.json')
html = s.get_html('https://fz.ke.com/ershoufang/pg201/')

# Save HTML to file for inspection
with open('selenium_output.html', 'w', encoding='utf-8') as f:
    f.write(html)

print(f'HTML length: {len(html)}')
print(f'Contains login: {"clogin.ke.com" in html}')
print(f'Contains 登录: {"登录" in html}')
print(f'Contains sellListContent: {".sellListContent" in html}')

soup = BeautifulSoup(html, 'lxml')
items = soup.select('.sellListContent li') or soup.select('li.clear')
print(f'Items: {len(items)}')

# Also check what the page title is
title = soup.title.string if soup.title else 'No title'
print(f'Title: {title[:100]}')