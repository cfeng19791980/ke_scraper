import sys
import os
# Ensure project root is on path so 'src' package is importable
_proj_root = os.path.dirname(os.path.abspath(__file__))
if _proj_root not in sys.path:
    sys.path.insert(0, _proj_root)

import argparse
import sqlite3
import time
from src.scraper import BeikeScraper


def ensure_table(conn):
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS listings (
            hid TEXT PRIMARY KEY,
            title TEXT,
            link TEXT,
            total_price TEXT,
            unit_price TEXT,
            layout TEXT,
            area_sqm TEXT,
            community TEXT,
            house_info_raw TEXT,
            follow_raw TEXT
        )
        """
    )
    conn.commit()
    # Ensure any newly added columns exist (migration for older DBs)
    required = {
        "layout": "TEXT",
        "area_sqm": "TEXT",
        "community": "TEXT",
        "house_info_raw": "TEXT",
        "follow_raw": "TEXT",
    }
    existing = {r[1] for r in conn.execute("PRAGMA table_info(listings)").fetchall()}
    for col, coltype in required.items():
        if col not in existing:
            conn.execute(f"ALTER TABLE listings ADD COLUMN {col} {coltype}")
    conn.commit()


def insert_items(conn, items):
    cur = conn.cursor()
    for it in items:
        hid = it.get("hid")
        if not hid:
            continue
        # upsert including detail fields
        cur.execute(
            "REPLACE INTO listings (hid, title, link, total_price, unit_price, layout, area_sqm, community, house_info_raw, follow_raw) VALUES (?,?,?,?,?,?,?,?,?,?)",
            (hid, it.get("title"), it.get("link"), it.get("total_price"), it.get("unit_price"), it.get("layout"), it.get("area_sqm"), it.get("community"), it.get("house_info_raw"), it.get("follow_raw")),
        )
    conn.commit()


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--start", type=int, default=1)
    p.add_argument("--end", type=int, default=10)
    p.add_argument("--db", default="fz_listings.db")
    p.add_argument("--delay", type=float, default=1.0)
    p.add_argument("--use-cloak", action="store_true", dest="use_cloak")
    p.add_argument("--use-selenium", action="store_true", dest="use_selenium")
    p.add_argument("--resume", action="store_true", dest="resume")
    p.add_argument("--cookies", default="cookies.json", help="Path to cookies JSON file")
    args = p.parse_args()

    # default to requests for reliability; set --use-cloak to enable cloakbrowser
    # default to requests for reliability; use --use-selenium to enable selenium
    use_selenium = args.use_selenium if args.use_selenium is not None else False
    scraper = BeikeScraper(use_cloak=args.use_cloak, use_selenium=use_selenium, cloak_path=r"C:\Users\10341\workspace\cloakbrowser-binary", delay=args.delay, cookies_path=args.cookies)

    # progress checkpoint file
    import json
    import os
    progress_file = args.db + ".progress.json"
    start_page = args.start
    if args.resume and os.path.exists(progress_file):
        try:
            with open(progress_file, 'r', encoding='utf-8') as pf:
                data = json.load(pf)
                start_page = data.get('last_completed', start_page) + 1
                print(f"Resuming from page {start_page}")
        except Exception:
            pass
    conn = sqlite3.connect(args.db)
    ensure_table(conn)

    start_url_template = "https://fz.ke.com/ershoufang/pg{p}/"

    for page in range(args.start, args.end + 1):
        url = start_url_template.format(p=page)
        try:
            html = scraper.get_html(url)
            items = scraper.parse_list_page(html)

            # fetch details for each item (synchronous, slower)
            detailed = []
            for it in items:
                link = it.get("link")
                if link:
                    try:
                        d = scraper.fetch_detail(link)
                        # merge fields
                        merged = {**it, **d}
                        detailed.append(merged)
                    except Exception as e:
                        print(f"Warning: detail fetch failed for {link}: {e}")
                        detailed.append(it)
                else:
                    detailed.append(it)
                time.sleep(args.delay)

            insert_items(conn, detailed)
            print(f"Page {page}: inserted {len(detailed)} items (with details)")
            # write progress
            try:
                with open(progress_file, 'w', encoding='utf-8') as pf:
                    json.dump({'last_completed': page}, pf)
            except Exception:
                pass
        except Exception as e:
            print(f"Page {page}: error: {e}")
            # wait and continue
            time.sleep(max(5, args.delay))

    conn.close()


if __name__ == "__main__":
    main()