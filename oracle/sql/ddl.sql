-- =====================================================================
-- Projet Caramba - Entrepot de donnees (HOLAP / Oracle)
-- Role 1 : Architecte Oracle
-- Script : ddl.sql  -> creation des tables (schema en flocon)
-- Ordre : on cree toujours les tables "parents" avant les "enfants"
-- =====================================================================


-- =========================================
-- DIMENSION TEMPS : annee <- trimestre <- mois
-- =========================================

-- Niveau le plus haut : l'annee
CREATE TABLE h_annee (
    annee      NUMBER(4)          CONSTRAINT pk_h_annee PRIMARY KEY
);

-- Le trimestre appartient a une annee
CREATE TABLE h_trimestriel (
    trimestre  VARCHAR2(10 CHAR)  CONSTRAINT pk_h_trimestriel PRIMARY KEY,
    annee      NUMBER(4)          NOT NULL
               CONSTRAINT fk_trim_annee REFERENCES h_annee(annee)
);

-- Niveau le plus fin : le mois, qui appartient a un trimestre
CREATE TABLE d_periode (
    mois       VARCHAR2(10 CHAR)  CONSTRAINT pk_d_periode PRIMARY KEY,
    trimestre  VARCHAR2(10 CHAR)  NOT NULL
               CONSTRAINT fk_periode_trim REFERENCES h_trimestriel(trimestre)
);


-- =========================================
-- DIMENSION MAGASIN
--   geographie : region <- departement <- ville <- magasin
--   type       : type de magasin <- magasin
-- =========================================

-- Le departement appartient a une region
CREATE TABLE h_dpt_mag (
    departement  VARCHAR2(50 CHAR)  CONSTRAINT pk_h_dpt_mag PRIMARY KEY,
    region       VARCHAR2(50 CHAR)  NOT NULL
);

-- La ville appartient a un departement
CREATE TABLE d_ville_mag (
    ville        VARCHAR2(50 CHAR)  CONSTRAINT pk_d_ville_mag PRIMARY KEY,
    departement  VARCHAR2(50 CHAR)  NOT NULL
                 CONSTRAINT fk_ville_dpt REFERENCES h_dpt_mag(departement)
);

-- Type de magasin, avec sa fourchette de surface
CREATE TABLE h_type_mag (
    libelle      VARCHAR2(30 CHAR)  CONSTRAINT pk_h_type_mag PRIMARY KEY,
    surface_min  NUMBER(6),
    surface_max  NUMBER(6),
    CONSTRAINT ck_type_surface CHECK (surface_min <= surface_max)
);

-- Le magasin (site) : une ville + un type
-- code_postal en texte : un code postal n'est pas un nombre a additionner
CREATE TABLE d_magasin (
    nom_site     VARCHAR2(30 CHAR)   CONSTRAINT pk_d_magasin PRIMARY KEY,
    responsable  VARCHAR2(50 CHAR),
    adresse      VARCHAR2(100 CHAR),
    code_postal  VARCHAR2(5 CHAR),
    ville        VARCHAR2(50 CHAR)   NOT NULL
                 CONSTRAINT fk_magasin_ville REFERENCES d_ville_mag(ville),
    libelle      VARCHAR2(30 CHAR)   NOT NULL
                 CONSTRAINT fk_magasin_type REFERENCES h_type_mag(libelle)
);


-- =========================================
-- DIMENSION PRODUIT
-- =========================================

CREATE TABLE d_type_bonbon (
    nom          VARCHAR2(30 CHAR)  CONSTRAINT pk_d_type_bonbon PRIMARY KEY
);


-- =========================================
-- TABLE DE FAITS : les ventes
--   mesures : nombre, poids, ca
--   3 cles etrangeres vers les 3 dimensions
-- =========================================

CREATE TABLE f_vente_bonbon (
    id_vente     NUMBER(10)         CONSTRAINT pk_f_vente_bonbon PRIMARY KEY,
    nombre       NUMBER(10),
    poids        NUMBER(10),
    ca           NUMBER(12),
    nom          VARCHAR2(30 CHAR)  NOT NULL
                 CONSTRAINT fk_vente_bonbon  REFERENCES d_type_bonbon(nom),
    mois         VARCHAR2(10 CHAR)  NOT NULL
                 CONSTRAINT fk_vente_periode REFERENCES d_periode(mois),
    nom_site     VARCHAR2(30 CHAR)  NOT NULL
                 CONSTRAINT fk_vente_magasin REFERENCES d_magasin(nom_site)
);


-- Verification : les 9 tables doivent apparaitre
SELECT table_name
FROM   user_tables
WHERE  table_name IN ('H_ANNEE','H_TRIMESTRIEL','D_PERIODE',
                      'H_DPT_MAG','D_VILLE_MAG','H_TYPE_MAG','D_MAGASIN',
                      'D_TYPE_BONBON','F_VENTE_BONBON')
ORDER BY table_name;
