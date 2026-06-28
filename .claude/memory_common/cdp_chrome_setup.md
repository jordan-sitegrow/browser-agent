---
name: Piloter Chrome via CDP (port 9222)
description: Comment se connecter au Chrome debug (lancé par setup/bootstrap.py) et les pièges de base : --remote-allow-origins obligatoire, profil dédié, native setter pour les inputs React, encodage console.
metadata:
  type: technique
---

L'agent pilote un **vrai Chrome** lancé en mode debug (par `setup/bootstrap.py`) sur le **port 9222**, avec un **profil dédié** (jamais le Chrome personnel de l'utilisateur).

## Connexion

```python
from cdp_lib import Tab          # ou: from cdp import Tab (shim scripts/cdp.py)
with Tab.for_url("example.com") as tab:
    tab.eval("document.title")
    tab.call("Page.navigate", {"url": "https://example.com"})
    tab.call("Page.captureScreenshot", {"format": "png"})
    tab.set_file("input[type=file]", path)   # DOM.setFileInputFiles
```

## Pièges de base

1. **`--remote-allow-origins=*` est OBLIGATOIRE** au lancement de Chrome, sinon les WebSocket CDP renvoient 403. (Déjà géré par `bootstrap.py`.)
2. **Vérifier que CDP répond** : `http://localhost:9222/json` doit retourner la liste des onglets.
3. **Inputs React** : `el.value = x` ne déclenche pas les listeners. Utiliser le native setter :
   ```js
   const set = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set;
   set.call(el, value);
   el.dispatchEvent(new Event('input', {bubbles:true}));
   ```
4. **Encodage console (Windows)** : préfixer `PYTHONIOENCODING=utf-8` ou `sys.stdout.reconfigure(encoding="utf-8")`, sinon accents/emojis plantent en cp1252.
5. **Première fois sur un site qui demande une connexion** : l'utilisateur se logue **manuellement** dans la fenêtre Chrome (visible). La session persiste ensuite dans le profil dédié.
6. **Pages lourdes** : augmenter le timeout du websocket (`tab.ws.settimeout(35)`) et préférer `Page.navigate` à `location.href` pour les navigations.

L'utilisateur peut interagir librement dans la fenêtre Chrome pendant que l'agent pilote en parallèle — pas de conflit, on peut alterner.
