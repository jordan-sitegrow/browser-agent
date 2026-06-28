---
name: Ne jamais dispatcher un Enter clavier dans un composer contenteditable
description: Dispatcher Input.dispatchKeyEvent type=Enter entre les lignes d'un composer (Lexical/contenteditable) peut faire perdre le focus et envoyer chaque ligne comme un commentaire séparé / une soumission fantôme — pattern bot ultra-flagrant. Utiliser insertText avec \n ou un collage presse-papiers.
metadata:
  type: feedback
---

**🚨 Ne jamais dispatcher un événement clavier `Enter` dans un composer `contenteditable` pour faire un saut de ligne.**

## Pourquoi

Entre deux lignes, le composer peut perdre le focus de l'éditeur (re-render, scroll, modal qui s'ouvre). Le `Enter` est alors capté par une **autre** zone — souvent une zone de commentaire ou un autre champ. Conséquence vécue : chaque ligne du corps devient un **commentaire/message séparé**, ou une **soumission fantôme** non enregistrée. C'est un pattern de bot extrêmement visible → risque de blocage du compte.

## Comment appliquer

### A. Saut de ligne natif via insertText (à tester en premier)
Beaucoup d'éditeurs (Lexical, etc.) acceptent `\n` directement :
```python
tab.call("Input.insertText", {"text": "Ligne 1\nLigne 2"})
```
Tester avec un corps simple `"L1\nL2"` : donne-t-il 2 lignes ou 1 ?

### B. Collage presse-papiers (le plus fiable pour du texte riche)
```python
tab.eval(f"navigator.clipboard.writeText({json.dumps(body)})", await_promise=True)
tab.eval("document.querySelector('div[contenteditable=true]').focus()")
# Ctrl/Cmd+V via Input.dispatchKeyEvent (modifiers=2 = Ctrl)
```

### C. Toujours viser le BON contenteditable
Exiger que l'éditeur soit **dans un modal/dialog ouvert**, jamais le premier `contenteditable` visible (risque de taper dans une zone de commentaire du feed) :
```js
const dialogs = [...document.querySelectorAll('[role=dialog]')].filter(d => d.offsetParent !== null);
for (const d of dialogs) {
  const ed = d.querySelector('div[contenteditable=true]');
  if (ed) { ed.focus(); return true; }
}
return false; // pas de modal -> skip, ne pas taper à l'aveugle
```

## Avant tout déploiement
Tester sur **une cible bac-à-sable** : vérifier que le corps multi-lignes part en **une seule** publication, sauts de ligne préservés, **zéro** commentaire/soumission parasite. Voir [[react_spa_click_sequence]] et [[human_pacing]].
