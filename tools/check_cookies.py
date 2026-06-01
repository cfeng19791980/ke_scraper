import json
import requests
from bs4 import BeautifulSoup

# Load cookies
with open('cookies.json', 'r', encoding='utf-8') as f:
    cookies_list = json.load(f)

s = requests.Session()
s.headers.update({'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'})
for c in cookies_list:
    if c.get('value'):
        s.cookies.set(c['name'], c['value'], domain=c.get('domain', ''), path=c.get('path', '/'))

# Test page 201
url = 'https://fz.ke.com/ershoufang/pg201/'
resp = s.get(url, timeout=20)
print(f'Status: {resp.status_code}')
print(f'Final URL: {resp.url}')
print(f'Login redirect: {"clogin.ke.com" in resp.url}')

soup = BeautifulSoup(resp.text, 'lxml')
items = soup.select('.sellListContent li') or soup.select('li.clear')
print(f'Items: {len(items)}')

# Also test page 1 to compare
url2 = 'https://fz.ke.com/ershoufang/pg1/'
resp2 = s.get(url2, timeout=20)
print(f'\nPage 1 - Status: {resp2.status_code}')
print(f'Page 1 - Final URL: {resp2.url}')
print(f'Page 1 - Login redirect: {"clogin.ke.com" in resp2.url}')
soup2 = BeautifulSoup(resp2.text, 'lxml')
items2 = soup2.select('.sellListContent li') or soup2.select('li.clear')
print(f'Page 1 - Items: {len(items2)}')