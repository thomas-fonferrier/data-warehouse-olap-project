-- =====================================================================
-- Projet Caramba - Entrepot de donnees (HOLAP / Oracle)
-- Role 1 : Architecte Oracle
-- Script : index.sql  -> index pour accelerer les requetes OLAP / Tableau
-- A lancer apres ddl.sql et load.sql
--
-- Rappel : Oracle cree deja automatiquement un index sur chaque
-- cle primaire (PK). On ajoute ici des index sur les cles etrangeres (FK),
-- c'est-a-dire les colonnes utilisees dans les jointures.
-- =====================================================================

-- 1. Table de faits : les 3 cles vers les dimensions
--    (Tableau fait une jointure sur ces colonnes a chaque requete)
CREATE INDEX idx_vente_mois     ON f_vente_bonbon (mois);
CREATE INDEX idx_vente_site     ON f_vente_bonbon (nom_site);
CREATE INDEX idx_vente_bonbon   ON f_vente_bonbon (nom);

-- 2. Hierarchies du flocon : pour monter / descendre vite (roll-up / drill-down)
CREATE INDEX idx_periode_trim   ON d_periode (trimestre);
CREATE INDEX idx_trim_annee     ON h_trimestriel (annee);
CREATE INDEX idx_magasin_ville  ON d_magasin (ville);
CREATE INDEX idx_magasin_type   ON d_magasin (libelle);
CREATE INDEX idx_ville_dpt      ON d_ville_mag (departement);

-- 3. Statistiques : on aide l'optimiseur Oracle a choisir le meilleur plan
EXEC DBMS_STATS.GATHER_SCHEMA_STATS(USER);

-- Verification : liste des index de nos tables
SELECT table_name, index_name, uniqueness
FROM   user_indexes
WHERE  table_name IN ('H_ANNEE','H_TRIMESTRIEL','D_PERIODE',
                      'H_DPT_MAG','D_VILLE_MAG','H_TYPE_MAG','D_MAGASIN',
                      'D_TYPE_BONBON','F_VENTE_BONBON')
ORDER BY table_name, index_name;
