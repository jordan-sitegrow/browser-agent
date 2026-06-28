---
name: Les overlays interceptent les clics CDP — les fermer avant d'agir
description: Fenêtres de chat, popups promo, calendriers, bandeaux cookies en overlay capturent les events au-dessus de la cible. Un « throttle » apparent est souvent juste un overlay. Fermer les overlays AVANT toute séquence de clics, et regarder un screenshot avant de conclure à un blocage.
metadata:
  type: technique
---

**Symptôme :** des clics CDP semblent ignorés (rien ne se passe, pas de dialog) — facile à diagnostiquer à tort comme un « throttle anti-bot ».

**Vraie cause fréquente :** un **overlay** au-dessus de la cible capte les events — fenêtre de chat (coin inférieur), popup promo, sélecteur de date, **bandeau de cookies**, modal d'onboarding.

## Comment appliquer

1. **Avant toute séquence de clics**, fermer les overlays connus (chats, popups, bandeaux cookies). Exemple générique pour des boutons de fermeture :
   ```js
   [...document.querySelectorAll('[aria-label]')]
     .filter(e => /fermer|close|dismiss/i.test(e.getAttribute('aria-label')||'') && e.getBoundingClientRect().height>0)
     .forEach(e => e.click());
   ```
2. **Si un clic « ne fait rien »** : prendre un **screenshot** et chercher un overlay AVANT de conclure à un blocage.
3. **Attendre le chargement réel** des pages lourdes : `document.body.innerText.length` stable = chargé (parfois 15-40 s sur une machine chargée).
4. **Clic fiable (dwell)** : déplacer la souris ailleurs → sur la cible → pause 0.8-1 s → press 0.4-0.5 s → release ; attendre le dialog jusqu'à ~30 s.

Lié : [[react_spa_click_sequence]], [[close_blocking_dialogs]].
