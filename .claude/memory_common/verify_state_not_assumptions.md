---
name: Vérifier l'état réel via recherche/empreinte, pas via une supposition
description: Pour savoir si une action a réussi (post publié, message envoyé), vérifier via une recherche ciblée + empreinte du contenu, pas en se fiant au feed ou à un retour de code. Le feed n'affiche pas toujours tout ; un envoi peut « sembler » échoué tout en ayant réussi.
metadata:
  type: feedback
---

**Toujours savoir ce qui s'est réellement passé.** Pour confirmer qu'une action a réussi (publication, envoi, soumission), **vérifier la source de vérité**, pas un feed ni un simple retour de code.

## Pourquoi pas le feed / le code

- Un feed ne contient pas toujours **tous** les éléments (chargement partiel) → on peut marquer « manquant » un contenu pourtant bien en ligne.
- Un script peut retourner « échec » alors que l'action a réussi côté serveur (ou l'inverse — un « ok » alors qu'un contenu fantôme a été créé).

## Méthode fiable : recherche + empreinte du contenu

1. Utiliser une **recherche ciblée** (par auteur, par mot-clé du contenu) plutôt que de scroller un feed.
2. Matcher une **empreinte** : la première phrase du contenu (>30 caractères) présente dans la page = c'est bien cet élément.
3. Distinguer les cas : trouvé+empreinte = LIVE ; auteur trouvé mais pas l'empreinte = en attente/supprimé ; aucun résultat = absent.

## Règle permanente

Chaque fois qu'on **doute** du statut d'une action → vérifier via recherche + empreinte, jamais juste « ça avait l'air d'avoir marché ». Voir [[methode_travail]].
