"""Debug import chain - simulate batch_run.py startup"""
import sys
import os

# Same as batch_run.py
_proj_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _proj_root not in sys.path:
    sys.path.insert(0, _proj_root)

print(f"cwd: {os.getcwd()}")
print(f"sys.path[0]: {sys.path[0]}")

try:
    from src.scraper import BeikeScraper
    print("src.scraper import OK")
except Exception as e:
    print(f"src.scraper import FAILED: {e}")

try:
    from src.cloak_wrapper import CloakBrowser
    print("src.cloak_wrapper import OK")
except Exception as e:
    print(f"src.cloak_wrapper import FAILED: {e}")

try:
    from src.selenium_wrapper import SeleniumBrowser
    print("src.selenium_wrapper import OK")
except Exception as e:
    print(f"src.selenium_wrapper import FAILED: {e}")