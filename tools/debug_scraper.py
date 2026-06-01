from src.scraper import BeikeScraper
from bs4 import BeautifulSoup

s = BeikeScraper(use_selenium=True, cookies_path='cookies.json')
print(f'selenium obj: {s.selenium}')
print(f'cookies count: {len(s.session.cookies)}')

resp = s.session.get('https://fz.ke.com/ershoufang/pg201/', timeout=20)
print(f'Status: {resp.status_code}')
print(f'Final URL: {resp.url}')
print(f'Login redirect: {"clogin.ke.com" in resp.url}')

soup = BeautifulSoup(resp.text, 'lxml')
items = soup.select('.sellListContent li') or soup.select('li.clear')
print(f'Items: {len(items)}')

# Now test get_html
html = s.get_html('https://fz.ke.com/ershoufang/pg201/')
soup2 = BeautifulSoup(html, 'lxml')
items2 = soup2.select('.sellListContent li') or soup2.select('li.clear')
print(f'get_html items: {len(items2)}')