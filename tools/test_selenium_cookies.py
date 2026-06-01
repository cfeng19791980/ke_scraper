"""Test if selenium can load cookies correctly"""
from src.selenium_wrapper import SeleniumBrowser
import json
import time

b = SeleniumBrowser(headless=True)
b.driver.get('https://fz.ke.com')
time.sleep(1)

cookies = json.load(open('cookies.json'))
success = 0
fail = 0
for c in cookies:
    try:
        ck = {'name': c['name'], 'value': c['value']}
        if 'domain' in c:
            ck['domain'] = c['domain']
        if 'path' in c:
            ck['path'] = c['path']
        b.driver.add_cookie(ck)
        success += 1
    except Exception as e:
        fail += 1
        if 'token' in c['name'] or 'login' in c['name']:
            print(f'FAIL: {c["name"]}: {e}')

print(f'Success: {success}, Fail: {fail}')

# Now try to access page 201
b.driver.get('https://fz.ke.com/ershoufang/pg201/')
time.sleep(2)
print(f'Title: {b.driver.title}')
print(f'URL: {b.driver.current_url}')
print(f'Login redirect: {"clogin.ke.com" in b.driver.current_url}')

b.close()