# Caramba — analyse métier (Rôle 4)

TP entrepôts / OLAP — groupe Caramba  
Rôle : Business Analyst (présentation, scénarios, interprétation, recommandations)

Je n’ai pas touché au schéma Oracle ni aux dashboards. Je m’appuie sur ce que R1 a chargé, ce que R2 a enrichi côté Python/Oracle, et surtout sur le classeur Tableau de R3 (`tableau/Caramba_R3.twbx`). Les totaux qu’on garde en tête pour la démo : CA ≈ 1 003 M, nombre ≈ 248 M, poids ≈ 5 M (mêmes chiffres que dans `oracle/mapping.md` et la note de R3).

---

## Besoins d’analyse de l’entreprise

Caramba vend des bonbons dans différents formats de magasin, sur plusieurs années et régions. Ce qu’on veut vraiment savoir pour décider :

1. **Temps** — le CA monte-t-il vraiment, ou y a-t-il des creux / une saisonnalité forte ?
2. **Géo** — quelles régions (puis villes / sites) tirent le chiffre ? Y a-t-il des zones mortes ?
3. **Format magasin** — épicerie, hyper, confiserie… lequel rapporte, et est-ce stable dans le temps ?
4. **Assortiment** — quels bonbons portent le CA, lesquels sont en queue ?
5. **Fiabilité** — avant de recommander quoi que ce soit, est-ce que les données sont propres ? (R1 a déjà signalé des trucs chelous)

Les mesures qu’on lit dans Tableau : `nombre`, `poids`, `CA` (sommes). Pas de marge / coût dans les vues actuelles — R2 a des pistes (inflation, ratios), mais elles ne sont pas branchées dans le classeur pour la soutenance.

---

## Scénarios de navigation (avec R3)

Cinq parcours. En démo : R3 clique, je commente. Les noms de vues sont ceux de la note `tableau/questions_decisionnelles.md`.

### Scénario 1 — Saisonnalité et évolution annuelle

**Question métier :** le CA évolue-t-il dans le temps ? Y a-t-il une saisonnalité ?

**Vue :** CA par annee et trimestre  
**Hiérarchie :** Temps (année → trimestre → mois)  
**Opérations :** roll-up / drill-down (+/− sur la hiérarchie)

**Ce qu’on fait en live :**
- partir au niveau année
- descendre sur 2012 (année forte) puis remonter
- éventuellement descendre au mois pour montrer la rentrée / l’automne

**Lecture attendue :** on voit un pic autour de 2012 (~93 M de CA), des années plus faibles en 2008–2009 (~56 M / ~49 M). Côté mois (tous ans confondus), sept–oct–nov sortent nettement devant ; décembre est bizarrement bas — à commenter sans trop spéculer (peut-être un effet données, pas forcément « pas de Noël »).

### Scénario 2 — Performance géographique

**Question métier :** quelles régions vendent le plus ? Où zoomer ensuite ?

**Vue :** CA par region, ville et site  
**Hiérarchie :** Géographie (région → ville → site)  
**Opération :** drill-down

**Ce qu’on fait en live :**
- classer les régions au CA
- drill sur Hauts-de-France (gros contributeur) jusqu’aux sites (Roubaix_H, etc.)
- montrer qu’on peut descendre ville → site

**Lecture attendue :** Hauts-de-France en tête (~227 M), puis Ile-de-France et PACA. Auvergne-Rhône-Alpes est plus bas en région mais Bron_H pèse très lourd en site (R1 l’a rajouté parce qu’il manquait dans le CSV magasin — à rappeler pour pas se faire piéger en questions).

### Scénario 3 — Quel format de magasin ?

**Question métier :** quel type de magasin génère le plus de CA ?

**Vue :** CA par type de magasin  
**Hiérarchie :** Type de magasin (surfaces min/max côté dimension)  
**Opération :** slice (ex. filtrer une année pour isoler)

**Ce qu’on fait en live :**
- CA global par libellé (épicerie, hypermarché, confiserie…)
- slice éventuel sur une année (ex. 2012) pour montrer que le classement ne « saute » pas n’importe comment

**Lecture attendue :** épicerie (~280 M) et hypermarché (~253 M) dominent ; confiserie suit ; supermarché / supérette sont clairement derrière. Attention : ce n’est pas un CA « par m² » — on n’a pas normalisé par surface dans Tableau.

### Scénario 4 — Assortiment produits

**Question métier :** quels bonbons pèsent vraiment dans le CA ?

**Vue :** CA par bonbon  
**Dimension :** Produit  
**Opération :** tri décroissant sur le CA

**Ce qu’on fait en live :**
- trier les 9 types
- éventuellement croiser mentalement avec une région (R3 a aussi des requêtes dice type Hauts-de-France × bonbon si on veut approfondir hors dashboard)

**Lecture attendue :** Dragibus largement devant (~227 M), puis Arlequin / Carambar / Malabar. Krema et Réglis tout en bas — candidats à un regard assortiment (réduire, repositionner, ou enquêter sur la dispo en rayon).

### Scénario 5 — Formats × temps

**Question métier :** les formats de magasin évoluent-ils pareil dans le temps ?

**Vue :** Evolution du CA par type de magasin  
**Hiérarchies :** Temps × Type de magasin  
**Opération :** dice (ex. une année + un type, ou courbe multi-séries)

**Ce qu’on fait en live :**
- montrer les courbes / séries par type sur les années
- dice éventuel : une année + un format pour isoler

**Lecture attendue :** on vérifie si le leadership épicerie/hyper tient sur la période, et si le creux 2008–2009 touche tous les formats ou surtout certains. Utile pour ne pas recommander un format sur une seule année « chanceuse ».

---

## Interprétation des résultats

Chiffres arrondis, croisés avec les totaux Oracle / Tableau (si ça ne match pas en démo, c’est souvent une jointure — R1 l’a déjà écrit).

**Vue d’ensemble.** Sur 2000–2014 on arrive à environ **1 milliard de CA**. Pas de ventes en 2015 (les mois sont dans le calendrier, le fait est vide — cf. mapping R1).

**Temps.** Globalement ça monte, avec un **pic en 2012**, puis ça redescend un peu en 2013–2014. Le **creux 2008–2009** est flagrant ; on peut le rattacher à la crise sans en faire une analyse macro. Dans l’année : **automne fort** (sept–oct–nov), début d’année plus soft, **décembre très bas** — perso je le traite comme un point douteux (données ?) plutôt que comme « les gens n’achètent pas à Noël ».

**Géo.** Concentration : **Hauts-de-France** tire le CA ; Ile-de-France et PACA derrière. Quelques sites pèsent très lourd (Roubaix_H, Bron_H, La_pause_bonbon, Cassis_H…). **6 magasins sans aucune vente** dans le fait (Bron_S, Le_bon_thabor, Nantes_h, Bordeaux_H, Rennes_S, Strasbourg_supp) — soit pas encore ouverts / mal rattachés, soit trou de données. À ne pas vendre comme « magasin à fermer » sans vérifier.

**Formats.** Épicerie + hypermarché = gros du CA. Les petits formats (supermarché, supérette) contribuent peu en volume de CA agrégé. On n’a pas le trafic client ni le panier moyen : on reste prudent sur « fermer les supers ».

**Produits.** Assortiment très déséquilibré : **Dragibus** concentre une part énorme ; **Krema** est marginal. Les « Langue de chat » ont un CA global correct, mais R1 a trouvé **5 ventes à La_pause_bonbon en 2007 avec un CA anormalement bas** (genre 200 à 20k au lieu de ~200k) — probable erreur de saisie. 3 ventes à zéro aussi.

**Limite importante.** Les dashboards actuels ne montrent pas de marge. Un produit à fort CA peut être peu rentable ; on ne peut pas le dire avec le classeur R3 seul.

---

## Et les enrichissements R2 ?

R2 a produit (entre autres) inflation / CA à prix constants, population communale, saisonnalité enrichie, indicateurs type CA par unité. C’est intégré côté Oracle / scripts `r2_enrichissement/`, et ça **motive** bien certaines questions (est-ce que la hausse de CA est de l’inflation ? est-ce que les régions « fortes » sont juste plus peuplées ?).

Par contre, R3 l’a noté clairement : **ces enrichissements ne sont pas dans le classeur Tableau** qu’on présente. En soutenance on reste donc sur les 5 vues R3. On peut dire à l’oral : « on a préparé des indicateurs supplémentaires (inflation, population) pour aller plus loin, mais la démo live s’appuie sur le cube actuel ».

Ça évite de promettre un filtre « CA constant 2014 » qui n’existe pas à l’écran.

---

## Recommandations

Pas magique, juste ce qu’on peut défendre avec le cube actuel.

1. **Assortiment — pousser les locomotives.** Prioriser la dispo / mise en avant de Dragibus, Arlequin, Carambar, Malabar sur les gros sites. Pour Krema (et un peu Réglis) : regarder le rayon (présence, prix, rotation) avant de couper ou de relancer en promo.

2. **Géo — capitaliser Hauts-de-France, ne pas ignorer les « trous ».** Roubaix (et le couple hyper / épicerie) mérite d’être le terrain d’essai pour les campagnes. En parallèle, clarifier le statut des **6 magasins sans vente** : erreur de rattachement, ouverture jamais faite, ou canal mort ? Sinon on fausse le pilotage réseau.

3. **Saisonnalité — campagnes rentrée / automne.** Septembre–novembre sont les mois les plus porteurs en CA agrégé : stock, PLV et promos là-dessus. Décembre à investiguer (données vs réalité magasin) avant d’investir « Noël » sur la foi du cube seul.

4. **Formats — épicerie et hyper comme cœur de réseau.** Le CA le dit ; la reco n’est pas « fermer les supers », plutôt : tester l’assortiment locomotives d’abord en épicerie/hyper, et juger les petits formats sur d’autres critères (couverture locale, image) qu’on n’a pas dans l’entrepôt actuel.

5. **Qualité données avant arbitrage lourd.** Corriger / documenter les ventes anormales « Langue de chat » 2007, confirmer Bron_H (déjà ajouté par R1), et idéalement brancher un jour les indicateurs R2 (CA constant, population) dans Tableau pour ne pas confondre croissance nominale et volume réel.

6. **Piste d’enrichissement utile pour la suite.** Un coût d’achat / marge par bonbon changerait pas mal les reco assortiment. Aujourd’hui on pilote au CA, pas à la marge — à dire clairement à l’entreprise.

---

## Trame de soutenance

Ordre prévu (à ajuster selon le temps imparti) :

| Temps indicatif | Qui | Quoi |
|-----------------|-----|------|
| ~1 min | R4 | Contexte Caramba + ce qu’on cherche (les 5 besoins) |
| ~1 min | R1 (bref) | Entrepôt Oracle flocon, chargement OK, totaux |
| ~30 s | R2 (bref) | Enrichissements faits, pas tous dans Tableau |
| ~5–7 min | R3 navigue / R4 commente | Les 5 scénarios dans l’ordre 1 → 5 |
| ~2–3 min | R4 | Interprétation + recommandations |
| questions | groupe | Anomalies, Bron_H, magasins vides, pourquoi pas la marge… |

**Script démo (ce que je dis pendant que R3 clique) — version courte :**

1. « On regarde d’abord le temps : le CA n’est pas plat, pic 2012, creux 2008–2009, automne plus fort. »
2. « Ensuite la carte : Hauts-de-France devant, on descend jusqu’aux sites. »
3. « Les formats : épicerie et hyper portent le CA. »
4. « Les produits : Dragibus concentre beaucoup, Krema très peu. »
5. « Enfin formats dans le temps : pour voir si le schéma tient d’une année sur l’autre. »
6. « Recommandations : assortiment, géo, campagnes automne, nettoyer les anomalies, et garder en tête qu’on n’a pas la marge. »

### Avant le jour J

- [ ] Répétition une fois avec R3 (mêmes clics, mêmes phrases)
- [ ] Vérifier que les totaux Tableau collent encore (sinon jointure cassée — cf. note R1)
- [ ] VPN / accès Oracle si la connexion live est exigée (sinon twbx extrait)
- [ ] Ne pas improviser sur les enrichissements R2 à l’écran s’ils ne sont pas là
- [ ] Avoir sous la main la liste des 6 magasins sans vente + l’anomalie Langue de chat

---

## Fichiers liés

- Classeur : `tableau/Caramba_R3.twbx`
- Questions R3 : `tableau/questions_decisionnelles.md`
- Mapping / qualité R1 : `oracle/mapping.md`
- Enrichissements R2 : `r2_enrichissement/` (notamment `sorties/` et le README)
- Répartition des rôles : `docs/ROLES.md`
- Sujet : `docs/sujet/TP_DW.pdf`
- Soutenance : `r4_business/soutenance/`
