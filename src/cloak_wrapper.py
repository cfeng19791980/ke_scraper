from pathlib import Path
import subprocess


class CloakBrowser:
    """A minimal wrapper to call a local cloakbrowser binary.

    Notes:
    - The wrapper assumes the binary is an executable file at `binary_path`.
    - The binary is invoked as: `binary_path <url>` and stdout is returned.
    - If your cloakbrowser requires different CLI flags, adjust `fetch()` accordingly.
    """

    def __init__(self, binary_path=None):
        p = Path(binary_path) if binary_path else Path(r"C:\Users\10341\workspace\cloakbrowser-binary")
        if not p.exists():
            raise FileNotFoundError(f"CloakBrowser path not found at {p}")

        # If a directory is provided, try to locate a reasonable executable inside it
        if p.is_dir():
            preferred = ["chrome_proxy.exe", "chrome.exe", "notification_helper.exe", "elevation_service.exe"]
            exe = None
            for name in preferred:
                candidate = p / name
                if candidate.exists() and candidate.is_file():
                    exe = candidate
                    break

            if exe is None:
                # fallback: pick any .exe file
                exes = [c for c in p.iterdir() if c.is_file() and c.suffix.lower() == ".exe"]
                if exes:
                    exe = exes[0]

            if exe is None:
                raise FileNotFoundError(f"No executable (.exe) found inside {p}")
            self.binary_path = exe
        else:
            self.binary_path = p

    def fetch(self, url, timeout=30):
        # Try running the binary with headless dump flags (works for Chrome-compatible binaries)
        cmd_variants = [
            [str(self.binary_path), "--headless=new", "--disable-gpu", "--dump-dom", url],
            [str(self.binary_path), "--headless", "--disable-gpu", "--dump-dom", url],
            [str(self.binary_path), url],
        ]

        last_exc = None
        for cmd in cmd_variants:
            try:
                proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, check=True)
                out = proc.stdout or proc.stderr or ""
                if out:
                    return out
            except subprocess.CalledProcessError as e:
                last_exc = e
            except PermissionError as e:
                last_exc = e

        if last_exc:
            raise RuntimeError(f"CloakBrowser failed (tried variants). Last error: {last_exc}")

        # If no output produced by any variant, return empty string
        return ""
