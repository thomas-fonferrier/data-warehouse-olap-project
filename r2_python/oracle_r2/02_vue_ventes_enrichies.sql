-- Vue d'analyse associant les faits Caramba aux enrichissements.
-- Les populations des années 2000-2005 restent NULL par construction.
-- Attention : la population est celle de la commune indiquée dans D_MAGASIN.VILLE.
-- Le CA constant 2014 est exprimé dans l'unité des données de CA d'origine.

CREATE OR REPLACE VIEW M256.V_VENTES_ENRICHIES AS
SELECT
    f.ID_VENTE,
    f.NOM AS PRODUIT,
    f.NOM_SITE,
    m.VILLE,
    f.MOIS,
    s.ANNEE,
    s.NUMERO_MOIS,
    s.NUMERO_TRIMESTRE,
    s.SEMESTRE,
    s.SAISON,
    f.NOMBRE,
    f.POIDS,
    f.CA,
    i.CA_PAR_UNITE,
    i.CA_PAR_POIDS,
    i.POIDS_PAR_UNITE,
    inf.IPC_MOYEN,
    inf.COEFFICIENT_2014,
    f.CA * ref2014.IPC_MOYEN / inf.IPC_MOYEN AS CA_CONSTANT_2014,
    pop.POPULATION AS POPULATION_VILLE
FROM M245.F_VENTE_BONBON f
LEFT JOIN M245.D_MAGASIN m
    ON f.NOM_SITE = m.NOM_SITE
LEFT JOIN M256.E_INDICATEURS_COMMERCIAUX i
    ON f.ID_VENTE = i.ID_VENTE
LEFT JOIN M256.E_SAISONNALITE s
    ON f.MOIS = s.MOIS
LEFT JOIN M256.E_INFLATION_ANNUELLE inf
    ON s.ANNEE = inf.ANNEE
LEFT JOIN M256.E_INFLATION_ANNUELLE ref2014
    ON ref2014.ANNEE = 2014
LEFT JOIN M256.E_POPULATION_HISTORIQUE pop
    ON m.VILLE = pop.VILLE
   AND s.ANNEE = pop.ANNEE;
