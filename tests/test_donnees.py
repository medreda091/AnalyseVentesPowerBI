# Tests sur les données du modèle en étoile : structure, intégrité
# référentielle, couverture calendaire et reproductibilité.
import hashlib
from pathlib import Path

import generer_donnees
from valider_et_calculer import FOREIGN_KEYS, PRIMARY_KEYS, validate_tables

DATA_DIR = Path(__file__).resolve().parent.parent / "donnees"


def test_validation_sans_erreur(tables):
    assert validate_tables(tables) == []


def test_couverture_24_mois(tables):
    dates = tables["DimDate"]
    assert len(dates) == 731  # 2024 bissextile + 2025
    assert dates["AnneeMois"].nunique() == 24
    assert dates["Date"].min().year == 2024
    assert dates["Date"].max().year == 2025


def test_cles_primaires_uniques(tables):
    for table_name, key in PRIMARY_KEYS.items():
        column = tables[table_name][key]
        assert column.is_unique, f"{table_name}.{key} contient des doublons"
        assert column.notna().all()


def test_integrite_referentielle(tables):
    facts = tables["FaitsVentes"]
    for foreign_key, dimension in FOREIGN_KEYS.items():
        known_ids = set(tables[dimension][PRIMARY_KEYS[dimension]])
        assert set(facts[foreign_key]) <= known_ids


def test_montants_coherents(tables):
    facts = tables["FaitsVentes"]
    expected_amount = (
        facts["Quantite"] * facts["PrixUnitaireHT"] * (1 - facts["RemisePourcent"] / 100)
    ).round(2)
    assert (expected_amount - facts["MontantHT"]).abs().max() <= 0.01
    expected_margin = (facts["MontantHT"] - facts["CoutTotalHT"]).round(2)
    assert (expected_margin - facts["MargeHT"]).abs().max() <= 0.01


def test_domaines_de_valeurs(tables):
    facts = tables["FaitsVentes"]
    assert (facts["Quantite"] > 0).all()
    assert facts["RemisePourcent"].between(0, 100).all()
    assert set(facts["Retour"].unique()) <= {0, 1}
    assert set(tables["DimClient"]["Segment"].unique()) == {"Particulier", "Professionnel"}
    assert set(tables["DimMagasin"]["TypeMagasin"].unique()) == {"Magasin", "En ligne"}


def test_dimensions_non_vides(tables):
    assert len(tables["DimProduit"]) == 36
    assert len(tables["DimClient"]) == 650
    assert len(tables["DimMagasin"]) == 9
    assert len(tables["FaitsVentes"]) > 10000


def test_regeneration_deterministe(tmp_path):
    # Régénérer dans un dossier temporaire doit redonner les mêmes fichiers,
    # octet pour octet, que ceux versionnés dans le dépôt.
    generer_donnees.generate(tmp_path)
    filenames = [
        "DimDate.csv", "DimProduit.csv", "DimClient.csv",
        "DimMagasin.csv", "FaitsVentes.csv",
    ]
    for filename in filenames:
        regenerated = hashlib.sha256((tmp_path / filename).read_bytes()).hexdigest()
        versioned = hashlib.sha256((DATA_DIR / filename).read_bytes()).hexdigest()
        assert regenerated == versioned, f"{filename} n'est pas reproductible"
