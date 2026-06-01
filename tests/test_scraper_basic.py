import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from src.scraper import BeikeScraper


def test_fetch_listings_sample():
    scraper = BeikeScraper(use_cloak=False, delay=1)
    start_url = "https://fz.ke.com/ershoufang/pg1/"
    items = scraper.fetch_listings(start_url, max_pages=1)
    assert isinstance(items, list)
    assert len(items) > 0
    # save temp
    scraper.save_csv(items, "test_output.csv")
    assert os.path.exists("test_output.csv")
