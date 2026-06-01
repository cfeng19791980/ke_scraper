"""
Interactive helper: open a non-headless browser, let user login, save cookies to cookies.json
Run:
  .venv\Scripts\python.exe tools\save_login_cookies.py
"""
import sys
from pathlib import Path
# ensure project root on path
proj_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(proj_root))

import json
import time
from src.selenium_wrapper import SeleniumBrowser

OUT = Path("cookies.json")

if __name__ == '__main__':
    print("Starting browser (non-headless). Please complete login in the opened window.")
    b = SeleniumBrowser(headless=False)
    try:
        # open site that triggers login or shows current session
        b.driver.get("https://fz.ke.com/ershoufang/pg1/")
        input("After you finish logging in, press Enter here to save cookies...\n")
        cookies = b.driver.get_cookies()
        with open(OUT, 'w', encoding='utf-8') as f:
            json.dump(cookies, f, ensure_ascii=False, indent=2)
        print(f"Saved {len(cookies)} cookies to {OUT}")
    finally:
        b.close()
