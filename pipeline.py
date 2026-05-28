"""
Pipeline Python - Projet Final Algo & BDD
MSc2 Manager Data Marketing 2026

Base : SQLite (aucune installation serveur requise)

Étapes :
  1. Création de la base SQLite + insertion des données
  2. Chargement avec Pandas
  3. Appel API REST Countries (enrichissement pays)
  4. Algorithme RFM (scoring quintile 1-5)
  5. Écriture des résultats dans la table rfm_scores
"""

import sqlite3
import os
import requests
import pandas as pd
from datetime import date

DB_PATH = "ecommerce_rfm.db"


# ─────────────────────────────────────────────────────────────────────────────
# 1. INITIALISATION DE LA BASE
# ─────────────────────────────────────────────────────────────────────────────

def get_connection():
    """Retourne une connexion SQLite avec foreign keys activées."""
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.row_factory = sqlite3.Row
    return conn


def init_database(conn):
    """Crée les tables et insère les données si la base est vide."""
    cur = conn.cursor()

    # Lecture du schéma SQL
    with open("schema.sql", "r", encoding="utf-8") as f:
        schema = f.read()
    conn.executescript(schema)

    # Vérifie si les données sont déjà insérées
    cur.execute("SELECT COUNT(*) FROM clients")
    if cur.fetchone()[0] > 0:
        print("[DB] Données déjà présentes, skip insertion.")
        return

    print("[DB] Insertion des données...")
    _insert_data(conn)
    conn.commit()
    print("[DB] Base initialisée.")


def _insert_data(conn):
    """Insère toutes les données de démonstration."""
    cur = conn.cursor()

    # Catégories
    categories = [
        ('Electronique',  'Gadgets, accessoires tech et high-tech'),
        ('Mode',          'Vêtements, chaussures et accessoires mode'),
        ('Maison',        'Décoration, mobilier et accessoires maison'),
        ('Sport',         'Équipement et vêtements sportifs'),
        ('Beauté',        'Cosmétiques, soins et parfumerie'),
    ]
    cur.executemany("INSERT INTO categories (nom, description) VALUES (?,?)", categories)

    # Produits
    produits = [
        ('Casque Bluetooth Pro',         1, 89.99,  120),
        ('Chargeur USB-C 65W',           1, 29.99,  300),
        ('Montre Connectée Sport',       1,149.00,   80),
        ('Enceinte Portable Waterproof', 1, 59.99,  150),
        ('Câble HDMI 4K 2m',             1, 14.99,  500),
        ('T-shirt Premium Coton',        2, 24.99,  400),
        ('Jean Slim Fit',                2, 69.99,  200),
        ('Sneakers Running',             2,109.00,   90),
        ('Veste Mi-saison',              2, 89.99,  110),
        ('Chaussettes Pack x5',          2,  9.99,  600),
        ('Lampe LED Bureau',             3, 44.99,  180),
        ('Cadre Photo 30x40',            3, 19.99,  250),
        ('Plante Artificielle XL',       3, 34.99,   70),
        ('Coussin Velours 45cm',         3, 16.99,  320),
        ('Diffuseur Huiles Essentielles',3, 29.99,  140),
        ('Tapis de Yoga 6mm',            4, 39.99,  200),
        ('Gourde Inox 750ml',            4, 22.99,  350),
        ('Resistance Band Set',          4, 19.99,  280),
        ('Sérum Vitamine C 30ml',        5, 34.99,  160),
        ('Palette Maquillage 18 tons',   5, 49.99,  130),
    ]
    cur.executemany("INSERT INTO produits (nom, id_categorie, prix, stock) VALUES (?,?,?,?)", produits)

    # Clients
    clients = [
        ('Dupont','Alice','alice.dupont@mail.fr','FR','Paris','2023-01-15'),
        ('Martin','Bruno','bruno.martin@mail.fr','FR','Lyon','2023-02-08'),
        ('Leroy','Clara','clara.leroy@mail.fr','FR','Marseille','2023-02-20'),
        ('Bernard','David','david.bernard@mail.fr','FR','Bordeaux','2023-03-05'),
        ('Moreau','Emma','emma.moreau@mail.fr','FR','Lille','2023-03-18'),
        ('Simon','Fabrice','fabrice.simon@mail.fr','FR','Nantes','2023-04-01'),
        ('Laurent','Gaelle','gaelle.laurent@mail.fr','FR','Toulouse','2023-04-12'),
        ('Michel','Hugo','hugo.michel@mail.fr','FR','Strasbourg','2023-05-03'),
        ('Thomas','Iris','iris.thomas@mail.fr','FR','Rennes','2023-05-20'),
        ('Garcia','Jules','jules.garcia@mail.fr','ES','Madrid','2023-05-28'),
        ('Roux','Karen','karen.roux@mail.fr','FR','Nice','2023-06-10'),
        ('Blanc','Leo','leo.blanc@mail.fr','FR','Grenoble','2023-06-22'),
        ('Fontaine','Marie','marie.fontaine@mail.fr','FR','Montpellier','2023-07-05'),
        ('Girard','Nathan','nathan.girard@mail.fr','FR','Paris','2023-07-15'),
        ('Bonnet','Olivia','olivia.bonnet@mail.fr','BE','Bruxelles','2023-08-01'),
        ('Morin','Paul','paul.morin@mail.fr','FR','Lyon','2023-08-14'),
        ('Rousseau','Quentin','quentin.rousseau@mail.fr','FR','Bordeaux','2023-09-02'),
        ('Clement','Rachel','rachel.clement@mail.fr','FR','Paris','2023-09-18'),
        ('Gauthier','Sam','sam.gauthier@mail.fr','CH','Genève','2023-10-01'),
        ('Bertrand','Tina','tina.bertrand@mail.fr','FR','Nantes','2023-10-20'),
        ('Perrin','Ugo','ugo.perrin@mail.fr','FR','Toulouse','2023-11-03'),
        ('Vincent','Vera','vera.vincent@mail.fr','FR','Marseille','2023-11-15'),
        ('Chevalier','William','william.chevalier@mail.fr','FR','Paris','2023-12-01'),
        ('Guerin','Xena','xena.guerin@mail.fr','FR','Rennes','2023-12-10'),
        ('Faure','Yann','yann.faure@mail.fr','FR','Strasbourg','2024-01-05'),
        ('Renard','Zoe','zoe.renard@mail.fr','FR','Paris','2024-01-18'),
        ('Leclerc','Antoine','antoine.leclerc@mail.fr','FR','Lyon','2024-02-02'),
        ('Robert','Beatrice','beatrice.robert@mail.fr','FR','Lille','2024-02-14'),
        ('Petit','Cyril','cyril.petit@mail.fr','FR','Bordeaux','2024-03-01'),
        ('Durand','Diane','diane.durand@mail.fr','FR','Montpellier','2024-03-20'),
        ('Meyer','Eric','eric.meyer@mail.fr','DE','Berlin','2024-04-05'),
        ('Lopez','Fanny','fanny.lopez@mail.fr','FR','Paris','2024-04-18'),
        ('Colin','Georges','georges.colin@mail.fr','FR','Nice','2024-05-02'),
        ('Adam','Helene','helene.adam@mail.fr','FR','Grenoble','2024-05-15'),
        ('Bernard','Ivan','ivan.bernard2@mail.fr','FR','Nantes','2024-06-01'),
        ('Lucas','Julie','julie.lucas@mail.fr','FR','Toulouse','2024-06-20'),
        ('Joly','Kevin','kevin.joly@mail.fr','FR','Rennes','2024-07-04'),
        ('Nicolas','Laura','laura.nicolas@mail.fr','FR','Paris','2024-07-18'),
        ('Muller','Marc','marc.muller@mail.fr','DE','Munich','2024-08-01'),
        ('Robin','Nina','nina.robin@mail.fr','FR','Lyon','2024-08-15'),
        ('David','Olivier','olivier.david@mail.fr','FR','Bordeaux','2024-09-01'),
        ('Rey','Patricia','patricia.rey@mail.fr','FR','Marseille','2024-09-20'),
        ('Blanc','Roger','roger.blanc2@mail.fr','BE','Liège','2024-10-05'),
        ('Brunet','Sandra','sandra.brunet@mail.fr','FR','Paris','2024-10-18'),
        ('Caron','Theo','theo.caron@mail.fr','FR','Strasbourg','2024-11-03'),
        ('Dufour','Ursula','ursula.dufour@mail.fr','FR','Lille','2024-11-20'),
        ('Evrard','Victor','victor.evrard@mail.fr','FR','Nice','2024-12-01'),
        ('Fleury','Wendy','wendy.fleury@mail.fr','FR','Montpellier','2024-12-15'),
        ('Giraud','Xavier','xavier.giraud@mail.fr','FR','Paris','2025-01-05'),
        ('Henry','Yasmine','yasmine.henry@mail.fr','FR','Lyon','2025-01-20'),
    ]
    cur.executemany(
        "INSERT INTO clients (nom,prenom,email,pays,ville,date_inscription) VALUES (?,?,?,?,?,?)",
        clients
    )

    # Commandes
    commandes = [
        (1,'2024-01-10','validee',119.98),(1,'2024-03-22','validee',89.99),(1,'2024-06-15','validee',179.99),
        (2,'2024-02-05','validee',39.98),(2,'2024-05-12','validee',149.00),
        (3,'2024-01-20','validee',74.97),(3,'2024-04-08','validee',44.99),
        (4,'2024-03-15','validee',99.98),(4,'2024-07-01','annulee',69.99),
        (5,'2024-02-28','validee',54.98),(5,'2024-06-20','validee',159.00),(5,'2024-09-10','validee',84.98),
        (6,'2024-03-05','validee',29.99),
        (7,'2024-04-18','validee',134.98),(7,'2024-08-25','validee',49.99),
        (8,'2024-05-10','validee',89.99),
        (9,'2024-01-30','validee',59.97),(9,'2024-06-05','validee',109.00),
        (10,'2024-02-14','validee',24.99),(10,'2024-07-20','validee',79.98),
        (11,'2024-03-28','validee',64.98),(11,'2024-08-10','validee',149.00),
        (12,'2024-04-05','validee',34.99),
        (13,'2024-05-15','validee',99.97),(13,'2024-09-22','validee',54.98),
        (14,'2024-01-08','validee',219.98),(14,'2024-04-30','validee',109.00),(14,'2024-07-15','validee',89.99),
        (15,'2024-02-20','validee',44.98),
        (16,'2024-03-12','validee',159.99),(16,'2024-06-28','validee',69.99),
        (17,'2024-04-22','validee',39.99),
        (18,'2024-05-08','validee',179.98),(18,'2024-08-15','validee',59.99),(18,'2024-11-03','validee',129.98),
        (19,'2024-06-10','validee',84.97),
        (20,'2024-07-05','validee',49.99),
        (21,'2024-02-18','validee',74.98),
        (22,'2024-03-25','validee',114.98),(22,'2024-07-12','validee',44.99),
        (23,'2024-04-15','validee',239.99),(23,'2024-08-20','validee',109.00),(23,'2024-11-25','validee',69.98),
        (24,'2024-05-22','validee',34.97),
        (25,'2024-06-18','validee',89.99),
        (26,'2024-07-08','validee',149.99),(26,'2024-10-15','validee',79.98),
        (27,'2024-08-01','validee',54.97),
        (28,'2024-09-05','validee',99.99),
        (29,'2024-10-20','validee',44.98),
        (30,'2024-11-10','validee',164.99),
        (31,'2024-09-15','validee',59.99),
        (32,'2024-10-08','validee',119.98),(32,'2024-12-20','validee',89.99),
        (33,'2024-11-05','validee',74.97),
        (34,'2024-12-12','validee',49.99),
        (35,'2025-01-08','validee',134.98),
        (36,'2025-01-20','validee',59.99),
        (37,'2025-02-05','validee',84.97),
        (38,'2025-02-18','validee',149.00),
        (39,'2025-03-01','validee',39.99),
        (40,'2025-03-15','validee',109.99),
        (41,'2025-04-01','validee',64.98),
        (42,'2025-04-20','validee',89.99),
        (43,'2025-05-05','validee',54.98),
        (44,'2025-05-18','validee',179.99),
        (1,'2025-04-10','validee',99.99),
        (2,'2025-03-05','validee',64.98),
        (5,'2025-02-15','validee',119.00),
        (14,'2025-01-20','validee',89.99),
        (23,'2025-04-05','validee',149.98),
        (26,'2025-03-10','validee',79.99),
    ]
    cur.executemany(
        "INSERT INTO commandes (id_client,date_commande,statut,montant_total) VALUES (?,?,?,?)",
        commandes
    )

    # Lignes de commande
    lignes = [
        (1,1,1,89.99),(1,2,1,29.99),(2,1,1,89.99),(3,3,1,149.00),(3,4,1,59.99),
        (4,2,1,29.99),(4,10,1,9.99),(5,3,1,149.00),(6,6,1,24.99),(6,10,1,9.99),(6,7,1,69.99),
        (7,11,1,44.99),(8,8,1,109.00),(9,7,1,69.99),(10,6,2,24.99),
        (11,3,1,149.00),(11,19,1,34.99),(12,11,1,44.99),(12,17,2,22.99),(13,15,1,29.99),
        (14,1,1,89.99),(14,8,1,109.00),(15,16,1,39.99),(16,1,1,89.99),
        (17,4,1,59.99),(17,10,1,9.99),(18,8,1,109.00),(19,6,1,24.99),
        (20,7,1,69.99),(20,10,1,9.99),(21,11,1,44.99),(21,14,1,16.99),(22,3,1,149.00),
        (23,13,1,34.99),(24,4,1,59.99),(24,17,1,22.99),(24,10,2,9.99),
        (25,11,1,44.99),(25,2,1,29.99),(26,3,1,149.00),(26,8,1,109.00),(27,3,1,149.00),
        (28,1,1,89.99),(29,16,1,39.99),(29,14,2,16.99),(30,3,1,149.00),(30,19,1,34.99),
        (31,7,1,69.99),(32,3,1,149.00),(32,19,1,34.99),(33,4,1,59.99),
        (34,3,1,149.00),(34,6,1,24.99),(35,3,1,149.00),(35,6,2,24.99),
        (36,2,1,29.99),(36,11,1,44.99),(37,17,1,22.99),(37,19,1,34.99),(38,3,1,149.00),
        (39,4,1,59.99),(39,10,2,9.99),(40,3,1,149.00),(40,19,2,34.99),
        (41,19,1,34.99),(41,20,1,49.99),(42,3,1,149.00),(43,8,1,109.00),(43,1,1,89.99),
        (44,1,1,89.99),(44,2,1,29.99),(45,3,1,149.00),(45,11,1,44.99),
        (46,3,1,149.00),(46,4,1,59.99),(47,1,1,89.99),(47,9,1,89.99),
        (48,19,1,34.99),(48,20,1,49.99),(49,6,2,24.99),(49,8,1,109.00),
        (50,3,1,149.00),(50,2,2,29.99),(51,9,1,89.99),(51,4,1,59.99),
        (52,3,1,149.00),(52,19,1,34.99),(53,3,1,149.00),(53,7,1,69.99),
        (54,1,1,89.99),(54,8,1,109.00),(55,1,1,89.99),(55,2,1,29.99),
        (56,3,1,149.00),(56,17,2,22.99),(57,4,1,59.99),(57,6,1,24.99),
        (58,16,2,39.99),(58,7,1,69.99),(59,3,1,149.00),(59,17,1,22.99),
        (60,3,1,149.00),(60,4,1,59.99),(61,16,1,39.99),(61,19,1,34.99),
        (62,3,1,149.00),(62,8,1,109.00),(63,19,1,34.99),(63,20,1,49.99),
        (64,3,1,149.00),(64,7,1,69.99),(65,1,1,89.99),(65,2,1,29.99),
        (66,11,1,44.99),(66,14,2,16.99),(67,3,1,149.00),(67,16,1,39.99),
        (68,3,1,149.00),(69,3,1,149.00),(69,19,1,34.99),(70,1,1,89.99),(70,2,1,29.99),
        (71,3,1,149.00),(71,7,1,69.99),(72,16,1,39.99),(72,17,2,22.99),
    ]
    cur.executemany(
        "INSERT INTO commandes_produits (id_commande,id_produit,quantite,prix_unitaire) VALUES (?,?,?,?)",
        lignes
    )


# ─────────────────────────────────────────────────────────────────────────────
# 2. ENRICHISSEMENT VIA API REST COUNTRIES
# ─────────────────────────────────────────────────────────────────────────────

def get_country_info(code: str) -> dict:
    """Appelle REST Countries API pour un code ISO2, retourne région et monnaie."""
    try:
        r = requests.get(f"https://restcountries.com/v3.1/alpha/{code}", timeout=5)
        r.raise_for_status()
        data = r.json()[0]
        currencies = data.get("currencies", {})
        cur_code = list(currencies.keys())[0] if currencies else "N/A"
        return {
            "region":        data.get("region", "N/A"),
            "subregion":     data.get("subregion", "N/A"),
            "currency_code": cur_code,
        }
    except Exception as e:
        print(f"  [API] Erreur {code}: {e}")
        return {"region": "N/A", "subregion": "N/A", "currency_code": "N/A"}


def enrich_clients(df_clients: pd.DataFrame) -> pd.DataFrame:
    """Enrichit le DataFrame clients avec les données de l'API (mise en cache)."""
    print("\n[API] Enrichissement via REST Countries...")
    cache = {}
    rows = []
    for code in df_clients["pays"]:
        if code not in cache:
            cache[code] = get_country_info(code)
            print(f"  → {code}: {cache[code]['region']} / {cache[code]['currency_code']}")
        rows.append(cache[code])
    df_clients["region"]        = [r["region"]        for r in rows]
    df_clients["subregion"]     = [r["subregion"]      for r in rows]
    df_clients["currency_code"] = [r["currency_code"]  for r in rows]
    return df_clients


# ─────────────────────────────────────────────────────────────────────────────
# 3. ALGORITHME RFM
# ─────────────────────────────────────────────────────────────────────────────

def score_quintile(series: pd.Series, reverse: bool = False) -> pd.Series:
    """Score quintile 1-5. reverse=True pour la recence (plus récent = meilleur)."""
    labels = [1, 2, 3, 4, 5]
    if reverse:
        labels = labels[::-1]
    try:
        return pd.qcut(series, q=5, labels=labels, duplicates="drop").astype(float)
    except Exception:
        return pd.cut(series, bins=5, labels=labels, duplicates="drop").astype(float)


def assign_segment(score: float) -> str:
    """Traduit un score RFM (3-15) en segment client."""
    if score >= 13: return "Champions"
    if score >= 10: return "Loyaux"
    if score >= 7:  return "Potentiels"
    if score >= 5:  return "À risque"
    return "Inactifs"


def compute_rfm(df_commandes: pd.DataFrame) -> pd.DataFrame:
    """
    Calcule les métriques RFM et scores pour chaque client.

    Paramètres
    ----------
    df_commandes : DataFrame avec colonnes [id_commande, id_client, date_commande, statut, montant_total]

    Retourne
    --------
    DataFrame RFM scoré avec segment
    """
    ref = pd.Timestamp(date.today())
    df = df_commandes[df_commandes["statut"] == "validee"].copy()
    df["date_commande"] = pd.to_datetime(df["date_commande"])

    rfm = df.groupby("id_client").agg(
        recence   = ("date_commande", lambda x: (ref - x.max()).days),
        frequence = ("id_commande",   "count"),
        montant   = ("montant_total",  "sum")
    ).reset_index()
    rfm["montant"] = rfm["montant"].round(2)

    print(f"\n[RFM] {len(rfm)} clients analysés | date de référence : {date.today()}")
    print(rfm[["recence","frequence","montant"]].describe().round(1))

    rfm["score_r"]   = score_quintile(rfm["recence"],   reverse=True)
    rfm["score_f"]   = score_quintile(rfm["frequence"], reverse=False)
    rfm["score_m"]   = score_quintile(rfm["montant"],   reverse=False)
    rfm[["score_r","score_f","score_m"]] = rfm[["score_r","score_f","score_m"]].fillna(1)
    rfm["score_rfm"] = rfm["score_r"] + rfm["score_f"] + rfm["score_m"]
    rfm["segment"]   = rfm["score_rfm"].apply(assign_segment)

    print("\n[RFM] Distribution des segments :")
    print(rfm["segment"].value_counts().to_string())
    return rfm


# ─────────────────────────────────────────────────────────────────────────────
# 4. ÉCRITURE EN BASE
# ─────────────────────────────────────────────────────────────────────────────

def write_rfm(df_rfm: pd.DataFrame, conn):
    """Crée (ou recrée) la table rfm_scores et insère les résultats."""
    cur = conn.cursor()
    cur.execute("DROP TABLE IF EXISTS rfm_scores")
    cur.execute("""
        CREATE TABLE rfm_scores (
            id_client     INTEGER PRIMARY KEY,
            recence       INTEGER,
            frequence     INTEGER,
            montant       REAL,
            score_r       REAL,
            score_f       REAL,
            score_m       REAL,
            score_rfm     REAL,
            segment       TEXT,
            region        TEXT,
            subregion     TEXT,
            currency_code TEXT,
            computed_at   TEXT,
            FOREIGN KEY (id_client) REFERENCES clients(id_client)
        )
    """)
    today = str(date.today())
    rows = [
        (int(r.id_client), int(r.recence), int(r.frequence), float(r.montant),
         float(r.score_r), float(r.score_f), float(r.score_m), float(r.score_rfm),
         r.segment, r.get("region","N/A"), r.get("subregion","N/A"),
         r.get("currency_code","N/A"), today)
        for _, r in df_rfm.iterrows()
    ]
    cur.executemany("""
        INSERT INTO rfm_scores
        (id_client,recence,frequence,montant,score_r,score_f,score_m,score_rfm,
         segment,region,subregion,currency_code,computed_at)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)
    """, rows)
    conn.commit()
    print(f"\n[DB] {len(rows)} lignes écrites dans rfm_scores.")


# ─────────────────────────────────────────────────────────────────────────────
# 5. MAIN
# ─────────────────────────────────────────────────────────────────────────────

def main():
    print("=" * 55)
    print("Pipeline RFM — Projet Final Algo & BDD")
    print("=" * 55)

    conn = get_connection()
    init_database(conn)

    df_clients   = pd.read_sql_query(
        "SELECT id_client, nom, prenom, email, pays, ville, date_inscription FROM clients", conn)
    df_commandes = pd.read_sql_query(
        "SELECT id_commande, id_client, date_commande, statut, montant_total FROM commandes", conn)

    print(f"[DATA] {len(df_clients)} clients | {len(df_commandes)} commandes")

    df_clients = enrich_clients(df_clients)
    df_rfm     = compute_rfm(df_commandes)

    pays_map = df_clients[["id_client","region","subregion","currency_code"]].drop_duplicates("id_client")
    df_rfm   = df_rfm.merge(pays_map, on="id_client", how="left")

    write_rfm(df_rfm, conn)
    conn.close()
    print("\n[OK] Pipeline terminé. Lance maintenant : python dashboard.py")


if __name__ == "__main__":
    main()
