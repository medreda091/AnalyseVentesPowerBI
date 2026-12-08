// Dimension client : particuliers et professionnels, avec segment et région.
// Coller dans une requête vide nommée "DimClient".
let
    Source = Csv.Document(
        File.Contents(DossierDonnees & "\DimClient.csv"),
        [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.None]
    ),
    EnTetes = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Types = Table.TransformColumnTypes(EnTetes, {
        {"ClientId", Int64.Type},
        {"NomClient", type text},
        {"Segment", type text},
        {"Ville", type text},
        {"Region", type text},
        {"DateInscription", type date}
    }),
    TextesNettoyes = Table.TransformColumns(Types, {
        {"NomClient", Text.Trim, type text},
        {"Segment", Text.Trim, type text},
        {"Ville", Text.Trim, type text},
        {"Region", Text.Trim, type text}
    }),
    SansDoublons = Table.Distinct(TextesNettoyes, {"ClientId"})
in
    SansDoublons
