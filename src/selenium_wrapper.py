from pathlib import Path
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
import time
import json
import urllib.parse


class SeleniumBrowser:
    def __init__(self, chromedriver_path=None, chrome_binary=None, cookies_path=None, headless=True):
        # Defaults to cloak browser bundle locations
        default_dir = Path(r"C:\Users\10341\workspace\cloakbrowser-binary")
        self.chromedriver = Path(chromedriver_path) if chromedriver_path else default_dir / "chromedriver.exe"
        self.chrome_binary = Path(chrome_binary) if chrome_binary else default_dir / "chrome.exe"
        self.cookies_path = Path(cookies_path) if cookies_path else None
        if not self.chromedriver.exists():
            raise FileNotFoundError(f"chromedriver not found at {self.chromedriver}")
        if not self.chrome_binary.exists():
            raise FileNotFoundError(f"chrome binary not found at {self.chrome_binary}")

        opts = Options()
        if headless:
            opts.add_argument("--headless=new")
        opts.add_argument("--disable-gpu")
        opts.add_argument("--no-sandbox")
        opts.add_argument("--disable-dev-shm-usage")
        opts.binary_location = str(self.chrome_binary)

        service = Service(str(self.chromedriver))
        self.driver = webdriver.Chrome(service=service, options=opts)

    def fetch(self, url, timeout=30):
        self.driver.set_page_load_timeout(timeout)
        # If cookies file provided, try to load cookies into the browser for the target domain
        try:
            if self.cookies_path and self.cookies_path.exists():
                parsed = urllib.parse.urlparse(url)
                base = f"{parsed.scheme}://{parsed.netloc}"
                # open base to allow adding cookies for the domain
                try:
                    self.driver.get(base)
                except Exception:
                    # ignore page load issues for base
                    pass
                time.sleep(0.3)
                try:
                    with open(self.cookies_path, 'r', encoding='utf-8') as f:
                        cookies = json.load(f)
                except Exception:
                    cookies = []
                for c in cookies:
                    ck = {k: c[k] for k in ("name", "value") if k in c}
                    if 'domain' in c:
                        ck['domain'] = c['domain']
                    if 'path' in c:
                        ck['path'] = c['path']
                    if 'expiry' in c:
                        try:
                            ck['expiry'] = int(c['expiry'])
                        except Exception:
                            pass
                    try:
                        self.driver.add_cookie(ck)
                    except Exception:
                        # ignore cookies that cannot be added
                        pass
                time.sleep(0.2)
        except Exception:
            pass

        self.driver.get(url)
        # wait briefly for JS
        time.sleep(1)
        return self.driver.page_source

    def close(self):
        try:
            self.driver.quit()
        except Exception:
            pass
