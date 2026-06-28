#!/usr/bin/env python3
"""
First-run bootstrap for the Sitegrow Browser Agent — cross-platform (Windows + macOS).

The agent runs this automatically on the first message of a session (see CLAUDE.md).
It is idempotent and non-destructive: re-running it just re-checks everything.

What it does, adapted to the OS:
  1. Confirms a usable Python.
  2. Installs the local `cdp_lib` package (editable) if not importable.
  3. Finds Google Chrome; installs it via the OS package manager if missing.
  4. Ensures Chrome is running in debug mode on port 9222 with a DEDICATED profile
     (never touches the user's normal Chrome profile).
  5. Creates the local `memory/` folder from the template if needed.
  6. Prints a one-line status the agent can relay.
"""
import sys, os, subprocess, urllib.request, json, time, platform
from pathlib import Path

PORT = 9222
ROOT = Path(__file__).resolve().parent.parent          # repo root
PROFILE = ROOT / ".chrome-profile"                     # dedicated, gitignored
EXT_DIR = ROOT / "chrome_extensions" / "tile3"         # generic split-screen ext
IS_WIN = sys.platform.startswith("win")
IS_MAC = sys.platform == "darwin"


def log(msg): print(msg, flush=True)


def debug_up():
    try:
        urllib.request.urlopen(f"http://localhost:{PORT}/json", timeout=2)
        return True
    except Exception:
        return False


def ensure_cdp_lib():
    try:
        from cdp_lib import Tab  # noqa: F401
        return True, "déjà disponible"
    except Exception:
        r = subprocess.run(
            [sys.executable, "-m", "pip", "install", "-e", str(ROOT)],
            capture_output=True, text=True,
        )
        ok = r.returncode == 0
        return ok, ("installé" if ok else "ÉCHEC pip:\n" + r.stderr[-400:])


def find_chrome():
    cands = []
    if IS_WIN:
        cands = [
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
            os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"),
        ]
    elif IS_MAC:
        cands = ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"]
    else:
        from shutil import which
        cands = [which("google-chrome"), which("chromium"), which("chromium-browser")]
    for c in cands:
        if c and os.path.exists(c):
            return c
    return None


def install_chrome():
    if IS_WIN:
        from shutil import which
        if not which("winget"):
            return False, "winget introuvable — installe Chrome manuellement puis relance."
        r = subprocess.run(
            ["winget", "install", "-e", "--id", "Google.Chrome",
             "--accept-package-agreements", "--accept-source-agreements"],
            capture_output=True, text=True,
        )
        return r.returncode == 0, r.stdout[-300:] + r.stderr[-300:]
    if IS_MAC:
        from shutil import which
        if not which("brew"):
            return False, "Homebrew introuvable — installe Chrome manuellement puis relance."
        r = subprocess.run(["brew", "install", "--cask", "google-chrome"],
                           capture_output=True, text=True)
        return r.returncode == 0, r.stdout[-300:] + r.stderr[-300:]
    return False, "OS non géré pour l'install auto."


def launch_chrome(chrome_path):
    args = [
        chrome_path,
        f"--remote-debugging-port={PORT}",
        "--remote-allow-origins=*",
        f"--user-data-dir={PROFILE}",
        "--no-first-run",
        "--no-default-browser-check",
        "--disable-features=Translate,InterestFeed",
    ]
    if EXT_DIR.exists():
        args.append(f"--load-extension={EXT_DIR}")
    if IS_WIN:
        DETACHED = 0x00000008
        subprocess.Popen(args, creationflags=DETACHED, close_fds=True)
    else:
        subprocess.Popen(args, start_new_session=True,
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def ensure_memory():
    mem = ROOT / "memory"
    idx = mem / "MEMORY.md"
    mem.mkdir(exist_ok=True)
    if not idx.exists():
        idx.write_text(
            "# MEMORY — mémoire LOCALE de cet agent (jamais poussée sur GitHub)\n\n"
            "Index des mémoires. Une ligne par fichier : `- [Titre](fichier.md) — accroche`.\n",
            encoding="utf-8",
        )
        return "créée"
    return "déjà présente"


def main():
    log(f"• OS détecté : {platform.system()} ({sys.platform})")
    log(f"• Python : {sys.version.split()[0]} — {sys.executable}")

    ok, msg = ensure_cdp_lib()
    log(f"• cdp_lib : {msg}")
    if not ok:
        log("✗ Arrêt : cdp_lib n'a pas pu s'installer.")
        return 1

    mem = ensure_memory()
    log(f"• mémoire locale : {mem}")

    if debug_up():
        log(f"✓ Chrome debug déjà actif sur le port {PORT}.")
        log("SETUP_OK")
        return 0

    chrome = find_chrome()
    if not chrome:
        log("• Chrome introuvable → tentative d'installation…")
        done, info = install_chrome()
        log(f"  {info.strip()[:200]}")
        if not done:
            log("✗ Installe Chrome puis redis « bonjour ».")
            return 1
        chrome = find_chrome()
        if not chrome:
            log("✗ Chrome installé mais introuvable — relance la session.")
            return 1

    log(f"• Lancement de Chrome debug ({chrome}) …")
    launch_chrome(chrome)
    for _ in range(15):
        time.sleep(1)
        if debug_up():
            log(f"✓ Chrome debug actif sur le port {PORT} (profil dédié).")
            log("SETUP_OK")
            return 0
    log("✗ Chrome lancé mais le port 9222 ne répond pas encore. Réessaie « bonjour ».")
    return 1


if __name__ == "__main__":
    sys.exit(main())
