# Caramba — pipeline ETL Python (Rôle 2)

**M2 SISE · Entrepôts de données**

Ce dossier contient les traitements Python, les enrichissements, les contrôles qualité, les résultats et les scripts d'intégration Oracle. Les données Caramba d'origine ne sont pas modifiées.

## Sources et exécution

Le pipeline lit les **9 fichiers CSV Caramba** dans `../data/caramba/` (emplacement nominal). En secours, il accepte encore un sous-dossier local `data/` ou d’anciens CSV à la racine du dépôt.

Les sources supplémentaires sont dans `sources_externes/` : indice des prix à la consommation et fichier Insee des populations communales.

Depuis le dossier `r2_enrichissement/` :

```bash
python -m pip install -r requirements.txt
python pipeline_caramba_r2.py
```

## Données enrichies publiées

| Fichier dans `sorties/` | Clé | Volume vérifié |
|---|---|---:|
| `e_inflation_annuelle.csv` | `annee` | 15 |
| `e_population_historique.csv` | `annee`, `ville` | 81 |
| `e_saisonnalite.csv` | `mois` | 192 |
| `e_indicateurs_commerciaux.csv` | `id_vente` | 4 970 |
| `bilan_annuel_inflation.csv` | `annee` | 15 |

Le dossier contient aussi `audit_cles_sans_reference.csv`.

## Oracle — intégration déjà effectuée

Les quatre enrichissements ont été chargés et contrôlés dans le nouveau schéma. La vue `VENTES_ENRICHIES` associe ces données aux 4 970 ventes du schéma de référence. Les scripts SQL et contrôles sont dans `oracle_r2/`.

**Important :** les scripts SQL de création documentent les objets existants. Ne pas les réexécuter dans un schéma où les objets sont déjà présents. Le pipeline exporte des CSV, mais ne recharge pas Oracle automatiquement.

## Limites

- Les données de population sont renseignées pour **2006–2014** ; aucune population annuelle n'a été inventée pour 2000–2005.
- Les trois ventes avec nombre et poids nuls sont conservées ; les ratios correspondants restent non définis.
- Le CA à prix constants utilise l'IPC général comme indicateur de comparaison, et non un indice spécifique des confiseries.
- L'unité monétaire du CA et l'unité de poids ne sont pas documentées dans les sources initiales.
- Les populations correspondent aux communes et ne mesurent pas la clientèle ou la zone de chalandise des magasins.
- Le CSV original `d_magasin.csv` contient 17 magasins ; Oracle en contient 18 après la correction de `Bron_H`.
