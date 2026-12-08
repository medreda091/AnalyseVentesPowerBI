# AnalyseVentesPowerBI

Projet de pilotage commercial en Power BI pour **NovaMaison**, une enseigne
fictive d'équipement de la maison (8 magasins physiques et un canal en ligne).
Le modèle couvre **24 mois de ventes** (janvier 2024 à décembre 2025),
14 266 lignes de commande, 650 clients et 36 produits.

L'objectif est de pratiquer la chaîne BI complète : modélisation en étoile,
préparation des données dans Power Query, mesures DAX, et une version
PostgreSQL du même modèle. Les données sont fictives mais générées de façon
déterministe, avec de la saisonnalité, des remises et des retours, pour que
les indicateurs racontent quelque chose de plausible.

![Aperçu des indicateurs](apercu/apercu_indicateurs.png)

*Aperçu généré en Python (matplotlib) à partir des mêmes données, pour
illustrer les résultats ci-dessous. Ce n'est pas une capture Power BI :
le rapport se construit dans Power BI Desktop avec les assets du dossier
`powerbi/` (voir le mode d'emploi plus bas).*

## Questions métier

Le rapport doit permettre de répondre à :

1. Comment évoluent le chiffre d'affaires et la marge, mois par mois et
   par rapport à l'année précédente ?
2. Quelles catégories et quels produits portent le CA, et avec quelle marge ?
3. Quels magasins performent le mieux, et quelle place prend le canal en ligne ?
4. Le panier moyen et le nombre de clients actifs progressent-ils ?
5. Où les retours coûtent-ils le plus cher, et les remises sont-elles maîtrisées ?

## Modèle de données

Modèle en étoile classique : une table de faits au grain « ligne de commande »,
entourée de quatre dimensions.

```mermaid
flowchart LR
    DimDate["DimDate<br/>731 jours"] --> FaitsVentes
    DimProduit["DimProduit<br/>36 produits"] --> FaitsVentes
    DimClient["DimClient<br/>650 clients"] --> FaitsVentes
    DimMagasin["DimMagasin<br/>8 magasins + en ligne"] --> FaitsVentes
    FaitsVentes["FaitsVentes<br/>14 266 lignes<br/>quantité, montant HT,<br/>coût, marge, retour"]
```

| Table | Grain | Contenu |
|---|---|---|
| `FaitsVentes` | 1 ligne de commande | quantité, prix unitaire HT, remise %, montant HT, coût total HT, marge HT, indicateur de retour |
| `DimDate` | 1 jour | année, trimestre, mois, semaine ISO, week-end |
| `DimProduit` | 1 produit | catégorie, sous-catégorie, marque, prix catalogue, coût unitaire |
| `DimClient` | 1 client | segment (particulier / professionnel), ville, région, date d'inscription |
| `DimMagasin` | 1 point de vente | ville, région, type (magasin / en ligne), surface |

## Définitions des KPI

Convention appliquée partout (DAX, SQL et Python) : **le CA et la marge sont
nets, hors lignes retournées**.

| Indicateur | Définition |
|---|---|
| Chiffre d'affaires HT | Somme des montants HT des lignes non retournées |
| Marge HT | Somme des marges HT des lignes non retournées |
| Taux de marge | Marge HT / CA HT |
| Nombre de commandes | Commandes distinctes ayant au moins une ligne non retournée |
| Panier moyen | CA HT / nombre de commandes |
| Clients actifs | Clients distincts ayant au moins une ligne non retournée |
| Taux de retour | Lignes retournées / ensemble des lignes |
| Taux de remise moyen | Remises accordées / montant avant remise, pondéré, hors retours |
| CA N-1, Évolution CA vs N-1 | Même période l'année précédente (`SAMEPERIODLASTYEAR`) |
| CA cumul annuel | Cumul depuis le 1er janvier (`TOTALYTD`) |
| Part du CA par catégorie | CA de la catégorie / CA toutes catégories |

## Résultats sur les données du projet

Chiffres calculés par `scripts/valider_et_calculer.py` sur les CSV versionnés :

- **CA HT net : 4 805 956 €** sur 24 mois, pour une **marge de 1 632 973 €**
  (taux de marge de **33,98 %**).
- **8 159 commandes**, panier moyen de **589,04 €**, marge moyenne de
  200,14 € par commande.
- Croissance : **2 309 335 € en 2024 → 2 496 621 € en 2025**, soit **+8,11 %**,
  portée en partie par le canal en ligne.
- Saisonnalité marquée : pic en **décembre 2025 (269 391 €)**, creux en
  février (151 971 € en février 2024).
- Le **Mobilier** est la première catégorie (1 740 028 €, 36,21 % du CA),
  devant l'**Électroménager** (1 466 680 €, 30,52 %) ; à elles deux, elles
  font les deux tiers du CA.
- Produit n°1 : le **canapé 3 places tissu** (431 312 €), devant le
  réfrigérateur combiné (353 981 €).
- Magasin n°1 : **Paris Italie** (873 842 €), talonné par le **canal en ligne**
  (857 973 €), déjà deuxième point de vente de l'enseigne.
- **Taux de retour global : 4,55 %** des lignes, mais **8,64 % en ligne**
  contre 3,60 % en magasin : c'est le principal point de vigilance du canal
  en ligne.
- Remise moyenne pondérée : **4,70 %**, avec des pics pendant les soldes et
  le Black Friday.
- Les 650 clients du fichier ont tous acheté sur la période
  (7 394 € de CA par client actif en moyenne).

## Mode d'emploi Power BI Desktop

Le dépôt ne contient pas de fichier `.pbix` : il fournit les assets prêts à
importer (requêtes Power Query et mesures DAX), ce qui rend le modèle
lisible et versionnable dans Git.

1. **Paramètre de dossier** : dans Power BI Desktop, *Accueil > Gérer les
   paramètres > Nouveau paramètre*, créer `DossierDonnees` (type Texte)
   pointant vers le dossier `donnees/` du projet sur votre poste
   (voir `powerbi/powerquery/DossierDonnees.m`).
2. **Requêtes** : pour chaque fichier de `powerbi/powerquery/`
   (`FaitsVentes.m`, `DimDate.m`, `DimProduit.m`, `DimClient.m`,
   `DimMagasin.m`), créer une requête vide (*Obtenir des données > Requête
   vide*), ouvrir l'éditeur avancé, coller le contenu, et nommer la requête
   exactement comme le fichier. Chaque requête lit le CSV, promeut les
   en-têtes, type les colonnes et nettoie (clés nulles, doublons, espaces).
3. **Charger** les cinq tables dans le modèle.
4. **Relations** (vue Modèle, sens unique de la dimension vers les faits) :
   - `DimDate[DateId]` → `FaitsVentes[DateId]`
   - `DimProduit[ProduitId]` → `FaitsVentes[ProduitId]`
   - `DimClient[ClientId]` → `FaitsVentes[ClientId]`
   - `DimMagasin[MagasinId]` → `FaitsVentes[MagasinId]`
5. **Table de dates** : clic droit sur `DimDate` > *Marquer comme table de
   dates*, colonne `Date`. Indispensable pour `CA N-1` et `CA cumul annuel`.
   Trier `NomMois` par `Mois` et `NomJour` par le numéro de jour si besoin.
6. **Mesures** : créer une table vide `_Mesures` (*Accueil > Entrer des
   données*), puis ajouter une à une les 16 mesures de `powerbi/mesures.dax`
   (*Nouvelle mesure*), en appliquant le format indiqué en commentaire
   (devise, pourcentage, entier).
7. **Pages du rapport** (suggestion) :
   - *Vue d'ensemble* : cartes CA HT, Marge HT, Taux de marge, Panier moyen,
     Taux de retour ; courbe du CA mensuel avec `CA N-1` ; segments Année,
     Type de magasin, Catégorie.
   - *Produits* : barres CA par catégorie avec `Part du CA par catégorie`,
     tableau des produits (CA, marge, taux de marge, quantité vendue).
   - *Magasins* : barres CA par magasin, carte par région, taux de retour
     par canal.
   - *Clients* : clients actifs et CA par client par segment et par région.

## Version PostgreSQL

Le même modèle existe en SQL dans `sql/` :

- `sql/schema.sql` crée les cinq tables avec clés primaires, clés étrangères
  et contraintes de domaine, puis les index sur les clés étrangères.
- `sql/vues.sql` définit six vues d'analyse avec les mêmes définitions que
  les mesures DAX : CA mensuel, CA par catégorie avec part du total
  (fonction fenêtre), top 10 produits, performance par magasin (CA au m²),
  taux de retour par canal, évolution annuelle (`LAG`).

Après création des tables, les CSV s'importent par exemple avec
`\copy dim_date FROM 'donnees/DimDate.csv' WITH (FORMAT csv, HEADER true)`.
Power BI peut alors se brancher sur la base plutôt que sur les fichiers.

## Scripts Python

```bash
pip install -r requirements.txt

# Régénérer les données (déterministe : même graine, mêmes CSV)
python3 scripts/generer_donnees.py

# Valider le modèle et afficher les KPI
python3 scripts/valider_et_calculer.py
python3 scripts/valider_et_calculer.py --json   # sortie JSON

# Régénérer l'aperçu visuel du README
python3 scripts/generer_apercu.py
```

La validation contrôle l'unicité des clés primaires, l'intégrité
référentielle vers chaque dimension, la couverture calendaire sur 24 mois,
la cohérence des montants ligne à ligne et les domaines de valeurs.

## Structure du projet

```
AnalyseVentesPowerBI/
├── donnees/                  # CSV du modèle en étoile (24 mois)
│   ├── FaitsVentes.csv
│   ├── DimDate.csv
│   ├── DimProduit.csv
│   ├── DimClient.csv
│   └── DimMagasin.csv
├── powerbi/
│   ├── powerquery/           # requêtes M, une par table + paramètre
│   └── mesures.dax           # 16 mesures DAX
├── sql/
│   ├── schema.sql            # schéma PostgreSQL
│   └── vues.sql              # vues d'analyse
├── scripts/
│   ├── generer_donnees.py    # génération déterministe des CSV
│   ├── valider_et_calculer.py# validation + KPI
│   └── generer_apercu.py     # aperçu matplotlib du README
├── apercu/
│   └── apercu_indicateurs.png
└── tests/                    # tests pytest (données + KPI)
```

## Tests

```bash
python3 -m pytest tests -q
```

17 tests : structure et intégrité du modèle, couverture 24 mois, montants
cohérents, régénération déterministe des CSV (comparaison octet à octet),
et recalcul indépendant de chaque KPI en relisant le CSV ligne à ligne.
La CI GitHub Actions lance la validation et les tests à chaque push sur
`main`.

## Limites

- Données **fictives et simulées** : les ordres de grandeur sont plausibles,
  mais ce ne sont pas les chiffres d'une vraie enseigne.
- Pas de fichier `.pbix` versionné : le rapport se reconstruit dans
  Power BI Desktop à partir des requêtes et mesures fournies (quelques
  minutes en suivant le mode d'emploi). Power BI Desktop suppose Windows.
- Le modèle est volontairement simple : pas de dimension promotion, pas
  d'historique de prix (le prix de vente est celui du catalogue), retours
  modélisés par un simple indicateur sur la ligne.
- Les coûts sont des ratios fixes par produit : la marge ne tient pas compte
  des frais logistiques, notamment ceux des retours en ligne.
