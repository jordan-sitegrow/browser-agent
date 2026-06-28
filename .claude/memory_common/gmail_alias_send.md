---
name: Envoyer depuis un alias Gmail — vrai clic souris CDP requis
description: Le menu « De » (send-as) de Gmail n'ouvre PAS avec un .click() JS — il écoute mousedown. Utiliser un vrai clic souris CDP sur les coordonnées, et toujours relire l'expéditeur avant d'envoyer.
metadata:
  type: technique
---

Pour envoyer un courriel Gmail depuis un **alias « Expédier en tant que »** via CDP.

## Piège : le menu « De » n'ouvre PAS avec `.click()` JS

Gmail écoute des handlers `mousedown`, pas le `click()` synthétique. `element.click()` sur le déclencheur « De » ne fait rien → l'alias reste l'adresse par défaut → courriel parti du **mauvais expéditeur**.

## Méthode qui marche : clic souris CDP sur coordonnées

1. Ouvrir le compose.
2. Trouver le déclencheur « De » : `[aria-haspopup="true"]` dont le texte contient l'adresse courante, `offsetParent!==null`. Lire `getBoundingClientRect()`.
3. **Clic CDP** (`Input.dispatchMouseEvent` mousePressed puis mouseReleased) au centre du rect → le menu s'ouvre.
4. Trouver l'item alias **visible** (Gmail rend parfois 2 copies, une cachée — prendre `offsetParent!==null`). Lire son rect, **clic CDP** dessus.
5. **Garde-fou dur** : relire le texte du bouton « De ». Si ≠ alias voulu → **ne pas envoyer**, supprimer le brouillon, abandonner.

## Vérifier l'envoi

Le toast « Message envoyé » est fugace → poller 6× (toast OU compose disparu). Puis confirmer dans **Envoyés** : ouvrir le message, lire `span.gD`.getAttribute('email') = doit être l'alias voulu.

Voir [[react_spa_click_sequence]].
