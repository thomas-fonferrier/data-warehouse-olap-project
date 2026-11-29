# Entrepôt Caramba : implémentation relationnelle sous Oracle

*Rôle 1 : architecture et chargement. Documentation technique du socle ROLAP de l'approche HOLAP.*

---

## 1. Objet et périmètre

Ce document décrit le passage des neuf fichiers sources de l'entrepôt Caramba à une base relationnelle Oracle. Il couvre :

- le modèle logique retenu ;
- les choix d'implémentation physique ;
- la procédure de chargement ;
- les anomalies de qualité relevées et la façon de les traiter ;
- les contrôles qui valident le résultat.

Il ne traite ni de l'enrichissement des données (Rôle 2) ni de la couche d'analyse sous Tableau (Rôle 3). Il fixe en revanche le contrat technique dont ces deux étapes dépendent.

L'approche HOLAP demandée par le sujet repose ici sur une séparation claire des niveaux :

- **le niveau détaillé** (une ligne par vente) est stocké en relationnel dans Oracle. C'est la composante ROLAP ;
- **les agrégats** les plus utilisés ont vocation à être précalculés, soit sous forme de vues matérialisées Oracle, soit sous forme d'extraits Tableau. C'est la composante MOLAP.

Le présent document traite du premier niveau.

## 2. Environnement

La base est hébergée sur le serveur Oracle de l'université (`db-etu.univ-lyon2.fr:1521`, SID `DBETU`). On y accède depuis le réseau de l'université ou par le VPN Lyon 2. Le client utilisé est Oracle SQL Developer 26.2.

Le compte dispose des privilèges `CREATE TABLE`, `CREATE VIEW`, `CREATE MATERIALIZED VIEW` et `GLOBAL QUERY REWRITE`. Ces privilèges suffisent pour le socle relationnel, et aussi pour une éventuelle couche d'agrégats précalculés exploitant la réécriture de requêtes.

## 3. Modèle logique

### 3.1 Grain de la table de faits

La table `f_vente_bonbon` est au grain de la **ligne de vente**. Chaque ligne est identifiée par `id_vente` et associe un type de bonbon, un mois et un site.

Le triplet (bonbon, mois, site) n'est pas une clé : 27 combinaisons apparaissent plusieurs fois, jusqu'à trois fois. Le fait est donc plus fin que le croisement des trois dimensions. Toute analyse doit donc **agréger** les ventes, et jamais sélectionner une ligne unique par croisement.

Les trois mesures (`nombre`, `poids`, `ca`) sont des quantités. Elles sont **additives** sur l'ensemble des dimensions : on peut donc les sommer sans risque à n'importe quel niveau des hiérarchies. Les indicateurs dérivés, comme le prix moyen au kilo ou le chiffre d'affaires par article, ne sont pas additifs. Ils doivent être calculés **après** agrégation, comme un rapport de sommes, et non comme une moyenne de rapports.

### 3.2 Choix d'un schéma en flocon

Le schéma fourni par le sujet est un flocon, et il a été conservé tel quel. Chaque niveau de hiérarchie forme une table, reliée au niveau supérieur par une clé étrangère :

```
Temps    : d_periode (mois) → h_trimestriel (trimestre) → h_annee (année)
Magasin  : d_magasin (site) → d_ville_mag (ville) → h_dpt_mag (département, région)
           d_magasin (site) → h_type_mag (type, surfaces min/max)
Produit  : d_type_bonbon (nom)
```

Ce choix normalise les hiérarchies. Chaque appartenance (un mois à un trimestre, une ville à un département, etc.) n'est stockée qu'une seule fois, et la base garantit sa cohérence.

Le prix à payer, c'est le nombre de jointures. Un roll-up du site vers la région traverse par exemple trois tables. Avec ce volume de données (moins de 5 000 faits), ce coût est négligeable. Une dénormalisation en étoile ne se justifierait que pour des volumes beaucoup plus importants. Elle reste possible plus tard sous forme de vues, sans modifier le stockage.

On note aussi que la région n'a pas de table propre : c'est un attribut de `h_dpt_mag`. La hiérarchie géographique compte donc quatre niveaux logiques (site, ville, département, région) pour trois tables.

### 3.3 Clés

Les clés primaires sont les **clés naturelles** des fichiers sources : libellés, codes de mois, noms de site.

C'est un écart volontaire par rapport à la pratique habituelle en entrepôt de données, qui préfère des clés de substitution (*surrogate keys*). Ce choix se justifie ici par trois raisons :

- le jeu de données est petit et stable ;
- il faut pouvoir comparer directement les résultats avec les fichiers sources ;
- les outils en aval, comme Tableau, peuvent ainsi lire directement des libellés.

La section 8 discute des limites de ce choix.

## 4. Implémentation physique

### 4.1 Types et contraintes

| Table | Clé primaire | Clés étrangères | Remarques |
|---|---|---|---|
| `h_annee` | `annee` NUMBER(4) | aucune | |
| `h_trimestriel` | `trimestre` | `annee` → `h_annee` | |
| `d_periode` | `mois` | `trimestre` → `h_trimestriel` | |
| `h_dpt_mag` | `departement` | aucune | la région est un attribut |
| `d_ville_mag` | `ville` | `departement` → `h_dpt_mag` | |
| `h_type_mag` | `libelle` | aucune | `CHECK (surface_min <= surface_max)` |
| `d_magasin` | `nom_site` | `ville` → `d_ville_mag`, `libelle` → `h_type_mag` | `code_postal` en texte |
| `d_type_bonbon` | `nom` | aucune | |
| `f_vente_bonbon` | `id_vente` | `nom`, `mois`, `nom_site` → dimensions | toutes les FK sont `NOT NULL` |

Trois choix méritent une explication :

- **Les chaînes en `VARCHAR2(n CHAR)`.** Les tailles sont comptées en caractères et non en octets. Plusieurs libellés contiennent des caractères accentués (`févr-00`, `Réglis`), qui occupent deux octets en UTF-8. Avec un comptage en octets, ils pourraient dépasser la taille prévue.
- **Le code postal en texte.** C'est un identifiant, pas une grandeur : on ne fait aucun calcul dessus. Le stocker en texte préserve aussi les zéros en tête.
- **Les clés étrangères de la table de faits en `NOT NULL`.** Une vente doit toujours être rattachée à une modalité de chaque dimension. Sans cette contrainte, une vente sans magasin ou sans mois disparaîtrait des agrégats.

### 4.2 Index

Oracle indexe déjà automatiquement chaque clé primaire. Huit index B-arbre ont été ajoutés sur les clés étrangères :

- les trois clés de la table de faits (`mois`, `nom_site`, `nom`), utilisées dans toutes les jointures en étoile générées par Tableau ;
- les cinq liens hiérarchiques du flocon (`d_periode.trimestre`, `h_trimestriel.annee`, `d_magasin.ville`, `d_magasin.libelle`, `d_ville_mag.departement`), qui servent au roll-up et au drill-down.

Les statistiques de l'optimiseur ont été calculées après le chargement (`DBMS_STATS.GATHER_SCHEMA_STATS`).

Des index bitmap seraient plus adaptés aux colonnes de faible cardinalité, comme ici 9 bonbons ou 18 sites. Ils n'ont pas été retenus pour deux raisons : leur disponibilité dépend de l'édition d'Oracle installée sur le serveur, et le volume actuel n'en justifie pas l'usage.

## 5. Chargement

Le chargement se fait par un script SQL unique (`load.sql`), généré à partir des CSV. On n'utilise pas l'assistant d'import de SQL Developer. Cette option a trois avantages :

1. **Reproductibilité.** Le script complet, corrections comprises, est versionné avec le reste du projet. Il permet de reconstruire la base à l'identique sans aucune manipulation manuelle.
2. **Idempotence.** Le script vide d'abord les tables, des enfants vers les parents, avant de les remplir. On peut donc le relancer sans créer de doublons.
3. **Indépendance vis-à-vis de l'encodage.** Les libellés accentués sont écrits avec `UNISTR` (par exemple `UNISTR('f\00E9vr-00')`). Le fichier ne contient ainsi que des caractères ASCII, et donne le même résultat quel que soit le jeu de caractères du client.

Les insertions se font en lots de 250 lignes (`INSERT ALL`), dans l'ordre imposé par les dépendances référentielles, et sont validées par un `COMMIT` unique en fin de script.

## 6. Qualité des données

L'audit des fichiers sources a été réalisé avant le chargement : unicité des clés, typage des mesures, couverture référentielle de chaque lien. Il a révélé deux anomalies **bloquantes**. Toutes deux ont été corrigées dans `load.sql`. Les fichiers sources ne sont pas modifiés.

**Anomalie 1 : site absent de la dimension.** Le site `Bron_H` apparaît dans 666 lignes de faits, soit 13,4 % des ventes. Il n'existe pas dans `d_magasin.csv`.

Deux options étaient possibles :
- rejeter les faits, ce qui fausse tous les agrégats ;
- compléter la dimension.

C'est la seconde qui a été retenue. Le membre ajouté ne contient que les informations déductibles sans ambiguïté :
- la ville, Lyon, comme les sites `Bron_E` et `Bron_S` ;
- le type, hypermarché, d'après le suffixe `_H` utilisé de façon cohérente pour `Cassis_H` et `Roubaix_H` ;
- le code postal de Bron.

Le responsable et l'adresse restent `NULL`, plutôt que d'être inventés.

**Anomalie 2 : hiérarchie temporelle incomplète.** `d_periode.csv` contient les douze mois de 2015, mais `h_trimestriel.csv` et `h_annee.csv` s'arrêtent en 2014. L'année 2015 et ses quatre trimestres ont été ajoutés.

Cette correction n'a aucun effet sur les mesures, puisqu'aucune vente n'est datée de 2015. Elle rétablit seulement la cohérence du calendrier.

Plusieurs observations **non bloquantes** ont aussi été relevées. Elles n'ont pas été corrigées, car elles relèvent de l'interprétation métier :

- **Trois ventes nulles** sur les trois mesures à la fois.
- **Cinq ventes atypiques** : type « Langue de chat », site `La_pause_bonbon`, année 2007. Leur chiffre d'affaires est de l'ordre de 200 à 20 000, contre environ 200 000 en moyenne. Cela évoque une erreur d'échelle à la saisie.
- **Six sites sans aucune vente** : `Bron_S`, `Le_bon_thabor`, `Nantes_h`, `Bordeaux_H`, `Rennes_S`, `Strasbourg_supp`. Toute analyse par site ou par type de magasin doit en tenir compte.
- **Une incohérence de casse dans les noms de site** : `Nantes_h` contre `Bordeaux_H`. Elle est sans effet sur les jointures, mais pourrait gêner un regroupement fondé sur le suffixe.

Ces points sont transmis au Rôle 2 (qualité) et au Rôle 4 (interprétation).

## 7. Validation

Le script `checks.sql` regroupe les contrôles exécutés après le chargement. Il ne modifie rien et peut être relancé à tout moment. Tous les contrôles sont satisfaits :

| Contrôle | Résultat |
|---|---|
| Contraintes PK et FK actives | 9 clés primaires et 8 clés étrangères, toutes `ENABLED` |
| Lignes orphelines, pour chacun des 8 liens | 0 |
| Volumétrie | identique aux sources, plus les ajouts documentés en section 6 |
| `SUM(nombre)` | 248 104 344, identique aux sources |
| `SUM(poids)` | 4 974 571, identique aux sources |
| `SUM(ca)` | 1 003 339 645, identique aux sources |
| Valeurs négatives ou manquantes dans les mesures | 0 |

Volumétrie finale : `f_vente_bonbon` 4 970 ; `d_magasin` 18 ; `d_ville_mag` 9 ; `h_dpt_mag` 9 ; `h_type_mag` 5 ; `d_periode` 192 ; `h_trimestriel` 64 ; `h_annee` 16 ; `d_type_bonbon` 9.

L'égalité des totaux entre les fichiers sources et la base constitue le **critère d'acceptation** du chargement. Le Rôle 3 doit retrouver ces mêmes valeurs dans Tableau. Tout écart signalerait un problème de jointure dans la source de données Tableau, par exemple une jointure interne qui exclut des membres, ou une duplication due à un mauvais niveau de jointure.

## 8. Limites et perspectives

**Représentation du temps.** Le mois est stocké sous forme de libellé (`janv-00`). Ce libellé ne se trie pas chronologiquement et ne se prête pas aux calculs de dates. L'ajout dans `d_periode` d'un attribut `DATE`, ou d'un numéro de mois et d'une année, faciliterait les analyses de saisonnalité et les comparaisons d'une période à l'autre. Ce serait un enrichissement naturel à coordonner avec le Rôle 2.

**Clés naturelles.** Les clés naturelles rendent le modèle sensible aux changements de libellé, par exemple si un magasin est renommé. Elles empêchent aussi de conserver l'historique des attributs de dimension (dimensions à évolution lente). Si l'entrepôt devait être alimenté de façon continue, il faudrait introduire des clés de substitution.

**Composante agrégée.** Le compte dispose des privilèges nécessaires aux vues matérialisées avec réécriture de requêtes. Une couche d'agrégats précalculés matérialiserait la composante MOLAP de l'approche HOLAP au sein même d'Oracle. Exemples : chiffre d'affaires par région et trimestre, ou par type de magasin et année. Le choix des agrégats doit suivre les scénarios d'analyse retenus par les Rôles 3 et 4.

**Enrichissement.** Les fichiers `e_*` du Rôle 2 seront intégrés dans un script dédié (`enrich_integrate.sql`), selon les mêmes principes : clés étrangères vers les dimensions existantes, chargement idempotent, contrôles ajoutés à `checks.sql`.

## Annexe : reconstruction de la base

Pour reconstruire la base, on exécute les scripts du dossier `sql/` dans l'ordre suivant :

1. `ddl.sql`
2. `load.sql`
3. `index.sql`
4. `checks.sql`

Le dernier script doit reproduire les résultats de la section 7.

Le script `grants.sql` donne ensuite aux membres du groupe un droit de lecture seule (`SELECT`) sur les neuf tables. Les autres membres interrogent les tables en les préfixant par le schéma propriétaire (`proprietaire.f_vente_bonbon`). Dans Tableau, il suffit de choisir ce schéma au moment de la connexion Oracle.
