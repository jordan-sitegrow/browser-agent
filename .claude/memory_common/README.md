# memory_common — mémoire d'APPRENTISSAGE (universelle)

Règles **génériques** accumulées en pilotant des sites via CDP : technique browser, anti-bot, méthode de travail. **Aucune donnée personnelle** ici — c'est embarqué dans la repo et lu par chaque agent au démarrage.

> Distinction importante :
> - **`memory_common/`** (ce dossier) = apprentissage universel → versionné dans la repo.
> - **`memory/`** (à la racine) = mémoire propre à chaque utilisateur → **locale, gitignorée, jamais poussée**.

## Index

### Méthode (prioritaire)
- [methode_travail.md](methode_travail.md) — REGARDER avant d'AGIR ; vérifier l'état réel avant chaque action.
- [verify_state_not_assumptions.md](verify_state_not_assumptions.md) — confirmer une action via recherche + empreinte, pas via le feed.

### Browser / CDP
- [cdp_chrome_setup.md](cdp_chrome_setup.md) — se connecter au Chrome debug, pièges de base.
- [react_spa_click_sequence.md](react_spa_click_sequence.md) — séquence pointer complète / clic CDP isTrusted.
- [composer_typing_bug.md](composer_typing_bug.md) — ne jamais dispatcher Enter dans un composer contenteditable.
- [overlays_intercept_clicks.md](overlays_intercept_clicks.md) — fermer chats/popups/cookies qui captent les clics.
- [close_blocking_dialogs.md](close_blocking_dialogs.md) — fermer les dialogs sans éditeur avant le composer.
- [gmail_alias_send.md](gmail_alias_send.md) — envoyer depuis un alias Gmail (vrai clic souris CDP).
- [background_tab_bringtofront.md](background_tab_bringtofront.md) — `bringToFront` avant d'évaluer un onglet en arrière-plan (sinon timeout WS).

### Anti-bot / comportement
- [human_pacing.md](human_pacing.md) — rester humain : délais variables, plafonds, une action à la fois.
- [no_contact_info_first_message.md](no_contact_info_first_message.md) — pas de tél/courriel dans un 1er message.

## Ajouter une règle

Quand l'utilisateur corrige un comportement :
1. Règle **universelle** (vaut pour tout site) → ici, dans `memory_common/`.
2. Règle **propre à l'utilisateur / un compte / un contexte** → dans `memory/` (local, non poussé).
