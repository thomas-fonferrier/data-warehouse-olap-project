"""Caramba — traitement ETL et contrôle qualité des données.

Périmètre : audit des neuf CSV, enrichissements internes et données externes
(IPC et populations communales). Les fichiers sources sont lus sans modification.
Les résultats sont exportés sous forme de CSV, sans opération sur Oracle.
"""

from pathlib import Path
import pandas as pd

RACINE = Path(__file__).resolve().parent
REPO = RACINE.parent


def _dossier_donnees_caramba():
    """Localise les CSV Caramba (arborescence actuelle ou anciennes)."""
    candidats = (
        REPO / "data" / "caramba",
        RACINE / "data",
        REPO,  # ancien emplacement : CSV à la racine
    )
    for dossier in candidats:
        if (dossier / "f_vente_bonbon.csv").is_file():
            return dossier
    return REPO / "data" / "caramba"


DOSSIER_DONNEES = _dossier_donnees_caramba()
SOURCES_EXTERNES = RACINE / "sources_externes"
SORTIES = RACINE / "sorties"

FICHIERS = (
    "f_vente_bonbon", "d_magasin", "d_type_bonbon", "d_periode",
    "d_ville_mag", "h_dpt_mag", "h_type_mag", "h_trimestriel", "h_annee",
)
MOIS_FR = {
    "janv": 1, "févr": 2, "mars": 3, "avr": 4, "mai": 5,
    "juin": 6, "juil": 7, "août": 8, "sept": 9,
    "oct": 10, "nov": 11, "déc": 12,
}
CODES_COMMUNES = {
    "Bordeaux": "33063", "Lille": "59350", "Lyon": "69123",
    "Marseille": "13055", "Nantes": "44109", "Rennes": "35238",
    "Strasbourg": "67482", "Vannes": "56260",
}
CODES_PARIS = {f"751{i:02d}" for i in range(1, 21)}


def lire_csv(nom):
    """Lit un fichier source en conservant les clés comme chaînes de caractères."""
    chemin = DOSSIER_DONNEES / f"{nom}.csv"
    if not chemin.is_file():
        raise FileNotFoundError(f"Source introuvable : {chemin}")
    return pd.read_csv(
        chemin, sep=";", encoding="utf-8-sig", dtype="string",
        keep_default_na=False,
    )


def export_csv(df, nom):
    """Exporte un résultat sans modifier les sources."""
    SORTIES.mkdir(parents=True, exist_ok=True)
    chemin = SORTIES / nom
    df.to_csv(chemin, sep=";", index=False, encoding="utf-8-sig", na_rep="")
    return chemin


def detecter_references(dfs):
    """Liste les clés naturelles sans référence dans les dimensions d'origine."""
    relations = [
        ("f_vente_bonbon", "nom_site", "d_magasin", "nom_site"),
        ("f_vente_bonbon", "nom", "d_type_bonbon", "nom"),
        ("f_vente_bonbon", "mois", "d_periode", "mois"),
        ("d_magasin", "ville", "d_ville_mag", "ville"),
        ("d_magasin", "libelle", "h_type_mag", "libelle"),
        ("d_ville_mag", "departement", "h_dpt_mag", "departement"),
        ("d_periode", "trimestre", "h_trimestriel", "trimestre"),
        ("h_trimestriel", "annee", "h_annee", "annee"),
    ]
    lignes = []
    for table_source, cle_source, table_ref, cle_ref in relations:
        src = dfs[table_source]
        ref = dfs[table_ref]
        orphelins = src.loc[~src[cle_source].isin(ref[cle_ref]), cle_source]
        for valeur, nb in orphelins.value_counts().items():
            lignes.append({
                "table_source": table_source,
                "colonne_source": cle_source,
                "table_reference": table_ref,
                "colonne_reference": cle_ref,
                "valeur_sans_reference": valeur,
                "nombre_lignes": int(nb),
            })
    return pd.DataFrame(lignes, columns=[
        "table_source", "colonne_source", "table_reference", "colonne_reference",
        "valeur_sans_reference", "nombre_lignes",
    ])


def enrichir_temps(dfs):
    """Calcule les variables calendaires et valide les trimestres de référence."""
    p = dfs["d_periode"][["mois", "trimestre"]].copy()
    morceaux = p["mois"].str.extract(r"^([A-Za-zÀ-ÿ]+)-(\d{2})$")
    if morceaux.isna().any().any():
        raise ValueError("Format de mois non reconnu dans la dimension période")
    p["numero_mois"] = morceaux[0].map(MOIS_FR)
    if p["numero_mois"].isna().any():
        raise ValueError("Abréviation de mois inconnue dans la dimension période")
    p["annee"] = 2000 + morceaux[1].astype(int)
    p["numero_trimestre"] = (p["numero_mois"].astype(int) - 1) // 3 + 1
    p["semestre"] = p["numero_mois"].map(lambda m: "S1" if m <= 6 else "S2")
    p["saison"] = p["numero_mois"].map(
        lambda m: "hiver" if m in (12, 1, 2)
        else "printemps" if m in (3, 4, 5)
        else "ete" if m in (6, 7, 8) else "automne"
    )
    attendu = p.apply(
        lambda r: f"{r['numero_trimestre']}_t_{int(r['annee']) % 100:02d}",
        axis=1,
    )
    if not (attendu == p["trimestre"]).all():
        raise ValueError("Le trimestre associé à un mois est incohérent")
    if p["mois"].duplicated().any():
        raise ValueError("La dimension période contient des clés dupliquées")
    return p[[
        "mois", "trimestre", "annee", "numero_mois",
        "numero_trimestre", "semestre", "saison",
    ]]


def enrichir_magasins(dfs):
    """Joint les niveaux de la hiérarchie des magasins d'origine."""
    mag = dfs["d_magasin"][["nom_site", "ville", "libelle"]].copy()
    mag = mag.merge(dfs["d_ville_mag"], on="ville", how="left", validate="many_to_one")
    mag = mag.merge(dfs["h_dpt_mag"], on="departement", how="left", validate="many_to_one")
    mag = mag.merge(dfs["h_type_mag"], on="libelle", how="left", validate="many_to_one")
    if mag[["departement", "region", "surface_min", "surface_max"]].isna().any().any():
        raise ValueError("La hiérarchie des magasins est incomplète")
    return mag.rename(columns={
        "libelle": "type_magasin",
        "surface_min": "surface_min_du_type",
        "surface_max": "surface_max_du_type",
    })


def verifier_mesures(dfs):
    """Contrôle les mesures et les convertit en type numérique."""
    ventes = dfs["f_vente_bonbon"].copy()
    for col in ("nombre", "poids", "CA"):
        ventes[col] = pd.to_numeric(ventes[col], errors="coerce")
    if ventes[["nombre", "poids", "CA"]].isna().any().any():
        raise ValueError("Mesures de ventes manquantes ou non numériques")
    if (ventes[["nombre", "poids", "CA"]] < 0).any().any():
        raise ValueError("Mesures de ventes négatives")
    if ventes["id_vente"].duplicated().any():
        raise ValueError("L'identifiant de vente n'est pas unique")
    return ventes


def enrichir_ventes(dfs):
    """Produit les ratios historiques et le contrôle des lignes entièrement nulles."""
    ventes = verifier_mesures(dfs)
    v = ventes[["id_vente"]].copy()
    for nom_ratio, numerateur, denominateur in [
        ("ca_par_bonbon", "CA", "nombre"),
        ("ca_par_unite_poids", "CA", "poids"),
        ("poids_par_bonbon", "poids", "nombre"),
    ]:
        ratio = ventes[numerateur] / ventes[denominateur].replace(0, float("nan"))
        v[nom_ratio] = ratio.map(lambda x: "" if pd.isna(x) else f"{x:.6f}")
    zeros = ventes[["nombre", "poids", "CA"]].eq(0).all(axis=1)
    v["controle_vente"] = zeros.map({True: "ligne_zero", False: "ok"})
    return v


def enrichir_saisonnalite(periode_enrichie):
    """Restitue les variables calendaires selon la convention du notebook."""
    p = periode_enrichie.copy()
    p["semestre"] = p["numero_mois"].map(lambda m: 1 if m <= 6 else 2)
    p["saison"] = p["saison"].map({
        "hiver": "Hiver", "printemps": "Printemps",
        "ete": "Été", "automne": "Automne",
    })
    p["trimestre_calcule"] = p.apply(
        lambda r: f"{r['numero_trimestre']}_t_{int(r['annee']) % 100:02d}",
        axis=1,
    )
    return p[[
        "mois", "trimestre", "numero_mois", "annee",
        "numero_trimestre", "semestre", "saison", "trimestre_calcule",
    ]]


def enrichir_indicateurs_commerciaux(ventes_enrichies):
    """Restitue les indicateurs commerciaux arrondis à six décimales."""
    correspondances = {
        "ca_par_bonbon": "CA_par_unite",
        "ca_par_unite_poids": "CA_par_poids",
        "poids_par_bonbon": "poids_par_unite",
    }
    v = ventes_enrichies[["id_vente", *correspondances]].rename(
        columns=correspondances
    ).copy()
    for col in correspondances.values():
        v[col] = pd.to_numeric(v[col].replace("", pd.NA), errors="coerce")
    return v


def enrichir_inflation():
    """Agrège l'IPC mensuel de 2000 à 2014 et calcule les coefficients 2014."""
    chemin = SOURCES_EXTERNES / "indice-prix-consommation.csv"
    if not chemin.is_file():
        raise FileNotFoundError(f"Source IPC introuvable : {chemin}")
    ipc = pd.read_csv(chemin, encoding="utf-8-sig")
    if not {"date", "ipc"}.issubset(ipc.columns):
        raise ValueError("La source IPC doit contenir les colonnes date et ipc")
    ipc["date"] = pd.to_datetime(ipc["date"], errors="coerce")
    ipc["ipc"] = pd.to_numeric(ipc["ipc"], errors="coerce")
    ipc = ipc.loc[ipc["date"].dt.year.between(2000, 2014)].copy()
    if ipc[["date", "ipc"]].isna().any().any() or (ipc["ipc"] <= 0).any():
        raise ValueError("Dates ou indices IPC invalides pour 2000–2014")
    if ipc["date"].dt.to_period("M").duplicated().any():
        raise ValueError("Plusieurs observations IPC pour un même mois")
    ipc["annee"] = ipc["date"].dt.year
    annuel = ipc.groupby("annee", as_index=False).agg(
        ipc_moyen=("ipc", "mean"), nb_mois=("ipc", "size")
    )
    if set(annuel["annee"]) != set(range(2000, 2015)):
        raise ValueError("La source IPC ne couvre pas toutes les années 2000–2014")
    if not annuel["nb_mois"].eq(12).all():
        raise ValueError("La source IPC ne contient pas douze mois par année")
    annuel["ipc_moyen"] = annuel["ipc_moyen"].round(3)
    indice_2014 = annuel.loc[annuel["annee"].eq(2014), "ipc_moyen"].iloc[0]
    annuel["coefficient_2014"] = (indice_2014 / annuel["ipc_moyen"]).round(6)
    return annuel[["annee", "ipc_moyen", "coefficient_2014"]]


def enrichir_population():
    """Extrait les populations communales 2006–2014, Paris inclus."""
    chemin = SOURCES_EXTERNES / "fichier_pop_reference_6823.xlsx"
    if not chemin.is_file():
        raise FileNotFoundError(f"Source démographique introuvable : {chemin}")
    resultats = []
    with pd.ExcelFile(chemin) as classeur:
        for annee in range(2006, 2015):
            if str(annee) not in classeur.sheet_names:
                raise ValueError(f"Feuille Insee {annee} absente")
            communes = classeur.parse(
                sheet_name=str(annee), skiprows=8, usecols="A:C",
                header=None, names=["code_commune", "commune", "population"],
                dtype={"code_commune": "string"},
            )
            communes["code_commune"] = communes["code_commune"].str.zfill(5)
            communes["population"] = pd.to_numeric(
                communes["population"], errors="coerce"
            )
            for ville, code in CODES_COMMUNES.items():
                valeurs = communes.loc[
                    communes["code_commune"].eq(code), "population"
                ]
                if len(valeurs) != 1 or valeurs.isna().any():
                    raise ValueError(f"Population communale ambiguë : {ville}, {annee}")
                resultats.append({
                    "annee": annee, "ville": ville,
                    "population": int(valeurs.iloc[0]),
                })
            paris = communes.loc[
                communes["code_commune"].isin(CODES_PARIS), "population"
            ]
            if len(paris) != 20 or paris.isna().any():
                raise ValueError(f"Population de Paris incomplète : {annee}")
            resultats.append({
                "annee": annee, "ville": "Paris",
                "population": int(paris.sum()),
            })
    resultats = pd.DataFrame(resultats).sort_values(
        ["annee", "ville"]
    ).reset_index(drop=True)
    if len(resultats) != 81 or resultats[["annee", "ville"]].duplicated().any():
        raise ValueError("La table démographique n'a pas le grain attendu")
    return resultats


def bilan_inflation_annuel(dfs, periodes, inflation):
    """Compare les CA annuels nominaux et corrigés de l'IPC (référence 2014)."""
    ventes = verifier_mesures(dfs)
    table = ventes[["id_vente", "mois", "CA"]].merge(
        periodes[["mois", "annee"]], on="mois", how="left", validate="many_to_one"
    )
    if table["annee"].isna().any():
        raise ValueError("Des ventes ne correspondent pas aux mois de référence")
    bilan = table.groupby("annee", as_index=False).agg(
        nombre_ventes=("id_vente", "count"), CA_total=("CA", "sum")
    )
    bilan = bilan.merge(
        inflation[["annee", "ipc_moyen"]], on="annee",
        how="left", validate="one_to_one",
    )
    if bilan["ipc_moyen"].isna().any():
        raise ValueError("Indice IPC absent pour une année de ventes")
    indice_2014 = inflation.loc[
        inflation["annee"].eq(2014), "ipc_moyen"
    ].iloc[0]
    bilan["CA_constant_2014"] = (
        bilan["CA_total"] * indice_2014 / bilan["ipc_moyen"]
    ).round(2)
    if bilan["nombre_ventes"].sum() != len(ventes):
        raise ValueError("Écart de volumétrie dans l'agrégation annuelle")
    if bilan["CA_total"].sum() != ventes["CA"].sum():
        raise ValueError("Écart de CA dans l'agrégation annuelle")
    return bilan


def creer_rapport(dfs, references, sorties, bilan):
    """Rédige un bilan technique fondé sur les contrôles effectivement exécutés."""
    faits = verifier_mesures(dfs)
    zeros = int(faits[["nombre", "poids", "CA"]].eq(0).all(axis=1).sum())
    lignes = [
        "# Contrôle qualité et enrichissement — Entrepôt Caramba",
        "",
        "## Périmètre des données",
        "",
        "Les neuf fichiers CSV du modèle initial sont analysés sans modification. ",
        "Les transformations sont reproductibles depuis les CSV Caramba du dépôt commun et les sources de `sources_externes/`.",
        "",
        "| Source | Nombre de lignes |",
        "|---|---:|",
    ]
    lignes += [f"| `{nom}.csv` | {len(dfs[nom])} |" for nom in FICHIERS]
    lignes += [
        "", "## Contrôles de qualité", "",
        f"- Ventes étudiées : **{len(faits):,}**.".replace(",", " "),
        f"- Identifiants de vente dupliqués : **{faits['id_vente'].duplicated().sum()}**.",
        f"- Mesures manquantes ou non numériques : **{faits[['nombre','poids','CA']].isna().sum().sum()}**.",
        f"- Ventes dont les trois mesures sont nulles : **{zeros}**.",
        f"- Chiffre d'affaires agrégé (unité d'origine) : **{faits['CA'].sum():,.0f}**.".replace(",", " "),
        "", "### Intégrité référentielle des CSV sources", "",
        "| Table source | Clé sans correspondance | Dimension de référence | Lignes concernées |",
        "|---|---|---|---:|",
    ]
    if references.empty:
        lignes.append("| Aucune anomalie | — | — | 0 |")
    else:
        for r in references.itertuples(index=False):
            lignes.append(
                f"| `{r.table_source}` | `{r.valeur_sans_reference}` | "
                f"`{r.table_reference}` | {r.nombre_lignes} |"
            )
    lignes += [
        "", "Les écarts ci-dessus correspondent aux CSV initiaux ; ils ne décrivent pas nécessairement l'état du chargement Oracle, qui peut intégrer des corrections documentées séparément.",
        "", "## Sorties du pipeline", "",
        "| Fichier | Lignes | Contenu |",
        "|---|---:|---|",
    ]
    descriptions = {
        "e_periode_enrichi.csv": "Variables de calendrier dérivées",
        "e_magasin_enrichi.csv": "Hiérarchie magasin et surfaces du type de magasin",
        "e_vente_indicateurs.csv": "Ratios historiques et contrôle des ventes nulles",
        "e_saisonnalite.csv": "Mois, trimestre, semestre et saison météorologique",
        "e_indicateurs_commerciaux.csv": "Ratios commerciaux par vente",
        "e_inflation_annuelle.csv": "IPC moyen annuel et coefficient vers 2014",
        "e_population_historique.csv": "Population communale des neuf villes, 2006–2014",
        "bilan_annuel_inflation.csv": "CA annuel observé et corrigé de l'IPC",
    }
    for nom, df in sorties.items():
        lignes.append(f"| `{nom}` | {len(df)} | {descriptions.get(nom, 'Résultat dérivé')} |")
    lignes += [
        "", "## Origine et méthode des enrichissements", "",
        "**Variables internes.** Les données calendaires sont calculées depuis le code mois. Les ratios commerciaux sont obtenus par division des mesures de chaque vente. Les divisions par zéro produisent une valeur manquante, sans suppression de vente.",
        "",
        "**Indice des prix à la consommation.** Source de travail : `indice-prix-consommation.csv` (série mensuelle d'IPC attribuée à l'Insee, fichier redistribué). Pour chaque année 2000–2014, l'indice annuel est la moyenne des douze indices mensuels. Le CA en valeur constante de 2014 est calculé par `CA_annee × IPC_moyen_2014 / IPC_moyen_annee`.",
        "",
        "**Démographie.** Source : Insee, `fichier_pop_reference_6823.xlsx`. Les populations municipales communales sont extraites pour les millésimes 2006–2014. Les vingt arrondissements sont additionnés pour Paris ; les autres villes correspondent à leurs communes identifiées par code INSEE.",
        "", "## Précautions d'interprétation", "",
        "- Les populations 2000–2005 ne sont pas renseignées : aucune interpolation n'a été effectuée.",
        "- La population correspond à la commune enregistrée dans la dimension géographique, non à l'aire urbaine. Le regroupement des sites de Bron sous « Lyon » relève des données géographiques du jeu source et ne doit pas être interprété comme une population de Bron.",
        "- L'IPC général sert de déflateur indicatif ; il ne décrit pas l'évolution des prix propres aux confiseries.",
        "- La devise du CA et l'unité de poids ne sont pas établies par les CSV ; elles ne sont donc pas présumées.",
        "- Pour calculer un indicateur commercial agrégé, diviser les sommes des mesures plutôt que moyenner les ratios de ventes.",
        "- Les bornes de surfaces sont celles de la catégorie de magasin, non des surfaces observées par magasin.",
        "- Le pipeline ne charge pas automatiquement Oracle. Les tables et la vue d'analyse intégrées dans M256 ainsi que leurs contrôles sont documentés dans oracle_r2/.",
    ]
    SORTIES.mkdir(parents=True, exist_ok=True)
    (SORTIES / "rapport_qualite.md").write_text(
        "\n".join(lignes) + "\n", encoding="utf-8"
    )


def audit_et_enrichir():
    """Exécute le pipeline et renvoie sources, audit référentiel et tables créées."""
    dfs = {nom: lire_csv(nom) for nom in FICHIERS}
    references = detecter_references(dfs)
    periodes = enrichir_temps(dfs)
    magasins = enrichir_magasins(dfs)
    ventes = enrichir_ventes(dfs)
    inflation = enrichir_inflation()
    population = enrichir_population()
    bilan = bilan_inflation_annuel(dfs, periodes, inflation)

    sorties = {
        "e_periode_enrichi.csv": periodes,
        "e_magasin_enrichi.csv": magasins,
        "e_vente_indicateurs.csv": ventes,
        "e_saisonnalite.csv": enrichir_saisonnalite(periodes),
        "e_indicateurs_commerciaux.csv": enrichir_indicateurs_commerciaux(ventes),
        "e_inflation_annuelle.csv": inflation,
        "e_population_historique.csv": population,
        "bilan_annuel_inflation.csv": bilan,
    }
    export_csv(references, "audit_cles_sans_reference.csv")
    for nom, donnees in sorties.items():
        export_csv(donnees, nom)
    creer_rapport(dfs, references, sorties, bilan)
    print("Caramba — Audit et enrichissements")
    print(f"Ventes analysées : {len(dfs['f_vente_bonbon'])}")
    print(f"Références sans correspondance : {len(references)} valeurs distinctes")
    for nom, table in sorties.items():
        print(f"{nom} : {len(table)} lignes")
    print("Rapport : sorties/rapport_qualite.md")
    return dfs, references, sorties


if __name__ == "__main__":
    audit_et_enrichir()
