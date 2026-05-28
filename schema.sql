-- ============================================================
-- Projet Final Algo & BDD - MSc2 Manager Data Marketing
-- Sujet : Analyse E-Commerce & Segmentation RFM
-- Base : SQLite (compatible sans serveur)
-- ============================================================

PRAGMA foreign_keys = ON;

-- ============================================================
-- TABLE 1 : categories
-- ============================================================
CREATE TABLE IF NOT EXISTS categories (
    id_categorie INTEGER PRIMARY KEY AUTOINCREMENT,
    nom          TEXT NOT NULL UNIQUE,
    description  TEXT
);

-- ============================================================
-- TABLE 2 : produits
-- ============================================================
CREATE TABLE IF NOT EXISTS produits (
    id_produit   INTEGER PRIMARY KEY AUTOINCREMENT,
    nom          TEXT NOT NULL,
    id_categorie INTEGER NOT NULL,
    prix         REAL NOT NULL,
    stock        INTEGER DEFAULT 0,
    FOREIGN KEY (id_categorie) REFERENCES categories(id_categorie)
);

-- ============================================================
-- TABLE 3 : clients
-- ============================================================
CREATE TABLE IF NOT EXISTS clients (
    id_client        INTEGER PRIMARY KEY AUTOINCREMENT,
    nom              TEXT NOT NULL,
    prenom           TEXT NOT NULL,
    email            TEXT NOT NULL UNIQUE,
    pays             TEXT NOT NULL DEFAULT 'FR',
    ville            TEXT,
    date_inscription TEXT NOT NULL
);

-- ============================================================
-- TABLE 4 : commandes
-- ============================================================
CREATE TABLE IF NOT EXISTS commandes (
    id_commande   INTEGER PRIMARY KEY AUTOINCREMENT,
    id_client     INTEGER NOT NULL,
    date_commande TEXT NOT NULL,
    statut        TEXT NOT NULL DEFAULT 'validee'
                  CHECK(statut IN ('validee','annulee','remboursee')),
    montant_total REAL NOT NULL,
    FOREIGN KEY (id_client) REFERENCES clients(id_client)
);

-- ============================================================
-- TABLE 5 : commandes_produits (many-to-many)
-- ============================================================
CREATE TABLE IF NOT EXISTS commandes_produits (
    id_commande   INTEGER NOT NULL,
    id_produit    INTEGER NOT NULL,
    quantite      INTEGER NOT NULL DEFAULT 1,
    prix_unitaire REAL NOT NULL,
    PRIMARY KEY (id_commande, id_produit),
    FOREIGN KEY (id_commande) REFERENCES commandes(id_commande),
    FOREIGN KEY (id_produit)  REFERENCES produits(id_produit)
);

-- ============================================================
-- VUE : résumé des ventes par client
-- ============================================================
CREATE VIEW IF NOT EXISTS v_client_summary AS
SELECT
    c.id_client,
    c.prenom || ' ' || c.nom                       AS client_nom,
    c.pays,
    COUNT(DISTINCT co.id_commande)                  AS nb_commandes,
    SUM(co.montant_total)                           AS chiffre_affaires,
    MAX(co.date_commande)                           AS derniere_commande,
    CAST(julianday('now') - julianday(MAX(co.date_commande)) AS INTEGER) AS jours_depuis_achat
FROM clients c
JOIN commandes co ON c.id_client = co.id_client
WHERE co.statut = 'validee'
GROUP BY c.id_client, c.prenom, c.nom, c.pays;
