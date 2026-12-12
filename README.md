# Caramba — Entrepôt de données / OLAP

Projet de groupe **M2 SISE** (TP Entrepôts de données).  
Mise en œuvre de l’entrepôt **Caramba** en approche **HOLAP** : stockage relationnel **Oracle**, analyses et reporting sous **Tableau Software**.

Énoncé : [`docs/sujet/TP_DW.pdf`](docs/sujet/TP_DW.pdf)

---

## Objectifs du TP

1. Implémenter Caramba (1 fait + 3 dimensions en schéma flocon) sous Oracle  
2. Enrichir les données pour des analyses OLAP plus riches  
3. Proposer des requêtes décisionnelles et des tableaux de bord Tableau  
4. Interpréter les résultats et formuler des recommandations à l’entreprise de vente de bonbons  
5. Présenter l’application décisionnelle (scénarios, navigation, restitution)

---

## Équipe

| Rôle | Nom | Responsabilité |
|------|-----|----------------|
| **R1** | Meroua Amirat | Architecte Oracle (DDL, chargement, intégrité) |
| **R2** | Yassine Zahi | Data Engineer (qualité, enrichissements, ETL Python) |
| **R3** | Soraya Saad | Analyste OLAP / Tableau (hiérarchies, dashboards) |
| **R4** | Thomas Fonferrier | Business Analyst (scénarios, interprétation, soutenance) |

Détail de la répartition : [`docs/ROLES.md`](docs/ROLES.md)

---

## Arborescence

```
projet-entrepot-donnees/
├── README.md
├── data/caramba/              # CSV sources (fait + dimensions + hiérarchies)
├── docs/
│   ├── sujet/TP_DW.pdf        # Énoncé
│   ├── ROLES.md               # Rôles du groupe
│   ├── assets/                # Schéma Caramba
│   └── compte_rendu/          # Compte rendu LaTeX + PDF
├── oracle/                    # R1 — scripts SQL + mapping
├── r2_enrichissement/         # R2 — pipeline Python, sorties e_*, SQL Oracle R2
├── tableau/                   # R3 — workbooks, feuilles, questions, requêtes OLAP
└── r4_business/               # R4 — scénarios métier + diaporama de soutenance
```

---

## Données

Les 9 fichiers sources sont dans [`data/caramba/`](data/caramba/) :

| Fichier | Rôle |
|---------|------|
| `f_vente_bonbon.csv` | Table de faits (nombre, poids, CA) |
| `d_magasin.csv`, `h_type_mag.csv`, `d_ville_mag.csv`, `h_dpt_mag.csv` | Dimension magasin + géographie / type |
| `d_periode.csv`, `h_trimestriel.csv`, `h_annee.csv` | Dimension temps |
| `d_type_bonbon.csv` | Dimension produit |

**Volumes de contrôle** (après chargement Oracle) : 4 970 ventes · CA = 1 003 339 645 · nombre = 248 104 344 · poids = 4 974 571  
Détails et anomalies documentés dans [`oracle/mapping.md`](oracle/mapping.md).

---

## Par rôle — où trouver quoi

### R1 — Oracle

- Scripts : [`oracle/sql/`](oracle/sql/) (`ddl` → `load` → `index` → `checks` → `grants`)
- Doc : [`oracle/mapping.md`](oracle/mapping.md)
- Serveur fac : `db-etu.univ-lyon2.fr` · port `1521` · SID `DBETU` (VPN ou réseau fac)

### R2 — Enrichissement

```bash
cd r2_enrichissement
python -m pip install -r requirements.txt
python pipeline_caramba_r2.py
```

- Lit les CSV dans `data/caramba/`
- Produit les fichiers `e_*` dans `r2_enrichissement/sorties/`
- Scripts Oracle R2 : `r2_enrichissement/oracle_r2/`
- Doc : [`r2_enrichissement/README.md`](r2_enrichissement/README.md)

### R3 — Tableau

- Classeur : [`tableau/Caramba_R3.twbx`](tableau/Caramba_R3.twbx)
- Feuilles : [`tableau/feuilles/`](tableau/feuilles/)
- Questions couvertes : [`tableau/questions_decisionnelles.md`](tableau/questions_decisionnelles.md)
- Requêtes SQL OLAP : [`tableau/requetes_olap.sql`](tableau/requetes_olap.sql)

### R4 — Business / soutenance

- Mémo métier : [`r4_business/scenarios_recommandations.md`](r4_business/scenarios_recommandations.md)
- Diaporama : [`r4_business/soutenance/diaporama_soutenance.pdf`](r4_business/soutenance/diaporama_soutenance.pdf)
- Scénarios écrits : [`r4_business/soutenance/scenarios_analyses.pdf`](r4_business/soutenance/scenarios_analyses.pdf)

---

## Livrables transverses

| Livrable | Emplacement |
|----------|-------------|
| Compte rendu (PDF) | [`docs/compte_rendu/compte_rendu_caramba.pdf`](docs/compte_rendu/compte_rendu_caramba.pdf) |
| Diaporama soutenance | [`r4_business/soutenance/diaporama_soutenance.pdf`](r4_business/soutenance/diaporama_soutenance.pdf) |
| Scénarios d’analyse | [`r4_business/soutenance/scenarios_analyses.pdf`](r4_business/soutenance/scenarios_analyses.pdf) |

### Recompiler les PDF LaTeX

```bash
# Compte rendu
cd docs/compte_rendu && pdflatex compte_rendu_caramba.tex

# Soutenance
cd r4_business/soutenance
pdflatex diaporama_soutenance.tex
pdflatex scenarios_analyses.tex
```

---

## Points d’attention

- **Bron_H** a été ajouté au chargement Oracle (présent dans les ventes, absent du CSV magasin).
- **Aucune vente en 2015** (calendrier complété, fait vide).
- **6 magasins** sans vente dans le fait.
- Enrichissements R2 intégrés en Oracle, **pas encore branchés** dans le classeur Tableau de démo.
- Les analyses présentées pilotent au **CA**, pas à la marge.

---

## Enchaînement du groupe

```
R1 (schéma + load) → R2 (enrichissements) → R3 (Tableau) → R4 (scénarios / soutenance)
```

Avant la soutenance : répétition démo — **R3 navigue**, **R4 commente**.
