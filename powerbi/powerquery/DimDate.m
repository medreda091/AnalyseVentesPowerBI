// Dimension date : une ligne par jour, à marquer comme table de dates
// dans Power BI (colonne Date) pour activer les fonctions temporelles DAX.
// Coller dans une requête vide nommée "DimDate".
let
    Source = Csv.Document(
        File.Contents(DossierDonnees & "\DimDate.csv"),
        [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.None]
    ),
    EnTetes = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Types = Table.TransformColumnTypes(EnTetes, {
        {"DateId", Int64.Type},
        {"Date", type date},
        {"Annee", Int64.Type},
        {"Trimestre", Int64.Type},
        {"Mois", Int64.Type},
        {"NomMois", type text},
        {"AnneeMois", type text},
        {"SemaineISO", Int64.Type},
        {"Jour", Int64.Type},
        {"NomJour", type text},
        {"EstWeekEnd", Int64.Type}
    }),
    TextesNettoyes = Table.TransformColumns(Types, {
        {"NomMois", Text.Trim, type text},
        {"NomJour", Text.Trim, type text}
    }),
    SansDoublons = Table.Distinct(TextesNettoyes, {"DateId"}),
    Trie = Table.Sort(SansDoublons, {{"Date", Order.Ascending}})
in
    Trie
