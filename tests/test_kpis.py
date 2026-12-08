# Tests sur les KPI : chaque indicateur est recalculé indépendamment,
# en relisant le CSV des ventes ligne à ligne avec le module csv standard.
import csv
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "donnees"


def read_sales_rows():
    with (DATA_DIR / "FaitsVentes.csv").open(encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def test_chiffre_affaires_recalcule(kpis):
    rows = read_sales_rows()
    expected = sum(float(row["MontantHT"]) for row in rows if row["Retour"] == "0")
    assert abs(kpis["chiffre_affaires_ht"] - expected) < 0.01


def test_marge_et_taux_de_marge(kpis):
    rows = read_sales_rows()
    expected_margin = sum(float(row["MargeHT"]) for row in rows if row["Retour"] == "0")
    assert abs(kpis["marge_ht"] - expected_margin) < 0.01
    expected_rate = expected_margin / kpis["chiffre_affaires_ht"] * 100
    assert abs(kpis["taux_marge_pourcent"] - expected_rate) < 0.01


def test_commandes_et_panier_moyen(kpis):
    rows = read_sales_rows()
    orders = {row["NumeroCommande"] for row in rows if row["Retour"] == "0"}
    assert kpis["nombre_commandes"] == len(orders)
    expected_basket = kpis["chiffre_affaires_ht"] / len(orders)
    assert abs(kpis["panier_moyen"] - expected_basket) < 0.01


def test_clients_actifs(kpis):
    rows = read_sales_rows()
    customers = {row["ClientId"] for row in rows if row["Retour"] == "0"}
    assert kpis["clients_actifs"] == len(customers)


def test_taux_de_retour(kpis):
    rows = read_sales_rows()
    returned = sum(1 for row in rows if row["Retour"] == "1")
    expected = returned / len(rows) * 100
    assert abs(kpis["taux_retour_pourcent"] - expected) < 0.01
    # Le canal en ligne retourne davantage que les magasins physiques.
    rates = kpis["taux_retour_par_canal_pourcent"]
    assert rates["En ligne"] > rates["Magasin"]


def test_evolution_annuelle(kpis):
    assert abs(kpis["ca_2024"] + kpis["ca_2025"] - kpis["chiffre_affaires_ht"]) < 0.01
    expected = (kpis["ca_2025"] - kpis["ca_2024"]) / kpis["ca_2024"] * 100
    assert abs(kpis["evolution_ca_pourcent"] - expected) < 0.01


def test_ca_mensuel_24_mois(kpis):
    assert len(kpis["ca_mensuel"]) == 24
    assert abs(sum(kpis["ca_mensuel"].values()) - kpis["chiffre_affaires_ht"]) < 0.05


def test_parts_par_categorie(kpis):
    shares = kpis["part_ca_par_categorie_pourcent"]
    assert abs(sum(shares.values()) - 100) < 0.1
    # La première catégorie du classement est bien la plus grosse part.
    top_category = next(iter(kpis["ca_par_categorie"]))
    assert shares[top_category] == max(shares.values())


def test_ca_par_magasin(kpis):
    assert len(kpis["ca_par_magasin"]) == 9
    assert abs(sum(kpis["ca_par_magasin"].values()) - kpis["chiffre_affaires_ht"]) < 0.05
