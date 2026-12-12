-- =====================================================================
-- Projet Caramba - Role 3 (Analyste OLAP / Tableau)
-- Requetes OLAP sur le schema en flocon (Oracle)
-- =====================================================================

-- 0. VERIFICATIONn DES TOTAUX   (attendu : 248104344 / 4974571 / 1003339645)
SELECT SUM(nombre) AS total_nombre,
       SUM(poids)  AS total_poids,
       SUM(ca)     AS total_ca
FROM   f_vente_bonbon;

-- 1. ROLL-UP TEMPS : mois -> trimestre -> annee (avec sous-totaux)
SELECT a.annee,
       t.trimestre,
       p.mois,
       SUM(f.ca) AS ca
FROM   f_vente_bonbon f
JOIN   d_periode     p ON p.mois      = f.mois
JOIN   h_trimestriel t ON t.trimestre = p.trimestre
JOIN   h_annee       a ON a.annee     = t.annee
GROUP BY ROLLUP (a.annee, t.trimestre, p.mois)
ORDER BY a.annee, t.trimestre, p.mois;

-- 2. DRILL-DOWN TEMPS : CA par annee, puis par trimestre d'une annee
SELECT a.annee, SUM(f.ca) AS ca
FROM   f_vente_bonbon f
JOIN   d_periode     p ON p.mois      = f.mois
JOIN   h_trimestriel t ON t.trimestre = p.trimestre
JOIN   h_annee       a ON a.annee     = t.annee
GROUP BY a.annee
ORDER BY a.annee;

SELECT t.trimestre, SUM(f.ca) AS ca
FROM   f_vente_bonbon f
JOIN   d_periode     p ON p.mois      = f.mois
JOIN   h_trimestriel t ON t.trimestre = p.trimestre
WHERE  t.annee = 2012
GROUP BY t.trimestre
ORDER BY t.trimestre;

-- 3. ROLL-UP GEOGRAPHIE : region -> departement -> ville -> site
SELECT d.region,
       d.departement,
       v.ville,
       m.nom_site,
       SUM(f.ca) AS ca
FROM   f_vente_bonbon f
JOIN   d_magasin  m ON m.nom_site    = f.nom_site
JOIN   d_ville_mag v ON v.ville      = m.ville
JOIN   h_dpt_mag  d ON d.departement = v.departement
GROUP BY ROLLUP (d.region, d.departement, v.ville, m.nom_site)
ORDER BY d.region, d.departement, v.ville, m.nom_site;

-- 4. SLICE : une seule annee (2012), CA par type de magasin
SELECT m.libelle, SUM(f.ca) AS ca
FROM   f_vente_bonbon f
JOIN   d_magasin     m ON m.nom_site  = f.nom_site
JOIN   d_periode     p ON p.mois      = f.mois
JOIN   h_trimestriel t ON t.trimestre = p.trimestre
WHERE  t.annee = 2012
GROUP BY m.libelle
ORDER BY ca DESC;

-- 5. DICE : plusieurs conditions (annee 2012, region Hauts-de-France), CA par bonbon
SELECT f.nom AS bonbon, SUM(f.ca) AS ca
FROM   f_vente_bonbon f
JOIN   d_magasin     m ON m.nom_site    = f.nom_site
JOIN   d_ville_mag   v ON v.ville       = m.ville
JOIN   h_dpt_mag     d ON d.departement = v.departement
JOIN   d_periode     p ON p.mois        = f.mois
JOIN   h_trimestriel t ON t.trimestre   = p.trimestre
WHERE  t.annee = 2012
  AND  d.region = 'Hauts-de-France'
GROUP BY f.nom
ORDER BY ca DESC;

-- 6. CROISE : bonbon x region
SELECT d.region, f.nom AS bonbon, SUM(f.ca) AS ca
FROM   f_vente_bonbon f
JOIN   d_magasin   m ON m.nom_site    = f.nom_site
JOIN   d_ville_mag v ON v.ville       = m.ville
JOIN   h_dpt_mag   d ON d.departement = v.departement
GROUP BY d.region, f.nom
ORDER BY d.region, ca DESC;

-- 7. EVOLUTION : CA par annee et type de magasin (feuille de courbes)
SELECT t.annee, m.libelle, SUM(f.ca) AS ca
FROM   f_vente_bonbon f
JOIN   d_magasin     m ON m.nom_site  = f.nom_site
JOIN   d_periode     p ON p.mois      = f.mois
JOIN   h_trimestriel t ON t.trimestre = p.trimestre
GROUP BY t.annee, m.libelle
ORDER BY t.annee, m.libelle;

-- 8. QUALITE : ventes anormales signalees par R1 (Langue de chat, La_pause_bonbon, 2007)
SELECT id_vente, nombre, poids, ca, mois
FROM   f_vente_bonbon
WHERE  nom = 'Langue de chat'
  AND  nom_site = 'La_pause_bonbon'
  AND  ca < 100000
ORDER BY id_vente;
