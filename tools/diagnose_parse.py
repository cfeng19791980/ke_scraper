import sys
from pathlib import Path
# ensure project root is on sys.path so `src` package can be imported
proj_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(proj_root))

from src.scraper import BeikeScraper

s = BeikeScraper(use_selenium=True, delay=1)
pages=[11,20,34]
for p in pages:
    url=f"https://fz.ke.com/ershoufang/pg{p}/"
    print('FETCH', url)
    try:
        html=s.get_html(url, timeout=30)
    except Exception as e:
        print('ERROR fetching', p, e)
        continue
    print(p, 'len', len(html))
    open(f"debug_pg{p}.html","w",encoding="utf-8").write(html)
    items = s.parse_list_page(html)
    print(p, 'parsed_items', len(items))
    if items:
        print('sample', items[0])
