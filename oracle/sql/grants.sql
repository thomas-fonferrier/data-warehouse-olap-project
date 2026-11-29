-- =====================================================================
-- Projet Caramba - Entrepot de donnees (HOLAP / Oracle)
-- Role 1 : Architecte Oracle
-- Script : grants.sql  -> droits de lecture pour les membres du groupe
-- Lecture seule (SELECT) : les autres peuvent lire, pas modifier.
-- Pour ajouter un membre : copier le bloc et remplacer le login.
-- =====================================================================

-- Membre : m256
GRANT SELECT ON h_annee        TO m256;
GRANT SELECT ON h_trimestriel  TO m256;
GRANT SELECT ON d_periode      TO m256;
GRANT SELECT ON h_dpt_mag      TO m256;
GRANT SELECT ON d_ville_mag    TO m256;
GRANT SELECT ON h_type_mag     TO m256;
GRANT SELECT ON d_magasin      TO m256;
GRANT SELECT ON d_type_bonbon  TO m256;
GRANT SELECT ON f_vente_bonbon TO m256;

-- Verification : liste des droits donnes
SELECT grantee, table_name, privilege
FROM   user_tab_privs_made
ORDER BY grantee, table_name;
