# Répartition des rôles — TP Entrepôt Caramba (HOLAP / Oracle / Tableau)

Schéma : 1 table de faits + 3 dimensions avec hiérarchies (flocon).  
Enchaînement : **Rôle 1 → Rôle 2 → Rôle 3 → Rôle 4**.

Emplacements dans le dépôt : données `data/caramba/` · Oracle R1 `oracle/` · enrichissements R2 `r2_enrichissement/` · Tableau R3 `tableau/` · business / soutenance R4 `r4_business/` · documentation `docs/`.

---

## Vue d’ensemble

| Rôle | Nom | Focus | Ne fait pas |
|------|-----|-------|-------------|
| 1 | Architecte Oracle | DDL, FK, chargement CSV → Oracle | Dashboards Tableau, interprétation métier |
| 2 | Data Engineer | Enrichissement, qualité, ETL étendu | DDL de base (sauf avec R1), reporting final |
| 3 | Analyste OLAP / Tableau | Hiérarchies, requêtes, dashboards | Scripts Oracle de création, soutenance |
| 4 | Business Analyst | Scénarios, interprétation, recommandations | Schéma, ETL, construction des vues |

---

## Répartition des fichiers CSV

### Fait

| Fichier | Contenu | Rôle propriétaire | Rôles consommateurs |
|---------|---------|-------------------|---------------------|
| `f_vente_bonbon.csv` | Faits ventes (`id_vente`, `nombre`, `poids`, `CA`, `nom`, `mois`, `nom_site`) | **R1** (chargement) | R2 (enrichissement), R3 (mesures), R4 (lecture métier) |

### Dimension Magasin (+ hiérarchies)

| Fichier | Contenu | Rôle propriétaire | Rôles consommateurs |
|---------|---------|-------------------|---------------------|
| `d_magasin.csv` | Sites (`nom_site`, responsable, adresse, CP, ville, libellé type) | **R1** | R2, R3, R4 |
| `h_type_mag.csv` | Type magasin (`libellé`, surface_min/max) | **R1** | R2, R3, R4 |
| `d_ville_mag.csv` | Ville → département | **R1** | R2, R3, R4 |
| `h_dpt_mag.csv` | Département → région | **R1** | R2, R3, R4 |

### Dimension Temps (+ hiérarchies)

| Fichier | Contenu | Rôle propriétaire | Rôles consommateurs |
|---------|---------|-------------------|---------------------|
| `d_periode.csv` | Mois → trimestre | **R1** | R2, R3, R4 |
| `h_trimestriel.csv` | Trimestre → année | **R1** | R2, R3, R4 |
| `h_annee.csv` | Années | **R1** | R2, R3, R4 |

### Dimension Produit

| Fichier | Contenu | Rôle propriétaire | Rôles consommateurs |
|---------|---------|-------------------|---------------------|
| `d_type_bonbon.csv` | Types de bonbons (`nom`) | **R1** | R2 (enrichissement produit), R3, R4 |

### Fichiers d’enrichissement (à créer — Rôle 2)

| Fichier proposé | Contenu indicatif | Propriétaire | Consommateurs |
|-----------------|-------------------|--------------|---------------|
| `e_produit_enrichi.csv` | Catégorie, prix unitaire, coût, saisonnalité | **R2** | R1 (intégration), R3, R4 |
| `e_magasin_enrichi.csv` | Surface réelle, ouverture, canal | **R2** | R1, R3, R4 |
| `e_geo_enrichi.csv` | Population / densités régionales | **R2** | R1, R3, R4 |
| `e_promo.csv` (optionnel) | Promotions par période × produit | **R2** | R1, R3, R4 |

> Convention : préfixe `e_` = enrichissement. R2 produit les fichiers ; R1 les intègre au schéma Oracle.

---

## Rôle 1 — Architecte Oracle

**Mission :** implémenter l’entrepôt Caramba en base relationnelle Oracle (approche HOLAP).

### Checklist

- [ ] Définir le schéma flocon (fait + dimensions + hiérarchies)
- [ ] Écrire le DDL Oracle (tables, PK, FK, types)
- [ ] Créer les index utiles (clés de jointure, filtres fréquents)
- [ ] Charger `f_vente_bonbon.csv`
- [ ] Charger `d_magasin.csv`, `h_type_mag.csv`, `d_ville_mag.csv`, `h_dpt_mag.csv`
- [ ] Charger `d_periode.csv`, `h_trimestriel.csv`, `h_annee.csv`
- [ ] Charger `d_type_bonbon.csv`
- [ ] Vérifier l’intégrité référentielle (pas d’orphelins fait ↔ dimensions)
- [ ] Valider les volumes (≈ lignes CSV vs tables Oracle)
- [ ] Intégrer les fichiers `e_*` fournis par R2 (ALTER / nouvelles tables + load)
- [ ] Documenter le mapping CSV → tables Oracle
- [ ] Fournir à R3 les infos de connexion / schéma stables

### Livrables

- Scripts SQL (`ddl.sql`, `load.sql`, éventuellement `enrich_integrate.sql`)
- Schéma Oracle cohérent et documenté

---

## Rôle 2 — Data Engineer (enrichissement)

**Mission :** enrichir l’entrepôt pour des analyses OLAP plus sophistiquées.

### Checklist

- [ ] Analyser les limites du modèle actuel (produit peu riche, pas de coût/promo, etc.)
- [ ] Proposer 2–4 enrichissements motivés par des besoins décisionnels
- [ ] Produire les fichiers `e_*.csv` (ou équivalent Excel → CSV)
- [ ] Documenter les sources et les règles de transformation
- [ ] Nettoyer / harmoniser les clés de jointure avec les CSV existants
- [ ] Détecter anomalies (doublons, mois incohérents, accents, FK cassées)
- [ ] Coordonner avec R1 le contrat d’intégration (noms de colonnes, PK)
- [ ] Remettre à R3/R4 un glossaire des nouveaux indicateurs possibles

### Livrables

- Fichiers `e_*.csv` + note d’enrichissement
- Scripts ETL / nettoyage (si hors Oracle)

### CSV sous responsabilité directe

- Propriétaire des **nouveaux** fichiers `e_*`
- Lecteur / auditeur qualité de tous les `f_*`, `d_*`, `h_*` (signale les problèmes à R1)

---

## Rôle 3 — Analyste OLAP / Tableau

**Mission :** requêtes décisionnelles HOLAP, cubes et tableaux de bord sous Tableau.

### Checklist

- [ ] Connecter Tableau à Oracle (schéma Caramba)
- [ ] Modéliser les hiérarchies Temps : mois → trimestre → année
- [ ] Modéliser les hiérarchies Géographie : site → ville → dpt → région
- [ ] Modéliser Type magasin / surfaces
- [ ] Modéliser Produit (+ attributs enrichis si présents)
- [ ] Définir les mesures : `nombre`, `poids`, `CA` (+ KPIs enrichis)
- [ ] Couvrir drill-down / roll-up / slice & dice
- [ ] Produire au moins 3–5 vues / dashboards alignés sur les scénarios de R4
- [ ] Vérifier la cohérence des totaux avec les agrégats Oracle
- [ ] Préparer la navigation démontrable en soutenance (filtres, hiérarchies)

### Livrables

- Workbook Tableau (`.twb` / `.twbx`)
- Liste des questions décisionnelles couvertes

### CSV / données consommées (lecture seule)

- Toutes les tables chargées par R1 (fait + dimensions + enrichissements)
- Pas de modification des fichiers sources sans accord R1/R2

---

## Rôle 4 — Business Analyst / Présentation

**Mission :** scénarios d’analyse, interprétation, recommandations et soutenance.

### Checklist

- [ ] Formuler les besoins d’analyse de l’entreprise de vente de bonbons
- [ ] Écrire 3–5 scénarios de navigation dans les cubes (avec R3)
- [ ] Interpréter les résultats des dashboards
- [ ] Formuler des recommandations actionnables (assortiment, géographie, saisonnalité, format magasin…)
- [ ] Structurer la présentation (démo + storytelling)
- [ ] Préparer la navigation live : cubes, reporting, explication des résultats
- [ ] Valider avec R2 que les enrichissements servent bien les scénarios

### Livrables

- Scénarios d’analyse écrits
- Support de présentation + recommandations finales

### CSV / données

- Lecture métier uniquement (pas de ownership technique)
- S’appuie sur les indicateurs définis avec R3 et les enrichissements de R2

---

## Matrice fichiers × rôles

| Fichier | R1 | R2 | R3 | R4 |
|---------|----|----|----|----|
| `f_vente_bonbon.csv` | Charge | Qualité / enrichit | Mesures | Interprète |
| `d_magasin.csv` | Charge | Qualité / enrichit | Hiérarchie magasin | Scénarios géo / format |
| `h_type_mag.csv` | Charge | Qualité / enrichit | Hiérarchie type | Recommandations format |
| `d_ville_mag.csv` | Charge | Qualité / enrichit | Hiérarchie géo | Scénarios région |
| `h_dpt_mag.csv` | Charge | Qualité / enrichit | Hiérarchie géo | Scénarios région |
| `d_periode.csv` | Charge | Qualité | Hiérarchie temps | Scénarios saisonnalité |
| `h_trimestriel.csv` | Charge | Qualité | Hiérarchie temps | Scénarios saisonnalité |
| `h_annee.csv` | Charge | Qualité | Hiérarchie temps | Scénarios saisonnalité |
| `d_type_bonbon.csv` | Charge | Enrichit fortement | Dimension produit | Assortiment |
| `e_*.csv` (créés) | Intègre | **Produit** | Exploite | Motive / interprète |

---

## Jalons de sync (groupe)

1. **Après R1** : schéma chargé, volumes OK → go enrichissement  
2. **Après R2** : `e_*` validés et intégrés → go Tableau  
3. **Après R3** : dashboards stables → go scénarios / slides  
4. **Avant soutenance** : répétition démo (R3 navigue, R4 commente)
