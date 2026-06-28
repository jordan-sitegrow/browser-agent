# cdp_lib

Petit client CDP pour piloter Chrome via `--remote-debugging-port=9222`, partagé par les scripts de l'agent.

## Installation

Installé automatiquement par `setup/bootstrap.py` (au premier « bonjour »). Manuellement :

```bash
pip install -e cdp_lib
```

## Usage

```python
from cdp_lib import Tab, browser_utils

with Tab.for_url("example.com") as tab:
    tab.eval("document.title")
    tab.call("Page.navigate", {"url": "https://example.com"})
    tab.call("Page.captureScreenshot", {"format": "png"})
```

Le shim `scripts/cdp.py` permet aussi `from cdp import Tab`.

## Pré-requis

Chrome doit tourner en mode debug sur le port 9222 (lancé par `setup/bootstrap.py`, avec un profil dédié `.chrome-profile/`). Le flag `--remote-allow-origins=*` est obligatoire, sinon les WebSocket CDP renvoient 403.

## CLI

```bash
py -m cdp_lib.cdp status
py -m cdp_lib.cdp eval "document.title"
py -m cdp_lib.cdp nav "https://example.com"
```

Voir `.claude/memory_common/` pour les règles browser universelles (anti-bot, séquences de clic, etc.).
