// Dimension produit : catalogue de l'enseigne fictive NovaMaison.
// Coller dans une requête vide nommée "DimProduit".
let
    Source = Csv.Document(
        File.Contents(DossierDonnees & "\DimProduit.csv"),
        [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.None]
    ),
    EnTetes = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Types = Table.TransformColumnTypes(EnTetes, {
        {"ProduitId", Int64.Type},
        {"NomProduit", type text},
        {"Categorie", type text},
        {"SousCategorie", type text},
        {"Marque", type text},
        {"PrixCatalogueHT", type number},
        {"CoutUnitaireHT", type number}
    }),
    TextesNettoyes = Table.TransformColumns(Types, {
        {"NomProduit", Text.Trim, type text},
        {"Categorie", Text.Trim, type text},
        {"SousCategorie", Text.Trim, type text},
        {"Marque", Text.Trim, type text}
    }),
    SansDoublons = Table.Distinct(TextesNettoyes, {"ProduitId"})
in
    SansDoublons
