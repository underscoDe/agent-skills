# Changelog

## 1.0.0 — 2026-12-02

### Ajouté

- Première version publique, issue de deux campagnes de tests réelles sur une application
  web React avec une API REST.
- `SKILL.md` : déroulé en sept étapes (préalables, scénarios validés avant exécution, contrat
  OpenAPI, choix des données, exécution, rédaction, livraison facultative) et garde-fous
  (pas de mot de passe, jeton jamais exposé, accord avant toute écriture).
- Configuration par projet, cherchée dans le dépôt testé puis dans le dossier de
  configuration de Claude Code, avec le modèle `reference/config-template.md`.
- `reference/report-template.md` : rapport condensé (en-tête réduit au rôle, au compte et à la
  donnée de test, scénarios en deux à quatre phrases, anomalies par origine et gravité,
  données modifiées).
- `reference/snippets.md` : `schema`, `api`, `wait-dom`, `wait-status`, `blob-intercept`,
  `cursor-overlay` (curseur, clics et légendes visibles dans les vidéos) et `upload` (PDF
  minimal valide ou texte).
- Livraison facultative : compression des vidéos avec `ffmpeg` et copie du rapport avec les
  liens fournis par la forge, avec contrôle du nombre de liens placés.
