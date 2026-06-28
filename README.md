# Browser Agent (Sitegrow)

Un assistant qui **pilote Chrome pour vous** via Claude Code Desktop : naviguer, lire, remplir des formulaires, uploader, lire des conversations — automatiquement, en restant « humain ».

Fonctionne sur **Windows** et **macOS**. **Votre mémoire reste 100 % locale** sur votre machine — rien n'est jamais poussé sur GitHub.

---

## ⚡ Réglage du modèle — IMPORTANT pour la vitesse

Dans Claude Code Desktop, utilisez **toujours le modèle le plus intelligent (Opus)**, **mais en mode rapide et avec un effort de raisonnement faible** :

1. **Sélectionnez Opus** (le modèle le plus capable) — c'est lui qui sait piloter le navigateur correctement.
2. **Activez le mode rapide** : tapez **`/fast`** (le mode rapide reste sur Opus, il accélère juste la sortie).
3. **Mettez l'effort de raisonnement au plus bas** (faible / low).

**Pourquoi :** piloter le navigateur enchaîne beaucoup de petites étapes. Avec un raisonnement élevé à chaque étape, l'exécution devient **trop lente**. Opus en mode rapide + effort faible garde l'intelligence tout en restant fluide.

---

## Installation (3 minutes)

### Pré-requis
- **Claude Code Desktop** installé et connecté.
- **Python 3** (`python3` sur Mac, `py` sur Windows).
- Idéalement un gestionnaire de paquets pour l'install auto de Chrome si absent : **Windows** = `winget` (inclus avec Windows 11), **macOS** = [Homebrew](https://brew.sh).

### Étapes
1. **Cloner la repo** quelque part sur votre machine :
   ```bash
   git clone https://github.com/<org-sitegrow>/browser-agent.git
   cd browser-agent
   ```
2. **Ouvrir le dossier dans Claude Code Desktop.**
3. Dire **« bonjour »**. L'agent lance tout seul `setup/bootstrap.py` qui :
   - installe `cdp_lib`,
   - installe Chrome s'il manque,
   - lance **Chrome en mode debug** (profil dédié, port 9222),
   - crée votre dossier `memory/` local.
   
   Quand il dit « Chrome prêt ✓ », c'est parti.

> **Première connexion à un site** (Gmail, etc.) : connectez-vous **vous-même** dans la fenêtre Chrome qui s'est ouverte. La session est mémorisée pour la suite.

---

## Utilisation

Demandez simplement, en langage naturel :
- « Ouvre Gmail et résume mes courriels non lus. »
- « Va sur ce site et remplis le formulaire avec… »
- « Lis cette conversation et propose une réponse. »

L'agent travaille dans **sa** fenêtre Chrome (profil dédié) — votre Chrome personnel n'est pas touché. Vous pouvez agir dans la fenêtre en même temps que lui.

---

## Confidentialité

- **Mémoire locale uniquement.** Tout ce que l'agent apprend sur vous va dans `memory/`, qui est **gitignoré** : aucune donnée personnelle ne quitte votre machine, vous n'avez **jamais** de `push` à faire.
- La repo ne contient que le **moteur** + l'**apprentissage technique générique** (`memory_common/`).

---

## Autonomie

Les permissions sont en **mode bypass** (`.claude/settings.json`) : l'agent exécute ses actions sans vous demander « oui ? » à chaque étape. Il confirme quand même avant les actions **sensibles** (publier, envoyer un 1er message, supprimer, payer).

Si vous préférez désactiver le bypass, retirez `"defaultMode": "bypassPermissions"` de `.claude/settings.json`.

---

## Dépannage

- **« Chrome introuvable »** : installez Chrome (ou `winget install Google.Chrome` / `brew install --cask google-chrome`) puis redites « bonjour ».
- **Le port 9222 ne répond pas** : fermez les fenêtres Chrome « debug » déjà ouvertes et redites « bonjour ».
- **Accents/emojis qui plantent (Windows)** : déjà géré par les scripts (`PYTHONIOENCODING=utf-8`).
