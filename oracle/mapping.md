# Partie Oracle (Rôle 1)

Les 9 tables de Caramba sont créées et chargées sur le serveur Oracle de la fac (`db-etu.univ-lyon2.fr`, port 1521, SID `DBETU`). On y accède depuis la fac ou avec le VPN.

## Scripts (`sql/`)

À lancer dans cet ordre si on doit reconstruire la base :

1. `ddl.sql` : création des tables (PK, FK)
2. `load.sql` : chargement des CSV (on peut le relancer, il vide les tables avant)
3. `index.sql` : index sur les clés de jointure
4. `checks.sql` : vérifications après chargement
5. `grants.sql` : droits de lecture pour le groupe

## Schéma

On a gardé le schéma en flocon du sujet :

```
Temps   : d_periode (mois) → h_trimestriel → h_annee
Magasin : d_magasin → d_ville_mag → h_dpt_mag (département, région)
          d_magasin → h_type_mag (type, surfaces)
Produit : d_type_bonbon
Faits   : f_vente_bonbon (nombre, poids, ca)
```

Les noms des tables et des colonnes sont ceux des CSV. Seule différence : `CA` devient `ca`. Le code postal est stocké en texte.

## Corrections faites au chargement

Les CSV n'ont pas été modifiés : les corrections sont dans `load.sql`.

- **Bron_H** : ce magasin apparaît dans 666 ventes, mais il manque dans `d_magasin.csv`. Je l'ai ajouté (Lyon, hypermarché), sans responsable ni adresse, pour ne pas perdre ces ventes.
- **2015** : les mois de 2015 sont dans `d_periode.csv`, mais pas dans `h_annee` ni `h_trimestriel`. J'ai ajouté l'année et ses 4 trimestres. Il n'y a aucune vente en 2015.

## À savoir pour l'analyse

- Une ligne de `f_vente_bonbon` correspond à une vente. Le même bonbon peut avoir plusieurs lignes pour un même magasin et un même mois, il faut donc toujours faire des sommes.
- 6 magasins n'ont aucune vente : Bron_S, Le_bon_thabor, Nantes_h, Bordeaux_H, Rennes_S, Strasbourg_supp.
- 5 ventes de « Langue de chat » à La_pause_bonbon en 2007 ont un CA anormalement bas (200 à 20 000, contre environ 200 000 d'habitude). C'est peut-être une erreur de saisie.
- 3 ventes sont à 0 partout.

## Vérifications

Tout est OK : il n'y a aucune ligne orpheline, et les totaux sont les mêmes que dans les CSV.

| | Total |
|---|---|
| nombre | 248 104 344 |
| poids | 4 974 571 |
| ca | 1 003 339 645 |

Volumes : 4 970 ventes, 18 magasins, 9 bonbons, 192 mois.

Si vous ne retrouvez pas ces totaux dans Tableau, c'est probablement un problème de jointure.

## Accès

Les tables sont dans mon schéma Oracle. Pour les lire, il faut ajouter le nom du schéma devant la table, par exemple `schema.f_vente_bonbon`. Je vous donne le nom en privé. Dans Tableau, il suffit de choisir ce schéma à la connexion.

Pour avoir l'accès, envoyez-moi votre login Oracle.
