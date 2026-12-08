// Table de faits : une ligne par ligne de commande.
// Coller dans une requête vide nommée "FaitsVentes".
let
    Source = Csv.Document(
        File.Contents(DossierDonnees & "\FaitsVentes.csv"),
        [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.None]
    ),
    EnTetes = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Types = Table.TransformColumnTypes(EnTetes, {
        {"IdLigne", Int64.Type},
        {"NumeroCommande", Int64.Type},
        {"DateId", Int64.Type},
        {"ProduitId", Int64.Type},
        {"ClientId", Int64.Type},
        {"MagasinId", Int64.Type},
        {"Quantite", Int64.Type},
        {"PrixUnitaireHT", type number},
        {"RemisePourcent", Int64.Type},
        {"MontantHT", type number},
        {"CoutTotalHT", type number},
        {"MargeHT", type number},
        {"Retour", Int64.Type}
    }),
    // Nettoyage : on écarte les lignes sans clé ou avec une quantité invalide.
    SansClesNulles = Table.SelectRows(Types, each
        [IdLigne] <> null and [DateId] <> null and [ProduitId] <> null
        and [ClientId] <> null and [MagasinId] <> null
    ),
    QuantitesValides = Table.SelectRows(SansClesNulles, each [Quantite] > 0),
    SansDoublons = Table.Distinct(QuantitesValides, {"IdLigne"})
in
    SansDoublons
