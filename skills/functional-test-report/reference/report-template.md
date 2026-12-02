# Modèle de rapport (format condensé)

Si la config du projet cite un rapport de référence, le relire avant de rédiger, pour le ton et la longueur.

Pas de bavardage : chaque phrase apporte un fait observé, un verdict ou une preuve. Pas de tableau, pas de case à cocher, pas de bloc de commandes. Identifiants, endpoints et noms de fichiers entre backticks, ce qui évite aussi les mentions involontaires sur la forge.

Une section vide est supprimée. Seule exception : « Anomalies » est toujours présente (« Front : rien à signaler. »).

---

## Rapport de tests : ticket #<numéro> – <titre court>

Rôle <rôle>, compte « <compte de test> ». <Type de donnée> « <nom> » (`<identifiant>`), en statut `<statut de départ>`, <état de départ en quelques mots>. <Données d'appoint : « <nom> », « <nom> ».>

<L'en-tête s'arrête là : ni date, ni environnement, ni branche, ni commit, ni modifications locales.>

### Scénarios

#### <N>. <Titre court>

<Deux à quatre phrases : ce qui a été fait et ce qui a été observé. Un code HTTP ou un message d'API seulement s'il prouve quelque chose, par exemple « refusée (`409`, message traduit) ».> Conforme. Preuves : `<fichier1.jpg>`, `<fichier2.jpg>`<, `<video.mp4>`>.

<Verdict : « Conforme. », « Non conforme. » ou « Non testé. ». Une limite de l'outil n'apparaît dans le rapport que si elle a empêché une vérification : le scénario est alors « Non testé », avec la raison en une phrase. Sans preuve, omettre « Preuves : ».>

### Anomalies

Front : <rien à signaler. | une ligne par anomalie>

Backend, <gravité> :
- <une ligne par anomalie ; étapes de reproduction seulement si elles ne sont pas évidentes ; preuve citée si elle existe>.

<Gravités : bloquante, majeure, mineure. Regrouper les anomalies par origine (front, backend), puis par gravité.>

### Données modifiées

<Une ou deux phrases : données dont l'état a changé, données revenues à leur état initial, données qui ne peuvent plus servir pour ce test.>

---

## Exemple fictif

## Rapport de tests : ticket #128 – Annulation d'une commande

Rôle client, compte « Client Test1 ». Commande « CMD-1042 » (`7f3c9a2e`), en statut `preparing`, avec trois articles.

### Scénarios

#### 1. Annulation avec motif

« Annuler la commande » ouvre une fenêtre dont le bouton « Confirmer » reste désactivé tant que le motif est vide. Après confirmation, la commande passe « Annulée » et le remboursement apparaît dans l'historique. Conforme. Preuves : `128-annulation-01-motif-vide.jpg`, `128-annulation-02-commande-annulee.jpg`, `128-annulation-video.mp4`.

#### 2. Annulation d'une commande expédiée

Une annulation forcée par l'API sur une commande expédiée est refusée (`409`, message traduit) et la commande reste « Expédiée ». Conforme.

### Anomalies

Front : rien à signaler.

Backend, mineure :
- la documentation OpenAPI de `POST /orders/{id}/cancel/` ne mentionne pas le `409`.

### Données modifiées

`CMD-1042` est désormais annulée et ne peut plus servir à ce test.
