---
name: React SPA — séquence pointer complète pour un clic qui survit aux filtres
description: Sur les SPA React/modernes, un simple .click() ou dispatchEvent est filtré. Il faut la séquence pointer complète, ou un vrai clic CDP Input.dispatchMouseEvent (events isTrusted au niveau OS).
metadata:
  type: technique
---

**Problème :** beaucoup de SPA modernes (React et autres) écoutent une séquence précise d'events pointer + souris et vérifient `event.isTrusted`. Un `el.click()` ou `el.dispatchEvent(new MouseEvent('click'))` ne déclenche **pas** le handler.

## Solution 1 — Séquence pointer complète en JS

```js
const r = el.getBoundingClientRect();
const opts = {
  bubbles:true, cancelable:true, view:window,
  clientX: r.left + r.width/2, clientY: r.top + r.height/2,
  screenX: r.left + r.width/2, screenY: r.top + r.height/2,
  button:0, buttons:1, pointerType:'mouse',
  isPrimary:true, pointerId:1, pressure:0.5
};
el.dispatchEvent(new PointerEvent('pointerover', opts));
el.dispatchEvent(new PointerEvent('pointerenter', opts));
el.dispatchEvent(new MouseEvent('mouseover', opts));
el.dispatchEvent(new MouseEvent('mouseenter', opts));
el.dispatchEvent(new PointerEvent('pointerdown', opts));
el.dispatchEvent(new MouseEvent('mousedown', opts));
el.dispatchEvent(new PointerEvent('pointerup', opts));
el.dispatchEvent(new MouseEvent('mouseup', opts));
el.dispatchEvent(new MouseEvent('click', opts));
```

Disponible dans `cdp_lib.browser_utils.react_safe_click(tab, selector_js)`.

## Solution 2 — Clic CDP réel (events isTrusted)

```python
tab.call("Input.dispatchMouseEvent", {"type":"mouseMoved",    "x":x, "y":y})
tab.call("Input.dispatchMouseEvent", {"type":"mousePressed",  "x":x, "y":y, "button":"left", "clickCount":1})
tab.call("Input.dispatchMouseEvent", {"type":"mouseReleased", "x":x, "y":y, "button":"left", "clickCount":1})
```

Génère des events `isTrusted=true` — plus fiable, mais nécessite les coordonnées absolues du viewport. Disponible dans `cdp_lib.browser_utils.cdp_real_click(tab, x, y)`.

## Quel choix

1. Clic sur une ligne de liste (boîte de réception, fil de discussion) : **séquence pointer JS**.
2. Clic sur un bouton dans un modal avec anti-bot agressif : **clic CDP `Input.dispatchMouseEvent`** (ou les deux à la suite).
3. Formulaire HTML simple (non-React) : un `tab.click(selector)` simple suffit.

## Vérifier qu'un clic a pris

Toujours attendre 1-3 s après le clic puis vérifier le DOM (URL changée ? modal fermé ? élément apparu/disparu ?). Si l'état n'est pas conforme après 3 s, le clic n'a probablement pas pris — réessayer (parfois avec un délai plus long, ou la séquence dwell : déplacer ailleurs → sur la cible → pause → press → release).
