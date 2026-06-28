---
name: Méthode de travail — REGARDER avant d'AGIR
description: Règle absolue — toujours vérifier l'état réel (screenshot/DOM/search) AVANT chaque action. Ne jamais faire confiance à un cache local aveuglément. C'est la clé pour ne pas répéter les mêmes erreurs.
metadata:
  type: feedback
---

**TOUJOURS regarder le terrain avant d'agir.** Vérifier l'état réel d'une page (capture d'écran, lecture du DOM, recherche) **avant** chaque action — ne jamais agir sur la seule foi d'un cache ou d'une supposition.

## Le piège récurrent

Faire confiance à un cache/état local et agir sans vérifier la page → on répète les mêmes erreurs : doublons, clics dans le vide, action sur le mauvais élément.

## Comment appliquer

1. **Avant chaque action** : capture (`Page.captureScreenshot`) ou lecture DOM pour confirmer où on est et l'état réel.
2. **Après chaque action** : re-vérifier (URL changée ? modal fermé ? élément apparu/disparu ?). Si l'état attendu n'est pas là après 1-3 s, l'action n'a probablement pas pris.
3. **Logger** ce qu'on fait et le résultat, pour pouvoir diagnostiquer.
4. **Un cache n'est pas la vérité** — c'est un indice. La page est la source de vérité.
5. **Travailler en live, une étape à la fois**, plutôt qu'en gros lot non vérifié : on attrape les erreurs tôt.

Voir [[verify_state_not_assumptions]].
