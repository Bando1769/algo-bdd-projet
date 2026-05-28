"""
Dashboard Plotly Dash - Segmentation RFM
Projet Final Algo & BDD - MSc2 Manager Data Marketing 2026

Base : SQLite (aucune installation serveur requise)
Lancement : python dashboard.py
Accès     : http://localhost:8050
"""

import sqlite3
import pandas as pd
import plotly.express as px
from dash import Dash, dcc, html, Input, Output, callback

DB_PATH = "ecommerce_rfm.db"

# ── Couleurs par segment ──────────────────────────────────────────────────────
COLORS = {
    "Champions":  "#1565C0",
    "Loyaux":     "#2e7d32",
    "Potentiels": "#e65100",
    "À risque":   "#b71c1c",
    "Inactifs":   "#546e7a",
}


# ─────────────────────────────────────────────────────────────────────────────
# CHARGEMENT DES DONNÉES
# ─────────────────────────────────────────────────────────────────────────────

def load_data():
    conn = sqlite3.connect(DB_PATH)

    df_rfm = pd.read_sql_query("""
        SELECT r.*, c.prenom || ' ' || c.nom AS client_nom, c.pays, c.ville
        FROM rfm_scores r
        JOIN clients c ON r.id_client = c.id_client
    """, conn)

    df_ventes = pd.read_sql_query("""
        SELECT co.date_commande, co.montant_total, cat.nom AS categorie, c.pays
        FROM commandes co
        JOIN commandes_produits cp ON co.id_commande = cp.id_commande
        JOIN produits p            ON cp.id_produit = p.id_produit
        JOIN categories cat        ON p.id_categorie = cat.id_categorie
        JOIN clients c             ON co.id_client = c.id_client
        WHERE co.statut = 'validee'
    """, conn)

    df_produits = pd.read_sql_query("""
        SELECT p.nom AS produit, cat.nom AS categorie,
               SUM(cp.quantite) AS quantite_vendue,
               SUM(cp.quantite * cp.prix_unitaire) AS revenus
        FROM produits p
        JOIN categories cat          ON p.id_categorie = cat.id_categorie
        JOIN commandes_produits cp   ON p.id_produit = cp.id_produit
        JOIN commandes co            ON cp.id_commande = co.id_commande
        WHERE co.statut = 'validee'
        GROUP BY p.id_produit, p.nom, cat.nom
        ORDER BY revenus DESC
    """, conn)

    conn.close()
    df_ventes["date_commande"] = pd.to_datetime(df_ventes["date_commande"])
    return df_rfm, df_ventes, df_produits


df_rfm, df_ventes, df_produits = load_data()

SEGMENTS   = ["Tous"] + sorted(df_rfm["segment"].unique().tolist())
PAYS_LIST  = ["Tous"] + sorted(df_rfm["pays"].unique().tolist())
CATEGORIES = ["Toutes"] + sorted(df_produits["categorie"].unique().tolist())


# ─────────────────────────────────────────────────────────────────────────────
# LAYOUT
# ─────────────────────────────────────────────────────────────────────────────

def kpi_card(title, value, subtitle="", color="#1565C0"):
    return html.Div([
        html.P(title,    style={"margin":0,"fontSize":"12px","color":"#666","fontWeight":"600"}),
        html.H3(value,   style={"margin":"5px 0 2px","color":color,"fontSize":"26px","fontWeight":"500"}),
        html.P(subtitle, style={"margin":0,"fontSize":"11px","color":"#999"}),
    ], style={
        "background":"#fff","borderRadius":"10px",
        "padding":"16px 20px","boxShadow":"0 1px 6px rgba(0,0,0,.07)",
        "flex":"1","minWidth":"150px"
    })


app = Dash(__name__, title="Dashboard RFM — E-Commerce")

app.layout = html.Div([

    # Header
    html.Div([
        html.H1("📊 Dashboard RFM — Segmentation Client",
                style={"margin":0,"color":"#fff","fontSize":"20px","fontWeight":"500"}),
        html.P("MSc2 Manager Data Marketing · INSEEC Lyon 2026",
               style={"margin":"3px 0 0","color":"#90caf9","fontSize":"12px"}),
    ], style={"background":"#1a237e","padding":"16px 28px"}),

    # Filtres
    html.Div([
        html.Div([
            html.Label("Segment RFM", style={"fontSize":"12px","fontWeight":"600","color":"#555"}),
            dcc.Dropdown(id="f-segment",   options=SEGMENTS,   value="Tous",    clearable=False,
                         style={"fontSize":"13px"}),
        ], style={"flex":"1"}),
        html.Div([
            html.Label("Pays", style={"fontSize":"12px","fontWeight":"600","color":"#555"}),
            dcc.Dropdown(id="f-pays",      options=PAYS_LIST,  value="Tous",    clearable=False,
                         style={"fontSize":"13px"}),
        ], style={"flex":"1"}),
        html.Div([
            html.Label("Catégorie produit", style={"fontSize":"12px","fontWeight":"600","color":"#555"}),
            dcc.Dropdown(id="f-categorie", options=CATEGORIES, value="Toutes",  clearable=False,
                         style={"fontSize":"13px"}),
        ], style={"flex":"1"}),
    ], style={"display":"flex","gap":"16px","padding":"14px 28px",
              "background":"#f5f5f5","alignItems":"flex-end",
              "borderBottom":"1px solid #e0e0e0"}),

    # KPIs
    html.Div(id="kpi-row", style={
        "display":"flex","gap":"12px","padding":"16px 28px","flexWrap":"wrap"
    }),

    # Ligne 1 de graphiques
    html.Div([
        dcc.Graph(id="g-segments", style={"flex":"1","minWidth":"280px"}),
        dcc.Graph(id="g-scatter",  style={"flex":"1","minWidth":"280px"}),
    ], style={"display":"flex","gap":"12px","padding":"0 28px 12px","flexWrap":"wrap"}),

    # Ligne 2 de graphiques
    html.Div([
        dcc.Graph(id="g-evolution", style={"flex":"2","minWidth":"300px"}),
        dcc.Graph(id="g-produits",  style={"flex":"1","minWidth":"250px"}),
    ], style={"display":"flex","gap":"12px","padding":"0 28px 28px","flexWrap":"wrap"}),

], style={"fontFamily":"Segoe UI, Inter, sans-serif","background":"#f9f9f9","minHeight":"100vh"})


# ─────────────────────────────────────────────────────────────────────────────
# CALLBACK
# ─────────────────────────────────────────────────────────────────────────────

@callback(
    Output("kpi-row",     "children"),
    Output("g-segments",  "figure"),
    Output("g-scatter",   "figure"),
    Output("g-evolution", "figure"),
    Output("g-produits",  "figure"),
    Input("f-segment",   "value"),
    Input("f-pays",      "value"),
    Input("f-categorie", "value"),
)
def update(seg, pays, cat):

    # Filtrage
    rfm = df_rfm.copy()
    if seg  != "Tous":    rfm = rfm[rfm["segment"] == seg]
    if pays != "Tous":    rfm = rfm[rfm["pays"]    == pays]

    ventes = df_ventes.copy()
    if pays != "Tous":    ventes = ventes[ventes["pays"]      == pays]
    if cat  != "Toutes":  ventes = ventes[ventes["categorie"] == cat]

    prods = df_produits.copy()
    if cat  != "Toutes":  prods = prods[prods["categorie"] == cat]

    # KPIs
    nb       = len(rfm)
    ca       = rfm["montant"].sum()
    tot_freq = rfm["frequence"].sum()
    panier   = ca / tot_freq if tot_freq > 0 else 0
    freq_moy = tot_freq / nb if nb > 0 else 0

    kpis = html.Div([
        kpi_card("Clients analysés",   f"{nb}",                        "dans la sélection",    "#1565C0"),
        kpi_card("Chiffre d'affaires", f"{ca:,.0f} €".replace(","," "),"commandes validées",   "#2e7d32"),
        kpi_card("Panier moyen",       f"{panier:.2f} €",              "par commande",         "#e65100"),
        kpi_card("Fréquence moyenne",  f"{freq_moy:.1f}",              "commandes / client",   "#6a1b9a"),
    ], style={"display":"flex","gap":"12px","width":"100%"})

    # Graphique 1 : distribution segments
    seg_df = df_rfm["segment"].value_counts().reset_index()
    seg_df.columns = ["segment","nb"]
    fig1 = px.bar(seg_df, x="segment", y="nb",
                  color="segment", color_discrete_map=COLORS,
                  text="nb", title="Distribution des segments RFM",
                  labels={"nb":"Clients","segment":"Segment"})
    fig1.update_traces(textposition="outside")
    fig1.update_layout(showlegend=False, paper_bgcolor="white", plot_bgcolor="white",
                       font_family="Segoe UI", title_x=0,
                       margin=dict(t=40,b=20,l=20,r=20))

    # Graphique 2 : scatter fréquence vs montant
    fig2 = px.scatter(rfm, x="frequence", y="montant",
                      color="segment", color_discrete_map=COLORS,
                      size="score_rfm", hover_name="client_nom",
                      title="Fréquence vs Montant",
                      labels={"frequence":"Nb commandes","montant":"CA total (€)","segment":"Segment"},
                      opacity=0.8)
    fig2.update_layout(paper_bgcolor="white", plot_bgcolor="#fafafa",
                       font_family="Segoe UI", title_x=0,
                       margin=dict(t=40,b=20,l=20,r=20))

    # Graphique 3 : évolution CA mensuel
    evo = (ventes.set_index("date_commande")
           .resample("ME")["montant_total"].sum()
           .reset_index().rename(columns={"date_commande":"mois","montant_total":"ca"}))
    fig3 = px.area(evo, x="mois", y="ca",
                   title="Évolution du CA mensuel",
                   labels={"mois":"Mois","ca":"CA (€)"},
                   color_discrete_sequence=["#1a237e"])
    fig3.update_layout(paper_bgcolor="white", plot_bgcolor="white",
                       font_family="Segoe UI", title_x=0,
                       margin=dict(t=40,b=20,l=20,r=20))

    # Graphique 4 : top produits
    top = prods.head(8).sort_values("revenus")
    fig4 = px.bar(top, x="revenus", y="produit",
                  orientation="h", color="categorie",
                  title="Top produits par revenus",
                  labels={"revenus":"Revenus (€)","produit":""})
    fig4.update_layout(paper_bgcolor="white", plot_bgcolor="white",
                       font_family="Segoe UI", title_x=0, legend_title="Catégorie",
                       margin=dict(t=40,b=20,l=20,r=20))

    return kpis, fig1, fig2, fig3, fig4


if __name__ == "__main__":
    print("Dashboard disponible sur http://localhost:8050")
    app.run(debug=True, port=8050)
