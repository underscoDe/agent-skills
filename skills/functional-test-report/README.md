# functional-test-report

Skill Claude Code qui mène les tests fonctionnels de bout en bout d'un ticket sur une
application web, puis rédige un rapport de tests condensé en français, prêt à coller dans un
ticket GitLab, GitHub ou autre. Claude propose les scénarios à partir du ticket et du diff,
pilote l'application dans le navigateur intégré, vérifie les résultats côté API, range les
captures et les vidéos sous des noms stables, puis écrit le rapport.

## Installation

**Claude Code (marketplace)** — le skill s'invoque alors `/functional-test-report:functional-test-report` :

```text
/plugin marketplace add underscoDe/agent-skills
/plugin install functional-test-report@agent-skills
```

**À la main** : copier ce dossier dans `.claude/skills/functional-test-report/` d'un projet, ou
dans `~/.claude/skills/` pour tous ses projets.

## Prérequis

- L'application de bureau Claude, onglet Code : le skill pilote son **navigateur intégré**.
  Il ne fonctionne pas dans un terminal seul.
- Une application web lancée par une configuration de `.claude/launch.json`.
- Un compte de test déjà connecté dans le navigateur intégré : le skill ne saisit jamais de
  mot de passe.
- Facultatif : ImageMagick (`convert`) pour masquer une zone d'une capture, `ffmpeg` et
  `ffprobe` pour contrôler et compresser les vidéos, un enregistreur d'écran du système pour
  les vidéos (testé avec celui de GNOME).

## Configuration d'un projet

Tout ce qui est propre à un projet (URL de l'API, clé du jeton, comptes de test, statuts
métier, recettes) vit dans un fichier de configuration, jamais dans le skill. Il est cherché :

1. dans `.claude/functional-test-report.md` à la racine du dépôt testé (config partagée avec
   l'équipe) ;
2. sinon dans `functional-test-report/<nom-du-depot>.md` du dossier de configuration de Claude
   Code (`$CLAUDE_CONFIG_DIR` ou `~/.claude`, config privée).

Le modèle est dans `reference/config-template.md`. Sans configuration, le skill propose d'en
créer une et ne teste rien. N'y mettez ni mot de passe, ni jeton, ni secret.

## Utilisation

```text
/functional-test-report <ticket collé>
```

Le skill se déclenche aussi quand on demande un rapport de tests ou les preuves de fin de
ticket. Le déroulé :

1. préalables : ticket, contexte git, diff, front démarré ;
2. scénarios proposés, puis validés par l'utilisateur avant toute exécution ;
3. vérification du contrat dans le schéma OpenAPI, s'il y en a un ;
4. choix des données de test dans le bon état ;
5. exécution : captures, vérifications API, vidéos avec un curseur simulé ;
6. rédaction du rapport et résumé ;
7. en option, compression des vidéos et version du rapport avec les liens de la forge.

## Garde-fous

- Toute action qui modifie des données (sauvegarde, soumission, suppression, requête
  d'écriture lancée à la main) attend un oui explicite de l'utilisateur.
- Le jeton d'authentification ne sert qu'aux requêtes lancées depuis la page : il n'est
  jamais affiché, copié ni écrit.
- Le rapport et les preuves sont écrits hors du dépôt testé.
- Une limite de l'outil n'est pas présentée comme une anomalie du produit.

## Fichiers

| Fichier | Rôle |
| --- | --- |
| `SKILL.md` | Règles et déroulé lus par l'agent |
| `reference/report-template.md` | Format condensé du rapport, avec un exemple fictif |
| `reference/snippets.md` | Snippets pour la page : schéma, API, attentes, dépôt de fichier, liens `blob:`, curseur pour les vidéos |
| `reference/config-template.md` | Modèle de configuration d'un projet |

## Limites connues

- Le navigateur intégré ne sait pas ouvrir le sélecteur de fichier du système : les dépôts
  passent par un script qui crée le fichier dans la page.
- Il ne capture pas les requêtes vers une API hébergée sur un autre domaine que le front : les
  vérifications passent par des `fetch` lancés depuis la page.
- `javascript_tool` s'arrête à 45 s : les attentes longues se font par tranches.
- Les vidéos dépendent d'un enregistreur d'écran lancé par l'utilisateur. Le curseur et les
  clics y sont simulés par un calque dans la page.
