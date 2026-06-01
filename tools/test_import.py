"""Test that import works and scraper can fetch data"""
import sys
import os

# Add project root to path
_proj_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _proj_root not in sys.path:
    sys.path.insert(0, _proj_root)

print(f"Project root: {_proj_root}")
print(f"sys.path[0]: {sys.path[0]}")

from src.scraper import BeikeScraper
print("Import OK")

s = BeikeScraper(use_selenium=False, cookies_path='cookies.json')
print(f"Cookies loaded: {len(s.session.cookies)}")

html = s.get_html('https://fz.ke.com/ershoufang/pg201/')
items = s.parse_list_page(html)
print(f"Items: {len(items)}")