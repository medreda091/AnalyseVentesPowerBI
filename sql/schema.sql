-- Schéma PostgreSQL du modèle en étoile AnalyseVentesPowerBI.
-- Mêmes tables que les fichiers CSV du dossier donnees, pour pouvoir
-- brancher Power BI sur la base plutôt que sur les fichiers.
-- Import des CSV après création des tables, par exemple :
--   \copy dim_date FROM 'donnees/DimDate.csv' WITH (FORMAT csv, HEADER true)

DROP TABLE IF EXISTS faits_ventes;
DROP TABLE IF EXISTS dim_date;
DROP TABLE IF EXISTS dim_produit;
DROP TABLE IF EXISTS dim_client;
DROP TABLE IF EXISTS dim_magasin;

CREATE TABLE dim_date (
    date_id      INTEGER PRIMARY KEY,
    date         DATE NOT NULL UNIQUE,
    annee        INTEGER NOT NULL,
    trimestre    INTEGER NOT NULL CHECK (trimestre BETWEEN 1 AND 4),
    mois         INTEGER NOT NULL CHECK (mois BETWEEN 1 AND 12),
    nom_mois     TEXT NOT NULL,
    annee_mois   TEXT NOT NULL,
    semaine_iso  INTEGER NOT NULL,
    jour         INTEGER NOT NULL,
    nom_jour     TEXT NOT NULL,
    est_week_end INTEGER NOT NULL CHECK (est_week_end IN (0, 1))
);

CREATE TABLE dim_produit (
    produit_id        INTEGER PRIMARY KEY,
    nom_produit       TEXT NOT NULL,
    categorie         TEXT NOT NULL,
    sous_categorie    TEXT NOT NULL,
    marque            TEXT NOT NULL,
    prix_catalogue_ht NUMERIC(10, 2) NOT NULL CHECK (prix_catalogue_ht >= 0),
    cout_unitaire_ht  NUMERIC(10, 2) NOT NULL CHECK (cout_unitaire_ht >= 0)
);

CREATE TABLE dim_client (
    client_id        INTEGER PRIMARY KEY,
    nom_client       TEXT NOT NULL,
    segment          TEXT NOT NULL CHECK (segment IN ('Particulier', 'Professionnel')),
    ville            TEXT NOT NULL,
    region           TEXT NOT NULL,
    date_inscription DATE NOT NULL
);

CREATE TABLE dim_magasin (
    magasin_id   INTEGER PRIMARY KEY,
    nom_magasin  TEXT NOT NULL,
    ville        TEXT NOT NULL,
    region       TEXT NOT NULL,
    type_magasin TEXT NOT NULL CHECK (type_magasin IN ('Magasin', 'En ligne')),
    surface_m2   INTEGER NOT NULL CHECK (surface_m2 >= 0)
);

CREATE TABLE faits_ventes (
    id_ligne        INTEGER PRIMARY KEY,
    numero_commande INTEGER NOT NULL,
    date_id         INTEGER NOT NULL REFERENCES dim_date (date_id),
    produit_id      INTEGER NOT NULL REFERENCES dim_produit (produit_id),
    client_id       INTEGER NOT NULL REFERENCES dim_client (client_id),
    magasin_id      INTEGER NOT NULL REFERENCES dim_magasin (magasin_id),
    quantite        INTEGER NOT NULL CHECK (quantite > 0),
    prix_unitaire_ht NUMERIC(10, 2) NOT NULL CHECK (prix_unitaire_ht >= 0),
    remise_pourcent INTEGER NOT NULL CHECK (remise_pourcent BETWEEN 0 AND 100),
    montant_ht      NUMERIC(12, 2) NOT NULL,
    cout_total_ht   NUMERIC(12, 2) NOT NULL,
    marge_ht        NUMERIC(12, 2) NOT NULL,
    retour          INTEGER NOT NULL CHECK (retour IN (0, 1))
);

-- Index sur les clés étrangères, utiles dès que la table de faits grossit.
CREATE INDEX idx_faits_date ON faits_ventes (date_id);
CREATE INDEX idx_faits_produit ON faits_ventes (produit_id);
CREATE INDEX idx_faits_client ON faits_ventes (client_id);
CREATE INDEX idx_faits_magasin ON faits_ventes (magasin_id);
CREATE INDEX idx_faits_commande ON faits_ventes (numero_commande);
