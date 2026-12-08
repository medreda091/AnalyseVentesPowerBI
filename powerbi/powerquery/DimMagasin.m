// Dimension magasin : 8 magasins physiques et le canal en ligne.
// Coller dans une requête vide nommée "DimMagasin".
let
    Source = Csv.Document(
        File.Contents(DossierDonnees & "\DimMagasin.csv"),
        [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.None]
    ),
    EnTetes = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Types = Table.TransformColumnTypes(EnTetes, {
        {"MagasinId", Int64.Type},
        {"NomMagasin", type text},
        {"Ville", type text},
        {"Region", type text},
        {"TypeMagasin", type text},
        {"SurfaceM2", Int64.Type}
    }),
    TextesNettoyes = Table.TransformColumns(Types, {
        {"NomMagasin", Text.Trim, type text},
        {"Ville", Text.Trim, type text},
        {"Region", Text.Trim, type text},
        {"TypeMagasin", Text.Trim, type text}
    }),
    SansDoublons = Table.Distinct(TextesNettoyes, {"MagasinId"})
in
    SansDoublons
