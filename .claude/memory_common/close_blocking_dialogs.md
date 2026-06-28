---
name: Fermer les dialogs sans éditeur avant d'ouvrir un composer
description: Un popup d'accueil/info (dialog sans contenteditable) peut chevaucher le composer modal et bloquer ou détourner les clics. Le fermer AVANT d'interagir — mais ne jamais fermer le dialog qui CONTIENT l'éditeur.
metadata:
  type: technique
---

**Symptôme :** sur certaines pages, un `[role=dialog]` d'accueil ou d'information apparaît et **chevauche** le composer/modal voulu → le clic atterrit au mauvais endroit, ou l'ouverture du composer échoue.

## Fix générique

Avant d'interagir avec le composer, fermer les dialogs visibles **qui ne contiennent pas** d'éditeur (ce sont des welcome/info/suggestion modals) — sans toucher celui qui contient l'éditeur :

```js
const dialogs = [...document.querySelectorAll('[role=dialog]')].filter(d => d.offsetParent);
for (const d of dialogs) {
  if (!d.querySelector('div[contenteditable=true], textarea, input')) {  // pas un éditeur
    const close = d.querySelector('[aria-label="Fermer"], [aria-label="Close"], [aria-label="Dismiss"]');
    if (close) close.click();
  }
}
```

**Pourquoi le filtre :** on ne veut pas fermer le composer lui-même (qui contient un champ de saisie). On ne ferme que les dialogs **sans** champ = popups d'accueil / info / suggestions.

Lié : [[overlays_intercept_clicks]], [[composer_typing_bug]].
