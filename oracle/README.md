# Rôle 1 — Oracle

- `mapping.md` — schéma, corrections de chargement, totaux de contrôle
- `sql/` — scripts dans l’ordre : `ddl.sql` → `load.sql` → `index.sql` → `checks.sql` → `grants.sql`

Les CSV sources sont dans `../data/caramba/` (le `load.sql` contient déjà les `INSERT`, pas de lecture fichier côté Oracle).
