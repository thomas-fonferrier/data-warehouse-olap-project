-- =====================================================================
-- Projet Caramba - Entrepot de donnees (HOLAP / Oracle)
-- Role 1 : Architecte Oracle
-- Script : checks.sql  -> controles de qualite apres chargement
-- Peut etre relance a tout moment (il ne modifie rien).
-- =====================================================================


-- ---------------------------------------------------------------
-- CONTROLE 1 : les contraintes (PK, FK, CHECK) sont bien actives
-- Attendu : toutes les lignes avec STATUS = ENABLED
--   P = cle primaire, R = cle etrangere, C = check / not null
-- ---------------------------------------------------------------
SELECT table_name, constraint_name, constraint_type, status
FROM   user_constraints
WHERE  table_name IN ('H_ANNEE','H_TRIMESTRIEL','D_PERIODE',
                      'H_DPT_MAG','D_VILLE_MAG','H_TYPE_MAG','D_MAGASIN',
                      'D_TYPE_BONBON','F_VENTE_BONBON')
AND    constraint_type IN ('P','R')
ORDER BY table_name, constraint_type;


-- ---------------------------------------------------------------
-- CONTROLE 2 : aucune ligne orpheline (integrite referentielle)
-- Attendu : 0 partout
-- ---------------------------------------------------------------
SELECT 'vente -> magasin'      AS lien, COUNT(*) AS nb_orphelins
FROM   f_vente_bonbon f WHERE NOT EXISTS (SELECT 1 FROM d_magasin m     WHERE m.nom_site = f.nom_site)
UNION ALL
SELECT 'vente -> periode',     COUNT(*)
FROM   f_vente_bonbon f WHERE NOT EXISTS (SELECT 1 FROM d_periode p     WHERE p.mois = f.mois)
UNION ALL
SELECT 'vente -> bonbon',      COUNT(*)
FROM   f_vente_bonbon f WHERE NOT EXISTS (SELECT 1 FROM d_type_bonbon b WHERE b.nom = f.nom)
UNION ALL
SELECT 'periode -> trimestre', COUNT(*)
FROM   d_periode p      WHERE NOT EXISTS (SELECT 1 FROM h_trimestriel t WHERE t.trimestre = p.trimestre)
UNION ALL
SELECT 'trimestre -> annee',   COUNT(*)
FROM   h_trimestriel t  WHERE NOT EXISTS (SELECT 1 FROM h_annee a       WHERE a.annee = t.annee)
UNION ALL
SELECT 'magasin -> ville',     COUNT(*)
FROM   d_magasin m      WHERE NOT EXISTS (SELECT 1 FROM d_ville_mag v   WHERE v.ville = m.ville)
UNION ALL
SELECT 'magasin -> type',      COUNT(*)
FROM   d_magasin m      WHERE NOT EXISTS (SELECT 1 FROM h_type_mag t    WHERE t.libelle = m.libelle)
UNION ALL
SELECT 'ville -> departement', COUNT(*)
FROM   d_ville_mag v    WHERE NOT EXISTS (SELECT 1 FROM h_dpt_mag d     WHERE d.departement = v.departement);


-- ---------------------------------------------------------------
-- CONTROLE 3 : volumes (Oracle vs CSV)
-- ---------------------------------------------------------------
SELECT 'h_annee' AS table_name, COUNT(*) AS nb_oracle, 15 AS nb_csv, '+2015 (correction)' AS remarque FROM h_annee
UNION ALL SELECT 'h_trimestriel',  COUNT(*),   60, '+4 trimestres 2015 (correction)' FROM h_trimestriel
UNION ALL SELECT 'd_periode',      COUNT(*),  192, NULL FROM d_periode
UNION ALL SELECT 'h_dpt_mag',      COUNT(*),    9, NULL FROM h_dpt_mag
UNION ALL SELECT 'd_ville_mag',    COUNT(*),    9, NULL FROM d_ville_mag
UNION ALL SELECT 'h_type_mag',     COUNT(*),    5, NULL FROM h_type_mag
UNION ALL SELECT 'd_magasin',      COUNT(*),   17, '+Bron_H (correction)' FROM d_magasin
UNION ALL SELECT 'd_type_bonbon',  COUNT(*),    9, NULL FROM d_type_bonbon
UNION ALL SELECT 'f_vente_bonbon', COUNT(*), 4970, NULL FROM f_vente_bonbon;


-- ---------------------------------------------------------------
-- CONTROLE 4 : totaux des mesures (Oracle vs CSV)
-- Attendu : 248104344 / 4974571 / 1003339645
-- ---------------------------------------------------------------
SELECT SUM(nombre) AS total_nombre,
       SUM(poids)  AS total_poids,
       SUM(ca)     AS total_ca,
       CASE WHEN SUM(nombre) = 248104344
             AND SUM(poids)  = 4974571
             AND SUM(ca)     = 1003339645
            THEN 'OK' ELSE 'ECART' END AS verdict
FROM f_vente_bonbon;


-- ---------------------------------------------------------------
-- CONTROLE 5 : valeurs suspectes dans les mesures
-- (negatives ou vides -> 0 attendu ; ventes a zero -> 3, pour info)
-- ---------------------------------------------------------------
SELECT SUM(CASE WHEN nombre < 0 OR poids < 0 OR ca < 0 THEN 1 ELSE 0 END)               AS nb_negatifs,
       SUM(CASE WHEN nombre IS NULL OR poids IS NULL OR ca IS NULL THEN 1 ELSE 0 END)  AS nb_vides,
       SUM(CASE WHEN nombre = 0 AND poids = 0 AND ca = 0 THEN 1 ELSE 0 END)            AS nb_ventes_a_zero
FROM f_vente_bonbon;


-- ---------------------------------------------------------------
-- CONTROLE 6 (pour info, utile au Role 4) : magasins sans aucune vente
-- ---------------------------------------------------------------
SELECT m.nom_site, m.ville, m.libelle
FROM   d_magasin m
WHERE  NOT EXISTS (SELECT 1 FROM f_vente_bonbon f WHERE f.nom_site = m.nom_site)
ORDER BY m.nom_site;
