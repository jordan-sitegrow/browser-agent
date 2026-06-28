---
name: Rythme humain — ne pas se faire flagguer comme robot
description: Règles de comportement pour rester sous le radar anti-bot des plateformes : délais variables, une action à la fois, plafonds quotidiens, pas de rafales, vérifier entre les actions. La régularité mécanique est le signal #1 d'un bot.
metadata:
  type: technique
---

**Le signal #1 d'un bot, c'est la régularité mécanique** : actions identiques, espacées du même délai exact, en rafale, sans pause. Imiter un humain = varier et ralentir.

## Règles de comportement

1. **Une action à la fois, vérifiée** — pas de gros lot « fire-and-forget ». Agir, vérifier le résultat, puis continuer. (Voir [[methode_travail]].)
2. **Délais variables** entre actions — jamais un intervalle fixe. Varier de quelques secondes à plusieurs dizaines selon le contexte (chargement réel de la page, pas un sleep arbitraire).
3. **Plafonds quotidiens** — limiter le volume par jour/plateforme (publications, messages, connexions). Au-delà d'un certain rythme, les plateformes throttlent ou flaggent. Quand un composer/bouton « ne charge plus », c'est souvent un throttle → s'arrêter.
4. **Pas de coordonnées en rafale** dans les premiers messages (voir [[no_contact_info_first_message]]).
5. **Clics réalistes** — séquence pointer complète ou clic CDP `isTrusted`, avec un léger dwell, pas un `.click()` instantané (voir [[react_spa_click_sequence]]).
6. **Onglets** — sur les sites qui posent un dialog « quitter » (beforeunload) après une action, ne pas réutiliser/re-naviguer le même onglet : ouvrir un onglet neuf par tâche, le fermer après. Sinon le popup natif gèle le pilotage.
7. **Première connexion = manuelle** — laisser l'utilisateur se loguer lui-même (2FA, nouvel appareil), puis réutiliser la session du profil dédié.
8. **Respecter les CGU et les consentements** — n'automatiser que ce que l'utilisateur a le droit de faire à la main, et confirmer avant toute action sensible (publier, envoyer un 1er message, supprimer, payer).

Le but : que le comportement soit indistinguable d'un humain attentif, pas d'un script.
