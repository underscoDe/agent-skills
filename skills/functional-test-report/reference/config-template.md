# Config du projet <nom> pour functional-test-report

À copier soit dans `.claude/functional-test-report.md` à la racine du dépôt testé (partagée avec l'équipe), soit dans `functional-test-report/<nom-du-depot>.md` du dossier de configuration de Claude Code (`$CLAUDE_CONFIG_DIR` ou `~/.claude`, config privée). Ne jamais y mettre de mot de passe, de jeton ni de secret.

## Projet
- Nom : <nom>
- Branche d'intégration pour le diff : <origin/develop | origin/main>

## Front
- Configuration de lancement (`.claude/launch.json`) : `<nom>`
- URL locale : `<http://localhost:3000>`

## API
- `API_BASE` : `<https://…/api>`
- `SCHEMA_URL` : `<https://…/api/schema/?format=json>` (ou « aucun schéma »)
- `TOKEN_KEY` : `<clé du jeton dans le localStorage>` (ou « authentification par cookie »)
- `AUTH_SCHEME` : `<Bearer>`
- Particularités : <pagination, rafraîchissement du jeton, codes d'erreur métier…>

## Rôles et comptes de test
- <Rôle> : compte « <nom affiché> ». L'utilisateur se connecte lui-même ; le skill ne saisit jamais de mot de passe.

## Règles métier utiles aux tests
- <Cycle de vie des données testées, états où elles sont modifiables, actions qui consomment une donnée de test.>

## Sortie
- Dossier des rapports : `<chemin hors du dépôt>/<ticket>/`
- Rapport de référence pour le ton et la longueur (facultatif) : `<chemin>`

## Repères DOM (facultatif)
- <Élément à entourer lors d'un dépôt pendant une vidéo (`rowSelector` du snippet `upload`), libellés à attendre après chargement…>

## Préférences de l'utilisateur (facultatif)
- <Contraintes sur les données de test, règles personnelles sur l'usage du navigateur…>

## Recettes propres au projet (facultatif)
<Snippets métier : lister les données de test par état, appels qui demandent des paramètres particuliers… Même règle que les snippets génériques : ne jamais renvoyer le jeton.>
