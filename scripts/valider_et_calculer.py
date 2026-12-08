# Valide les tables du modèle en étoile et calcule les KPI du projet.
# Les définitions sont les mêmes que dans les mesures DAX et les vues SQL :
# CA et marge nets, hors lignes retournées.
# Usage : python3 scripts/valider_et_calculer.py [--json]

import argparse
import json
from pathlib import Path

import pandas as pd

DATA_DIR = Path(__file__).resolve().parent.parent / "donnees"

TABLE_FILES = {
    "FaitsVentes": "FaitsVentes.csv",
    "DimDate": "DimDate.csv",
    "DimProduit": "DimProduit.csv",
    "DimClient": "DimClient.csv",
    "DimMagasin": "DimMagasin.csv",
}

PRIMARY_KEYS = {
    "FaitsVentes": "IdLigne",
    "DimDate": "DateId",
    "DimProduit": "ProduitId",
    "DimClient": "ClientId",
    "DimMagasin": "MagasinId",
}

# Clés étrangères de la table de faits vers chaque dimension.
FOREIGN_KEYS = {
    "DateId": "DimDate",
    "ProduitId": "DimProduit",
    "ClientId": "DimClient",
    "MagasinId": "DimMagasin",
}


def load_tables(data_dir=DATA_DIR):
    """Charge les cinq CSV du modèle dans un dictionnaire de DataFrames."""
    tables = {}
    for table_name, filename in TABLE_FILES.items():
        tables[table_name] = pd.read_csv(Path(data_dir) / filename)
    tables["DimDate"]["Date"] = pd.to_datetime(tables["DimDate"]["Date"])
    tables["DimClient"]["DateInscription"] = pd.to_datetime(
        tables["DimClient"]["DateInscription"]
    )
    return tables


def validate_tables(tables):
    """Contrôles qualité du modèle. Retourne la liste des erreurs trouvées."""
    errors = []
    facts = tables["FaitsVentes"]

    # Clés primaires uniques et sans valeur manquante.
    for table_name, key in PRIMARY_KEYS.items():
        column = tables[table_name][key]
        if column.isna().any():
            errors.append(f"{table_name}.{key} contient des valeurs manquantes")
        if column.duplicated().any():
            errors.append(f"{table_name}.{key} contient des doublons")

    # Intégrité référentielle : chaque clé étrangère existe dans sa dimension.
    for foreign_key, dimension in FOREIGN_KEYS.items():
        known_ids = set(tables[dimension][PRIMARY_KEYS[dimension]])
        unknown = set(facts[foreign_key]) - known_ids
        if unknown:
            errors.append(
                f"FaitsVentes.{foreign_key} : {len(unknown)} valeur(s) "
                f"absente(s) de {dimension}"
            )

    # Couverture calendaire : 24 mois continus, de janvier 2024 à décembre 2025.
    dates = tables["DimDate"]["Date"]
    if dates.min() != pd.Timestamp("2024-01-01") or dates.max() != pd.Timestamp("2025-12-31"):
        errors.append("DimDate ne couvre pas du 2024-01-01 au 2025-12-31")
    if dates.nunique() != len(dates):
        errors.append("DimDate contient des dates en double")

    # Cohérence des montants ligne à ligne (tolérance d'arrondi au centime).
    expected_amount = (
        facts["Quantite"] * facts["PrixUnitaireHT"] * (1 - facts["RemisePourcent"] / 100)
    ).round(2)
    if not (expected_amount - facts["MontantHT"]).abs().le(0.01).all():
        errors.append("MontantHT incohérent avec quantité, prix et remise")
    expected_margin = (facts["MontantHT"] - facts["CoutTotalHT"]).round(2)
    if not (expected_margin - facts["MargeHT"]).abs().le(0.01).all():
        errors.append("MargeHT incohérente avec MontantHT - CoutTotalHT")

    # Domaines de valeurs.
    if (facts["Quantite"] <= 0).any():
        errors.append("Quantite doit être strictement positive")
    if not facts["RemisePourcent"].between(0, 100).all():
        errors.append("RemisePourcent hors de l'intervalle 0-100")
    if not facts["Retour"].isin([0, 1]).all():
        errors.append("Retour doit valoir 0 ou 1")

    return errors


def compute_kpis(tables):
    """Calcule les indicateurs de pilotage, définitions alignées sur le DAX."""
    facts = tables["FaitsVentes"]
    sold = facts[facts["Retour"] == 0]

    revenue = float(sold["MontantHT"].sum())
    margin = float(sold["MargeHT"].sum())
    orders = int(sold["NumeroCommande"].nunique())
    active_customers = int(sold["ClientId"].nunique())

    gross_before_discount = float((sold["Quantite"] * sold["PrixUnitaireHT"]).sum())
    discount_amount = float(
        (sold["Quantite"] * sold["PrixUnitaireHT"] * sold["RemisePourcent"] / 100).sum()
    )

    # CA par année via la dimension date, pour l'évolution N-1.
    sold_with_year = sold.merge(
        tables["DimDate"][["DateId", "Annee", "AnneeMois"]], on="DateId", how="left"
    )
    revenue_by_year = sold_with_year.groupby("Annee")["MontantHT"].sum()
    revenue_2024 = float(revenue_by_year.get(2024, 0))
    revenue_2025 = float(revenue_by_year.get(2025, 0))

    monthly_revenue = (
        sold_with_year.groupby("AnneeMois")["MontantHT"].sum().sort_index()
    )

    # CA par catégorie et part dans le total.
    sold_with_category = sold.merge(
        tables["DimProduit"][["ProduitId", "Categorie", "NomProduit"]],
        on="ProduitId",
        how="left",
    )
    revenue_by_category = (
        sold_with_category.groupby("Categorie")["MontantHT"].sum().sort_values(ascending=False)
    )
    category_share = revenue_by_category / revenue * 100

    revenue_by_product = (
        sold_with_category.groupby("NomProduit")["MontantHT"].sum().sort_values(ascending=False)
    )

    # CA par magasin et taux de retour par canal.
    sold_with_store = sold.merge(
        tables["DimMagasin"][["MagasinId", "NomMagasin", "TypeMagasin"]],
        on="MagasinId",
        how="left",
    )
    revenue_by_store = (
        sold_with_store.groupby("NomMagasin")["MontantHT"].sum().sort_values(ascending=False)
    )
    facts_with_channel = facts.merge(
        tables["DimMagasin"][["MagasinId", "TypeMagasin"]], on="MagasinId", how="left"
    )
    return_rate_by_channel = (
        facts_with_channel.groupby("TypeMagasin")["Retour"].mean() * 100
    )

    return {
        "chiffre_affaires_ht": round(revenue, 2),
        "marge_ht": round(margin, 2),
        "taux_marge_pourcent": round(margin / revenue * 100, 2) if revenue else 0,
        "nombre_commandes": orders,
        "nombre_lignes": int(len(sold)),
        "quantite_vendue": int(sold["Quantite"].sum()),
        "panier_moyen": round(revenue / orders, 2) if orders else 0,
        "clients_actifs": active_customers,
        "ca_par_client_actif": round(revenue / active_customers, 2) if active_customers else 0,
        "taux_retour_pourcent": round(float(facts["Retour"].mean()) * 100, 2),
        "taux_remise_moyen_pourcent": round(discount_amount / gross_before_discount * 100, 2)
        if gross_before_discount else 0,
        "ca_2024": round(revenue_2024, 2),
        "ca_2025": round(revenue_2025, 2),
        "evolution_ca_pourcent": round((revenue_2025 - revenue_2024) / revenue_2024 * 100, 2)
        if revenue_2024 else 0,
        "marge_par_commande": round(margin / orders, 2) if orders else 0,
        "ca_mensuel": {month: round(float(value), 2) for month, value in monthly_revenue.items()},
        "ca_par_categorie": {
            category: round(float(value), 2) for category, value in revenue_by_category.items()
        },
        "part_ca_par_categorie_pourcent": {
            category: round(float(value), 2) for category, value in category_share.items()
        },
        "top_produits": {
            product: round(float(value), 2)
            for product, value in revenue_by_product.head(5).items()
        },
        "ca_par_magasin": {
            store: round(float(value), 2) for store, value in revenue_by_store.items()
        },
        "taux_retour_par_canal_pourcent": {
            channel: round(float(value), 2)
            for channel, value in return_rate_by_channel.items()
        },
    }


def format_euros(value):
    return f"{value:,.0f} €".replace(",", " ")


def print_report(kpis):
    print("=== Indicateurs NovaMaison (24 mois, CA net hors retours) ===")
    print(f"Chiffre d'affaires HT : {format_euros(kpis['chiffre_affaires_ht'])}")
    print(f"Marge HT              : {format_euros(kpis['marge_ht'])} "
          f"({kpis['taux_marge_pourcent']} % du CA)")
    print(f"Commandes             : {kpis['nombre_commandes']} "
          f"({kpis['nombre_lignes']} lignes, {kpis['quantite_vendue']} articles)")
    print(f"Panier moyen          : {kpis['panier_moyen']} €")
    print(f"Clients actifs        : {kpis['clients_actifs']} "
          f"({format_euros(kpis['ca_par_client_actif'])} par client)")
    print(f"Taux de retour        : {kpis['taux_retour_pourcent']} % des lignes")
    print(f"Remise moyenne        : {kpis['taux_remise_moyen_pourcent']} %")
    print(f"CA 2024 / 2025        : {format_euros(kpis['ca_2024'])} / "
          f"{format_euros(kpis['ca_2025'])} ({kpis['evolution_ca_pourcent']:+} %)")
    print("\nCA par catégorie :")
    for category, value in kpis["ca_par_categorie"].items():
        share = kpis["part_ca_par_categorie_pourcent"][category]
        print(f"  {category:<16} {format_euros(value):>12}  ({share} %)")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="afficher les KPI en JSON")
    args = parser.parse_args()

    tables = load_tables()
    errors = validate_tables(tables)
    if errors:
        print("Erreurs de validation :")
        for error in errors:
            print(f"  - {error}")
        raise SystemExit(1)
    kpis = compute_kpis(tables)
    if args.json:
        # Sortie JSON propre, sans texte autour, pour pouvoir la piper.
        print(json.dumps(kpis, ensure_ascii=False, indent=2))
    else:
        print("Validation du modèle : aucune erreur "
              f"({len(tables['FaitsVentes'])} lignes de vente, "
              f"{len(tables['DimDate'])} jours, {len(tables['DimClient'])} clients).")
        print_report(kpis)


if __name__ == "__main__":
    main()
