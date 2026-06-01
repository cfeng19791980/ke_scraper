import time
import os
from bs4 import BeautifulSoup
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
import sqlite3
import json

from .cloak_wrapper import CloakBrowser
from .selenium_wrapper import SeleniumBrowser


class BeikeScraper:
    def __init__(self, use_cloak=False, use_selenium=False, cloak_path=None, cookies_path=None, delay=2, proxies=None, max_retries=3):
        self.use_cloak = use_cloak
        self.use_selenium = use_selenium
        self.delay = delay
        self.session = requests.Session()
        self.cloak = None
        self.selenium = None
        self.proxies = proxies

        # Setup retries for requests
        retries = Retry(total=max_retries, backoff_factor=1, status_forcelist=(500, 502, 503, 504))
        adapter = HTTPAdapter(max_retries=retries)
        self.session.mount("https://", adapter)
        self.session.mount("http://", adapter)
        if proxies:
            self.session.proxies.update(proxies)

        if use_cloak:
            try:
                self.cloak = CloakBrowser(cloak_path)
            except FileNotFoundError:
                self.cloak = None

        if use_selenium:
            try:
                # pass cookies_path so Selenium can reuse logged-in session if provided
                self.selenium = SeleniumBrowser(cookies_path=cookies_path)
            except Exception:
                self.selenium = None

        if cookies_path and os.path.exists(cookies_path):
            with open(cookies_path, "r", encoding="utf-8") as f:
                cookies = json.load(f)
            if isinstance(cookies, dict):
                self.session.cookies.update(cookies)
            elif isinstance(cookies, list):
                # Support list format (e.g. from Selenium export)
                for c in cookies:
                    if c.get("value"):
                        self.session.cookies.set(
                            c["name"], c["value"],
                            domain=c.get("domain", ""),
                            path=c.get("path", "/"),
                        )

    def get_html(self, url, timeout=20):
        # Prefer cloak if available, else selenium if requested
        if self.cloak and self.use_cloak:
            last_exc = None
            for _ in range(3):
                try:
                    html = self.cloak.fetch(url, timeout=timeout)
                    # randomized delay to reduce detectability
                    import random

                    time.sleep(self.delay * random.uniform(0.5, 1.5))
                    return html
                except Exception as e:
                    last_exc = e
                    time.sleep(self.delay)
            # fallback to requests
            try:
                resp = self.session.get(url, timeout=timeout)
                resp.raise_for_status()
                import random

                time.sleep(self.delay * random.uniform(0.5, 1.5))
                return resp.text
            except Exception:
                raise last_exc

        if self.selenium and self.use_selenium:
            try:
                html = self.selenium.fetch(url, timeout=timeout)
                time.sleep(self.delay)
                return html
            except Exception:
                # fallback to requests
                pass

        # Requests path with retries
        resp = self.session.get(url, timeout=timeout)
        resp.raise_for_status()
        import random

        time.sleep(self.delay * random.uniform(0.5, 1.5))
        return resp.text

    def parse_list_page(self, html):
        soup = BeautifulSoup(html, "lxml")
        items = []
        candidates = soup.select(".sellListContent li") or soup.select("li.clear") or soup.select(".info.clear")
        for li in candidates:
            a = li.select_one(".title a") or li.select_one("a.VIEWDATA") or li.find("a")
            if not a:
                continue
            link = a.get("href")
            # extract id from link like /ershoufang/123456789.html
            hid = None
            if link:
                import re

                m = re.search(r"/(\d+)\.html", link)
                if m:
                    hid = m.group(1)
            title = a.get_text(strip=True)

            total_price = None
            tp = li.select_one(".totalPrice") or li.select_one(".priceInfo .totalPrice")
            if tp:
                total_price = tp.get_text(separator="", strip=True)

            unit_price = None
            up = li.select_one(".unitPrice")
            if up:
                unit_price = up.get_text(separator="", strip=True)

            items.append({"hid": hid, "title": title, "link": link, "total_price": total_price, "unit_price": unit_price})
        return items

    def fetch_listings(self, start_url, max_pages=2):
        results = []
        for p in range(1, max_pages + 1):
            if "pg" in start_url:
                url = start_url.replace("pg1", f"pg{p}")
            else:
                url = start_url.rstrip("/") + f"/pg{p}/"

            html = self.get_html(url)
            results.extend(self.parse_list_page(html))

        return results

    def fetch_detail(self, url):
        # Only process valid ke.com er shou fang detail URLs
        import re
        if not url or not re.search(r"ke\.com/ershoufang/\d+\.html", url):
            return {}
        html = self.get_html(url)
        soup = BeautifulSoup(html, "lxml")
        out = {}

        # title
        title = soup.select_one(".main .title") or soup.select_one(".house-title") or soup.select_one(".title")
        if title:
            out["title"] = title.get_text(strip=True)

        # price
        tp = soup.select_one(".totalPrice .num") or soup.select_one(".price .total") or soup.select_one(".totalPrice")
        if tp:
            out["total_price"] = tp.get_text(separator="", strip=True)
        up = soup.select_one(".unitPrice")
        if up:
            out["unit_price"] = up.get_text(separator="", strip=True)

        # basic attributes: area, layout, orientation, floor, year
        info = soup.select_one(".houseInfo") or soup.select_one(".base")
        if info:
            text = info.get_text(separator="|", strip=True)
            out["house_info_raw"] = text
            # extract layout like 3室2厅
            import re

            m = re.search(r"(\d+室\d+厅|\d+室)", text)
            if m:
                out["layout"] = m.group(1)
            m2 = re.search(r"([\d\.]+)\s*平米", text)
            if m2:
                out["area_sqm"] = m2.group(1)

        # community
        comm = soup.select_one(".communityName a") or soup.select_one(".xiaoquName")
        if comm:
            out["community"] = comm.get_text(strip=True)

        # publish time /关注
        follow = soup.select_one(".followInfo")
        if follow:
            out["follow_raw"] = follow.get_text(separator="", strip=True)

        return out

    def save_csv(self, rows, path):
        import pandas as pd

        df = pd.DataFrame(rows)
        df.to_csv(path, index=False, encoding="utf-8-sig")

    def save_sqlite(self, rows, path, table_name="listings"):
        import pandas as pd

        df = pd.DataFrame(rows)
        conn = sqlite3.connect(path)
        df.to_sql(table_name, conn, if_exists="replace", index=False)
        conn.close()