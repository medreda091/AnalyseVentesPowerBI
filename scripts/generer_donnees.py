# Génère les données fictives du projet : un modèle en étoile sur 24 mois
# (janvier 2024 à décembre 2025) pour l'enseigne fictive NovaMaison.
# La génération est déterministe : même graine, mêmes fichiers CSV.

import calendar
import csv
import random
from datetime import date, timedelta
from pathlib import Path

SEED = 42
START_DATE = date(2024, 1, 1)
END_DATE = date(2025, 12, 31)
DATA_DIR = Path(__file__).resolve().parent.parent / "donnees"

MONTH_NAMES = [
    "janvier", "février", "mars", "avril", "mai", "juin",
    "juillet", "août", "septembre", "octobre", "novembre", "décembre",
]
DAY_NAMES = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]

# Saisonnalité mensuelle : creux en février, pics aux soldes et avant Noël.
MONTH_WEIGHTS = {
    1: 1.05, 2: 0.82, 3: 0.95, 4: 1.00, 5: 1.02, 6: 1.08,
    7: 1.10, 8: 0.90, 9: 1.06, 10: 1.04, 11: 1.18, 12: 1.32,
}

# Catalogue : (nom, catégorie, sous-catégorie, marque, prix HT, part du coût, popularité)
PRODUCTS = [
    ("Canapé 3 places tissu", "Mobilier", "Salon", "NovaMaison", 749.00, 0.62, 6),
    ("Table à manger chêne", "Mobilier", "Salle à manger", "Atelier Bois", 549.00, 0.60, 4),
    ("Chaise scandinave", "Mobilier", "Salle à manger", "Atelier Bois", 119.00, 0.58, 8),
    ("Lit double 160x200", "Mobilier", "Chambre", "NovaMaison", 629.00, 0.64, 4),
    ("Armoire 2 portes", "Mobilier", "Chambre", "NovaMaison", 459.00, 0.63, 3),
    ("Bureau compact", "Mobilier", "Bureau", "Atelier Bois", 249.00, 0.57, 5),
    ("Bibliothèque 5 étagères", "Mobilier", "Salon", "Atelier Bois", 329.00, 0.59, 3),
    ("Réfrigérateur combiné", "Électroménager", "Froid", "FroidPlus", 899.00, 0.74, 4),
    ("Lave-linge 9 kg", "Électroménager", "Lavage", "FroidPlus", 649.00, 0.72, 4),
    ("Four encastrable", "Électroménager", "Cuisson", "CuisinePro", 579.00, 0.70, 3),
    ("Plaque induction", "Électroménager", "Cuisson", "CuisinePro", 429.00, 0.69, 3),
    ("Aspirateur robot", "Électroménager", "Entretien", "MaisonTech", 399.00, 0.66, 6),
    ("Machine à café expresso", "Cuisine", "Petit électroménager", "CuisinePro", 279.00, 0.61, 7),
    ("Robot cuiseur", "Cuisine", "Petit électroménager", "CuisinePro", 449.00, 0.63, 5),
    ("Set de casseroles inox", "Cuisine", "Ustensiles", "NovaMaison", 149.00, 0.52, 7),
    ("Service de table 24 pièces", "Cuisine", "Arts de la table", "NovaMaison", 89.00, 0.50, 6),
    ("Couteaux de chef x3", "Cuisine", "Ustensiles", "Atelier Bois", 119.00, 0.54, 5),
    ("Lampe de salon arc", "Éclairage", "Lampadaires", "Lumière&Co", 189.00, 0.55, 4),
    ("Suspension métal noir", "Éclairage", "Suspensions", "Lumière&Co", 129.00, 0.53, 5),
    ("Lampe de bureau LED", "Éclairage", "Lampes de bureau", "MaisonTech", 59.00, 0.51, 8),
    ("Guirlande lumineuse 10 m", "Éclairage", "Décoration lumineuse", "Lumière&Co", 39.00, 0.48, 6),
    ("Tapis berbère 160x230", "Décoration", "Tapis", "NovaMaison", 229.00, 0.56, 4),
    ("Miroir rond doré", "Décoration", "Miroirs", "Lumière&Co", 99.00, 0.52, 5),
    ("Coussins déco x2", "Décoration", "Textile", "NovaMaison", 45.00, 0.47, 9),
    ("Plaid coton bio", "Décoration", "Textile", "NovaMaison", 55.00, 0.49, 8),
    ("Vase céramique", "Décoration", "Objets déco", "Atelier Bois", 35.00, 0.46, 7),
    ("Salon de jardin 4 places", "Jardin", "Mobilier extérieur", "NovaMaison", 699.00, 0.65, 3),
    ("Parasol déporté 3 m", "Jardin", "Mobilier extérieur", "NovaMaison", 249.00, 0.60, 3),
    ("Tondeuse électrique", "Jardin", "Entretien", "MaisonTech", 329.00, 0.68, 3),
    ("Kit outils jardin", "Jardin", "Outils", "Atelier Bois", 79.00, 0.50, 6),
    ("Pot de fleurs XL", "Jardin", "Pots et plantes", "NovaMaison", 49.00, 0.48, 6),
    ("Matelas mémoire de forme", "Mobilier", "Chambre", "NovaMaison", 549.00, 0.61, 4),
    ("Dressing modulaire", "Mobilier", "Rangement", "Atelier Bois", 799.00, 0.66, 2),
    ("Climatiseur mobile", "Électroménager", "Confort", "FroidPlus", 499.00, 0.71, 3),
    ("Purificateur d'air", "Électroménager", "Confort", "MaisonTech", 229.00, 0.64, 4),
    ("Bouilloire inox", "Cuisine", "Petit électroménager", "CuisinePro", 49.00, 0.52, 8),
]

STORES = [
    (1, "NovaMaison Lyon Part-Dieu", "Lyon", "Auvergne-Rhône-Alpes", "Magasin", 2400),
    (2, "NovaMaison Paris Italie", "Paris", "Île-de-France", "Magasin", 3100),
    (3, "NovaMaison Nantes Atlantis", "Nantes", "Pays de la Loire", "Magasin", 1900),
    (4, "NovaMaison Bordeaux Lac", "Bordeaux", "Nouvelle-Aquitaine", "Magasin", 2100),
    (5, "NovaMaison Lille Europe", "Lille", "Hauts-de-France", "Magasin", 1800),
    (6, "NovaMaison Marseille Grand Littoral", "Marseille", "Provence-Alpes-Côte d'Azur", "Magasin", 2200),
    (7, "NovaMaison Toulouse Blagnac", "Toulouse", "Occitanie", "Magasin", 2000),
    (8, "NovaMaison Strasbourg Hautepierre", "Strasbourg", "Grand Est", "Magasin", 1600),
    (9, "NovaMaison en ligne", "En ligne", "France entière", "En ligne", 0),
]
# Poids de tirage des magasins, le canal en ligne progresse en 2025.
STORE_WEIGHTS_2024 = [16, 20, 10, 11, 9, 11, 10, 8, 18]
STORE_WEIGHTS_2025 = [15, 19, 9, 10, 8, 10, 9, 7, 26]

CITIES = [
    ("Lyon", "Auvergne-Rhône-Alpes"), ("Paris", "Île-de-France"),
    ("Nantes", "Pays de la Loire"), ("Bordeaux", "Nouvelle-Aquitaine"),
    ("Lille", "Hauts-de-France"), ("Marseille", "Provence-Alpes-Côte d'Azur"),
    ("Toulouse", "Occitanie"), ("Strasbourg", "Grand Est"),
    ("Grenoble", "Auvergne-Rhône-Alpes"), ("Rennes", "Bretagne"),
    ("Montpellier", "Occitanie"), ("Nice", "Provence-Alpes-Côte d'Azur"),
]
FIRST_NAMES = [
    "Emma", "Lucas", "Jade", "Louis", "Chloé", "Hugo", "Léa", "Nathan",
    "Manon", "Théo", "Camille", "Raphaël", "Sarah", "Antoine", "Inès",
    "Maxime", "Julie", "Thomas", "Marie", "Alexandre", "Sophie", "Karim",
    "Nadia", "Pierre", "Élise", "Mehdi", "Claire", "Yanis", "Laura", "Hugo",
]
LAST_NAMES = [
    "Martin", "Bernard", "Dubois", "Thomas", "Robert", "Richard", "Petit",
    "Durand", "Leroy", "Moreau", "Simon", "Laurent", "Lefebvre", "Michel",
    "Garcia", "David", "Bertrand", "Roux", "Vincent", "Fournier", "Morel",
    "Girard", "Andre", "Mercier", "Blanc", "Guerin", "Boyer", "Garnier",
    "Chevalier", "Faure",
]


def build_dim_date():
    """Une ligne par jour sur les 24 mois, avec les attributs calendaires."""
    rows = []
    current = START_DATE
    while current <= END_DATE:
        rows.append({
            "DateId": int(current.strftime("%Y%m%d")),
            "Date": current.isoformat(),
            "Annee": current.year,
            "Trimestre": (current.month - 1) // 3 + 1,
            "Mois": current.month,
            "NomMois": MONTH_NAMES[current.month - 1],
            "AnneeMois": current.strftime("%Y-%m"),
            "SemaineISO": current.isocalendar()[1],
            "Jour": current.day,
            "NomJour": DAY_NAMES[current.weekday()],
            "EstWeekEnd": 1 if current.weekday() >= 5 else 0,
        })
        current += timedelta(days=1)
    return rows


def build_dim_product():
    rows = []
    for index, (name, category, subcategory, brand, price, cost_ratio, _pop) in enumerate(PRODUCTS, start=1):
        rows.append({
            "ProduitId": index,
            "NomProduit": name,
            "Categorie": category,
            "SousCategorie": subcategory,
            "Marque": brand,
            "PrixCatalogueHT": f"{price:.2f}",
            "CoutUnitaireHT": f"{round(price * cost_ratio, 2):.2f}",
        })
    return rows


def build_dim_customer(rng, count=650):
    rows = []
    for client_id in range(1, count + 1):
        city, region = CITIES[rng.randrange(len(CITIES))]
        segment = "Professionnel" if rng.random() < 0.14 else "Particulier"
        # Inscriptions étalées entre 2021 et fin 2025.
        signup = date(2021, 1, 1) + timedelta(days=rng.randrange(0, 1826))
        rows.append({
            "ClientId": client_id,
            "NomClient": f"{rng.choice(FIRST_NAMES)} {rng.choice(LAST_NAMES)}",
            "Segment": segment,
            "Ville": city,
            "Region": region,
            "DateInscription": signup.isoformat(),
        })
    return rows


def build_dim_store():
    return [
        {
            "MagasinId": store_id,
            "NomMagasin": name,
            "Ville": city,
            "Region": region,
            "TypeMagasin": store_type,
            "SurfaceM2": surface,
        }
        for store_id, name, city, region, store_type, surface in STORES
    ]


def build_fact_sales(rng, customers):
    """Commandes mois par mois : saisonnalité, croissance 2025, remises, retours."""
    product_ids = list(range(1, len(PRODUCTS) + 1))
    product_weights = [product[6] for product in PRODUCTS]
    customer_ids = [customer["ClientId"] for customer in customers]
    professional_ids = {c["ClientId"] for c in customers if c["Segment"] == "Professionnel"}

    rows = []
    line_id = 1
    order_number = 100000
    for year in (2024, 2025):
        for month in range(1, 13):
            # Base de 320 commandes par mois, +9 % en 2025, pondérée par la saison.
            base_orders = 320 * MONTH_WEIGHTS[month] * (1.09 if year == 2025 else 1.0)
            order_count = int(base_orders * rng.uniform(0.96, 1.04))
            days_in_month = calendar.monthrange(year, month)[1]
            store_weights = STORE_WEIGHTS_2025 if year == 2025 else STORE_WEIGHTS_2024

            for _ in range(order_count):
                order_number += 1
                day = rng.randint(1, days_in_month)
                order_date = date(year, month, day)
                # Le week-end concentre un peu plus de commandes en magasin.
                if order_date.weekday() < 5 and rng.random() < 0.18:
                    order_date += timedelta(days=(5 - order_date.weekday()))
                    if order_date.month != month:
                        order_date = date(year, month, day)
                client_id = rng.choice(customer_ids)
                store_id = rng.choices([s[0] for s in STORES], weights=store_weights)[0]
                is_online = store_id == 9
                line_count = rng.choices([1, 2, 3, 4], weights=[52, 30, 13, 5])[0]

                for product_id in rng.choices(product_ids, weights=product_weights, k=line_count):
                    _name, _cat, _sub, _brand, price, cost_ratio, _pop = PRODUCTS[product_id - 1]
                    if client_id in professional_ids:
                        quantity = rng.choices([1, 2, 3, 5, 8], weights=[40, 30, 16, 9, 5])[0]
                    else:
                        quantity = rng.choices([1, 2, 3], weights=[78, 17, 5])[0]
                    # Remises plus fréquentes pendant les soldes et le Black Friday.
                    promo_month = month in (1, 7, 11, 12)
                    discount = rng.choices(
                        [0, 5, 10, 15, 20, 30],
                        weights=[45, 15, 18, 10, 8, 4] if promo_month else [68, 12, 10, 6, 3, 1],
                    )[0]
                    unit_cost = round(price * cost_ratio, 2)
                    amount = round(quantity * price * (1 - discount / 100), 2)
                    total_cost = round(quantity * unit_cost, 2)
                    # Retours plus fréquents en ligne et en janvier.
                    return_probability = 0.09 if is_online else 0.035
                    if month == 1:
                        return_probability += 0.03
                    is_return = 1 if rng.random() < return_probability else 0

                    rows.append({
                        "IdLigne": line_id,
                        "NumeroCommande": order_number,
                        "DateId": int(order_date.strftime("%Y%m%d")),
                        "ProduitId": product_id,
                        "ClientId": client_id,
                        "MagasinId": store_id,
                        "Quantite": quantity,
                        "PrixUnitaireHT": f"{price:.2f}",
                        "RemisePourcent": discount,
                        "MontantHT": f"{amount:.2f}",
                        "CoutTotalHT": f"{total_cost:.2f}",
                        "MargeHT": f"{round(amount - total_cost, 2):.2f}",
                        "Retour": is_return,
                    })
                    line_id += 1
    return rows


def write_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def generate(data_dir=DATA_DIR):
    rng = random.Random(SEED)
    customers = build_dim_customer(rng)
    tables = {
        "DimDate.csv": build_dim_date(),
        "DimProduit.csv": build_dim_product(),
        "DimClient.csv": customers,
        "DimMagasin.csv": build_dim_store(),
        "FaitsVentes.csv": build_fact_sales(rng, customers),
    }
    data_dir.mkdir(parents=True, exist_ok=True)
    for filename, rows in tables.items():
        write_csv(data_dir / filename, rows)
        print(f"{filename} : {len(rows)} lignes")
    return tables


if __name__ == "__main__":
    generate()
