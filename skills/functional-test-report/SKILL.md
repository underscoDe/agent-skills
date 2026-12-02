---
name: functional-test-report
description: Mène les tests fonctionnels de bout en bout d'un ticket sur une application web, dans le navigateur intégré de Claude Code, puis rédige un rapport de tests condensé en français, avec captures et vidéos, prêt à coller dans un ticket (GitLab, GitHub ou autre). À utiliser quand l'utilisateur demande un rapport de tests, un rapport de test fonctionnel, une recette ou les preuves de fin de ticket.
argument-hint: "[ticket collé ou numéro]"
---

# Rapport de tests fonctionnels

Ce skill teste lui-même un ticket dans le navigateur intégré, puis rédige le rapport. Il est générique : tout ce qui est propre à un projet (URL, API, comptes, statuts métier, recettes) vient d'un fichier de configuration du projet.

## Configuration du projet

Au démarrage, charger la configuration du projet testé, dans cet ordre :
1. `.claude/functional-test-report.md` à la racine du dépôt testé ;
2. `functional-test-report/<nom-du-depot>.md` dans le dossier de configuration de Claude Code de l'utilisateur (`$CLAUDE_CONFIG_DIR`, ou `~/.claude` s'il n'est pas défini).

Si aucune n'existe, proposer d'en créer une à partir de `reference/config-template.md`, de préférence à l'emplacement 2, et ne rien tester avant qu'elle soit remplie. Ne jamais deviner une URL, un endpoint, un compte ou une règle métier.

Dans la suite, « la config » désigne ce fichier. Ses consignes propres au projet (recettes, repères DOM, préférences de l'utilisateur) priment sur les valeurs par défaut de ce skill.

## Règles absolues

- Ne jamais saisir de mot de passe. Si l'écran de connexion apparaît, ou s'il faut changer de rôle, demander à l'utilisateur de se connecter dans le volet, puis attendre.
- Le jeton d'authentification lu dans la page sert uniquement aux `fetch` lancés depuis la page. Ne jamais le retourner, l'afficher, le copier ni l'écrire. Les snippets de `reference/snippets.md` ne renvoient que les champs utiles.
- Ne jamais lire, afficher ni copier le contenu d'un `.env` ou d'un secret.
- Les lectures (`GET`, schéma OpenAPI) se font sans demander. Toute action qui modifie des données exige un oui de l'utilisateur juste avant, en nommant l'action et son effet (« Soumettre `<dossier>` : il changera de statut et ne sera plus réutilisable pour ce test. »). Cela vaut pour une sauvegarde, une soumission, l'envoi d'un commentaire, la suppression ou le remplacement d'un fichier, et tout `POST`/`PATCH`/`PUT`/`DELETE` lancé à la main, même s'il doit échouer (par exemple un `409` attendu).
- Ne jamais remettre une donnée dans un état antérieur ni en créer une sans accord. Si aucune donnée de test n'est dans l'état voulu, s'arrêter et le dire.
- Une limite de l'outil n'est pas une anomalie du produit. Exemples : le sélecteur de fichier système, un onglet `blob:` non affiché, les requêtes vers une API sur un autre domaine invisibles dans l'onglet réseau, le curseur simulé dans les vidéos.
- Rapporter ce qui a été réellement observé. Un scénario non mené est « non testé », jamais « conforme ».
- Utiliser des données de test réalistes, conformes aux préférences indiquées dans la config.

## Déroulé

### 1. Préalables
- Ticket : il doit être collé dans la conversation. Sinon, le demander. Ne jamais deviner son numéro.
- Contexte git : branche (`git branch --show-current`), commit (`git rev-parse --short HEAD`), modifications locales non commitées (`git status --short`). Ce contexte reste à usage interne (résumé final) : il ne figure pas dans le rapport.
- Diff du ticket : `git diff <branche d'intégration de la config>...HEAD --stat`, plus le diff du worktree. Si `git fetch` échoue en silence (par exemple SSH bloqué dans le bac à sable), le dire à l'utilisateur au lieu de comparer à une base périmée.
- Démarrer le front indiqué dans la config (`preview_start` avec le nom de sa configuration de lancement ; ce n'est pas un build). Vérifier qu'aucune page de connexion n'est affichée et noter le rôle connecté.
- Taille du volet : garder celle du volet et ne pas utiliser `resize_window`. Une taille forcée donne quand même des captures de la largeur du volet, avec un texte plus petit.

### 2. Proposer les scénarios, puis attendre la validation
À partir du ticket et du diff, proposer une liste courte. Pour chaque scénario, indiquer :
- le but et le rôle ;
- l'état de donnée requis ;
- les étapes et le résultat attendu ;
- les actions qui modifient des données ;
- s'il mérite une vidéo (parcours en plusieurs étapes).

Ne rien exécuter avant la réponse de l'utilisateur.

### 3. Vérifier le contrat
Si la config indique un schéma OpenAPI, le lire (snippet `schema`) et confirmer que ce dont le ticket dépend est déployé : champs, endpoints, codes de réponse. Le rapport n'a pas de section dédiée. Un écart, y compris une description périmée, devient une ligne d'« Anomalies » côté backend. Une confirmation utile passe dans le scénario concerné.

### 4. Choisir les données de test
Lister les données visibles par le compte connecté, avec leur état : recettes de la config, ou snippet `api` avec un endpoint trouvé dans le schéma. Proposer la donnée à utiliser pour chaque scénario. Si un scénario consomme une donnée (soumission, changement de statut), le signaler, car les scénarios suivants en demanderont une autre.

### 5. Exécuter
Pour chaque scénario :
- Attendre le chargement : après une navigation ou un rechargement, la page peut d'abord afficher des squelettes, et une inspection immédiate donne de faux négatifs. Avant toute vérification du DOM ou toute capture, attendre qu'un élément attendu soit présent (snippet `wait-dom`).
- Attente d'un traitement côté backend (analyse, file de tâches) : `javascript_tool` s'arrête à 45 s et le `sleep` en avant-plan est bloqué dans Bash. Utiliser le snippet `wait-status`, qui interroge par tranches de moins de 40 s, et le relancer jusqu'à l'état voulu.
- Captures aux moments clés (état initial, action, résultat), avec des modales et des messages d'erreur lisibles. Avant de retenir une capture, la regarder. Si elle montre un jeton ou un e-mail personnel, la masquer (`convert in.jpg -fill black -draw "rectangle x0,y0 x1,y1" out.jpg`) ou la refaire.
- Chaque capture renvoyée par l'outil est un fichier `.jpg` dont le chemin figure dans le résultat (`[Image: source: …]`). Le copier aussitôt sous `preuves/<ticket>-<scenario>-<NN>-<etape>.jpg`, par exemple `42-resoumission-03-modale-commentaire.jpg`. Slugs en kebab-case sans accents, `NN` sur deux chiffres.
- Dépôt de fichier : le navigateur intégré ne sait pas ouvrir le sélecteur système. Utiliser le snippet `upload`, qui crée un `File` et le place dans l'`input[type=file]` visé. Repérer l'input avec `read_page` ou `find`, ou grâce aux repères DOM de la config.
- Pilotage : viser les éléments par `ref` (`find`, `read_page`) plutôt que par coordonnées. Les coordonnées ne valent plus rien après un changement de page, et la taille du volet change d'elle-même. Dans un champ texte, cliquer par `ref`, saisir, puis vérifier la valeur ou le compteur affiché, car une saisie peut être doublée.
- Lien qui ouvre une URL `blob:` : ne pas cliquer tel quel, car le navigateur intégré déclenche une fenêtre d'enregistrement chez l'utilisateur. Lancer d'abord le snippet `blob-intercept`, cliquer, lire l'appel enregistré, puis recharger la page pour rétablir `window.open`.
- Vérification API après chaque action significative, avec le snippet `api`, en ne gardant que les champs utiles. `read_network_requests` ne voit pas les appels vers une API hébergée sur un autre domaine que le front : dans ce cas, ne pas s'en servir comme preuve.
- Vidéo, pour les scénarios marqués à la validation :
  - Avant le parcours, demander à l'utilisateur de lancer l'enregistreur d'écran de son système (sous GNOME : Ctrl+Maj+Alt+R, zone ou fenêtre Claude), puis de répondre « go ». Terminer le tour.
  - Avant le « go », injecter le snippet `cursor-overlay`. Le réinjecter après chaque navigation ou rechargement.
  - Au « go », mener le parcours sans pause inutile. Avant chaque étape, appeler `window.__caption('Étape N : …')`, et laisser environ une seconde entre deux actions. En fin de parcours, appeler `window.__caption('')`.
  - Pour une capture fixe prise pendant un parcours filmé, appeler d'abord `window.__overlay(false)`, puis `window.__overlay(true)`.
  - Ensuite, demander dans un même message d'arrêter l'enregistrement et, si l'étape suivante en demande un, l'accord pour la lancer.
  - Sous GNOME, la vidéo est rangée dans `~/Videos/Screencasts/` sous le nom `Screencast From <date> <heure>.mp4`. Copier le fichier le plus récent, après vérification de son horodatage, sous `preuves/<ticket>-<scenario>-video.mp4`.
- Contrôle facultatif d'une vidéo : extraire 2 ou 3 images (`ffmpeg -ss <secondes> -i video.mp4 -frames:v 1 -vf scale=960:-1 frame.jpg`, dans le bac à sable et non dans `preuves/`). Les regarder pour vérifier le curseur, les bandeaux et l'absence de données sensibles. La durée est donnée par `ffprobe`.
- Consigner au fil de l'eau toute donnée modifiée : changement de statut, fichier ajouté ou supprimé.

### 6. Rédiger
Écrire `rapport.md` dans le dossier de sortie de la config (`<dossier>/<ticket>/`, jamais dans le dépôt testé), au format condensé de `reference/report-template.md`. Si la config cite un rapport de référence, le relire pour le ton et la longueur.

Règles de rédaction :
- Pas de bavardage : chaque phrase apporte un fait observé, un verdict ou une preuve.
- En-tête réduit au rôle, au compte de test et à la donnée de test avec son identifiant et son statut de départ. Pas de date, d'environnement, de branche, de commit ni de mention des modifications locales.
- Scénarios en deux à quatre phrases, puis le verdict, puis « Preuves : `…` ».
- Une section vide est supprimée, sauf « Anomalies ».
- Pas de section « Limites de l'outil ». Une limite n'apparaît que si elle a empêché une vérification : le scénario est alors « Non testé », avec la raison en une phrase.

Résumer ensuite à l'utilisateur : verdicts par scénario, anomalies, données modifiées, contexte git, chemin du rapport et liste des preuves avec leur taille (`ls -la preuves/`).

### 7. Proposer la livraison (facultatif)
En fin de déroulé, proposer sans l'imposer :
- Compression, seulement si une vidéo est lourde. Réglage par défaut, en conservant l'original : `ffmpeg -i <video>.mp4 -vcodec libx264 -crf 30 -an -vf scale='min(1280,iw)':-2 -movflags +faststart <video>-compressee.mp4`. Il a donné moins de 0,5 Mo pour une vidéo d'interface d'environ 80 s.
- Version prête pour une forge (GitLab, GitHub ou autre) : l'utilisateur téléverse les preuves et colle ici les liens obtenus. Le skill produit alors une copie du rapport (`rapport-<forge>.md`, par exemple `rapport-gitlab.md`), sans en changer le texte, sauf pour les preuves :
  - dans chaque scénario, « Preuves : `…`. » devient « Preuves ci-dessous. », suivi d'un paragraphe par preuve, dans l'ordre où elles étaient citées ;
  - le Markdown est repris tel que la forge l'a fourni (par exemple avec les attributs `{width=… height=…}` de GitLab). Si seule une URL est fournie, écrire `![<nom du fichier>](<lien>)`, y compris pour une vidéo, que GitLab affiche comme un lecteur ;
  - une vidéo citée `<x>-video.mp4` correspond au lien de `<x>-video-compressee.mp4` quand c'est la version compressée qui a été téléversée ;
  - une preuve citée ailleurs que sous « Preuves » (par exemple dans « Anomalies ») garde son nom entre backticks.

  Vérifier ensuite que chaque lien fourni a été placé et qu'aucune preuve citée n'est restée sans lien. Annoncer le décompte (« 24 fournis, 24 placés, 0 manquant »), en nommant les écarts s'il y en a.
