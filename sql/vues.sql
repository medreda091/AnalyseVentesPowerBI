-- Vues d'analyse PostgreSQL, avec les mêmes définitions que les mesures DAX :
-- CA et marge nets, c'est-à-dire hors lignes retournées (retour = 1).

-- Évolution mensuelle du CA, de la marge et du panier moyen.
CREATE OR REPLACE VIEW vue_ca_mensuel AS
SELECT
    d.annee_mois,
    d.annee,
    d.mois,
    SUM(f.montant_ht) AS chiffre_affaires_ht,
    SUM(f.marge_ht) AS marge_ht,
    ROUND(100.0 * SUM(f.marge_ht) / NULLIF(SUM(f.montant_ht), 0), 2) AS taux_marge_pourcent,
    COUNT(DISTINCT f.numero_commande) AS nombre_commandes,
    ROUND(SUM(f.montant_ht) / NULLIF(COUNT(DISTINCT f.numero_commande), 0), 2) AS panier_moyen
FROM faits_ventes f
JOIN dim_date d ON d.date_id = f.date_id
WHERE f.retour = 0
GROUP BY d.annee_mois, d.annee, d.mois
ORDER BY d.annee_mois;

-- CA par catégorie avec sa part dans le total (fonction fenêtre).
CREATE OR REPLACE VIEW vue_ca_categorie AS
SELECT
    p.categorie,
    SUM(f.montant_ht) AS chiffre_affaires_ht,
    SUM(f.marge_ht) AS marge_ht,
    ROUND(
        100.0 * SUM(f.montant_ht) / SUM(SUM(f.montant_ht)) OVER (),
        2
    ) AS part_ca_pourcent
FROM faits_ventes f
JOIN dim_produit p ON p.produit_id = f.produit_id
WHERE f.retour = 0
GROUP BY p.categorie
ORDER BY chiffre_affaires_ht DESC;

-- Top 10 des produits en chiffre d'affaires.
CREATE OR REPLACE VIEW vue_top_produits AS
SELECT
    p.nom_produit,
    p.categorie,
    SUM(f.quantite) AS quantite_vendue,
    SUM(f.montant_ht) AS chiffre_affaires_ht,
    SUM(f.marge_ht) AS marge_ht
FROM faits_ventes f
JOIN dim_produit p ON p.produit_id = f.produit_id
WHERE f.retour = 0
GROUP BY p.nom_produit, p.categorie
ORDER BY chiffre_affaires_ht DESC
LIMIT 10;

-- Performance par magasin, CA au mètre carré pour les magasins physiques.
CREATE OR REPLACE VIEW vue_performance_magasin AS
SELECT
    m.nom_magasin,
    m.type_magasin,
    m.region,
    SUM(f.montant_ht) AS chiffre_affaires_ht,
    SUM(f.marge_ht) AS marge_ht,
    COUNT(DISTINCT f.numero_commande) AS nombre_commandes,
    CASE
        WHEN m.surface_m2 > 0 THEN ROUND(SUM(f.montant_ht) / m.surface_m2, 2)
    END AS ca_par_m2
FROM faits_ventes f
JOIN dim_magasin m ON m.magasin_id = f.magasin_id
WHERE f.retour = 0
GROUP BY m.nom_magasin, m.type_magasin, m.region, m.surface_m2
ORDER BY chiffre_affaires_ht DESC;

-- Taux de retour par canal de vente (magasin physique ou en ligne).
CREATE OR REPLACE VIEW vue_taux_retour_canal AS
SELECT
    m.type_magasin,
    COUNT(*) AS lignes_total,
    SUM(f.retour) AS lignes_retournees,
    ROUND(100.0 * SUM(f.retour) / COUNT(*), 2) AS taux_retour_pourcent
FROM faits_ventes f
JOIN dim_magasin m ON m.magasin_id = f.magasin_id
GROUP BY m.type_magasin
ORDER BY taux_retour_pourcent DESC;

-- Comparaison annuelle : CA de l'année, CA de l'année précédente, évolution.
CREATE OR REPLACE VIEW vue_evolution_annuelle AS
WITH ca_annuel AS (
    SELECT
        d.annee,
        SUM(f.montant_ht) AS chiffre_affaires_ht,
        SUM(f.marge_ht) AS marge_ht
    FROM faits_ventes f
    JOIN dim_date d ON d.date_id = f.date_id
    WHERE f.retour = 0
    GROUP BY d.annee
)
SELECT
    annee,
    chiffre_affaires_ht,
    marge_ht,
    LAG(chiffre_affaires_ht) OVER (ORDER BY annee) AS ca_annee_precedente,
    ROUND(
        100.0 * (chiffre_affaires_ht - LAG(chiffre_affaires_ht) OVER (ORDER BY annee))
        / NULLIF(LAG(chiffre_affaires_ht) OVER (ORDER BY annee), 0),
        2
    ) AS evolution_pourcent
FROM ca_annuel
ORDER BY annee;
