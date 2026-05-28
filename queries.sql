-- ============================================================
-- Requêtes SQL - Projet Final Algo & BDD
-- MSc2 Manager Data Marketing - 2026 (SQLite)
-- ============================================================

-- ============================================================
-- REQUÊTE 1 : Top 10 clients par chiffre d'affaires
-- WHERE + ORDER BY + LIMIT
-- ============================================================
SELECT
    c.id_client,
    c.prenom || ' ' || c.nom AS client,
    c.pays,
    COUNT(co.id_commande)    AS nb_commandes,
    SUM(co.montant_total)    AS ca_total
FROM clients c
JOIN commandes co ON c.id_client = co.id_client
WHERE co.statut = 'validee'
GROUP BY c.id_client, c.prenom, c.nom, c.pays
ORDER BY ca_total DESC
LIMIT 10;

-- ============================================================
-- REQUÊTE 2 : CA par catégorie avec filtre (HAVING)
-- GROUP BY + HAVING
-- ============================================================
SELECT
    cat.nom                              AS categorie,
    COUNT(DISTINCT cp.id_commande)       AS nb_commandes,
    SUM(cp.quantite * cp.prix_unitaire)  AS ca_categorie
FROM categories cat
JOIN produits p              ON cat.id_categorie = p.id_categorie
JOIN commandes_produits cp   ON p.id_produit = cp.id_produit
JOIN commandes co            ON cp.id_commande = co.id_commande
WHERE co.statut = 'validee'
GROUP BY cat.id_categorie, cat.nom
HAVING ca_categorie > 200
ORDER BY ca_categorie DESC;

-- ============================================================
-- REQUÊTE 3 : Détail des ventes (jointure 4 tables)
-- JOIN 4 tables + WHERE + ORDER BY
-- ============================================================
SELECT
    co.id_commande,
    co.date_commande,
    c.prenom || ' ' || c.nom AS client,
    c.pays,
    p.nom                    AS produit,
    cat.nom                  AS categorie,
    cp.quantite,
    cp.prix_unitaire,
    (cp.quantite * cp.prix_unitaire) AS sous_total
FROM commandes co
JOIN clients c               ON co.id_client = c.id_client
JOIN commandes_produits cp   ON co.id_commande = cp.id_commande
JOIN produits p              ON cp.id_produit = p.id_produit
JOIN categories cat          ON p.id_categorie = cat.id_categorie
WHERE co.statut = 'validee'
  AND co.date_commande >= '2025-01-01'
ORDER BY co.date_commande DESC;

-- ============================================================
-- REQUÊTE 4 : CTE - métriques RFM brutes par client
-- CTE + calcul recence/fréquence/montant
-- ============================================================
WITH rfm_raw AS (
    SELECT
        c.id_client,
        c.prenom || ' ' || c.nom                                         AS client,
        c.pays,
        CAST(julianday('now') - julianday(MAX(co.date_commande)) AS INTEGER) AS recence,
        COUNT(co.id_commande)                                             AS frequence,
        ROUND(SUM(co.montant_total), 2)                                   AS montant
    FROM clients c
    JOIN commandes co ON c.id_client = co.id_client
    WHERE co.statut = 'validee'
    GROUP BY c.id_client, c.prenom, c.nom, c.pays
)
SELECT *
FROM rfm_raw
ORDER BY montant DESC;

-- ============================================================
-- REQUÊTE 5 : Clients dont le CA dépasse la moyenne
-- SOUS-REQUÊTE
-- ============================================================
SELECT
    c.prenom || ' ' || c.nom AS client,
    c.pays,
    SUM(co.montant_total)    AS ca_client
FROM clients c
JOIN commandes co ON c.id_client = co.id_client
WHERE co.statut = 'validee'
GROUP BY c.id_client, c.prenom, c.nom, c.pays
HAVING ca_client > (
    SELECT AVG(total_par_client)
    FROM (
        SELECT SUM(montant_total) AS total_par_client
        FROM commandes
        WHERE statut = 'validee'
        GROUP BY id_client
    )
)
ORDER BY ca_client DESC;

-- ============================================================
-- REQUÊTE 6 : Top produits vendus
-- GROUP BY + ORDER BY + LIMIT
-- ============================================================
SELECT
    p.nom             AS produit,
    cat.nom           AS categorie,
    SUM(cp.quantite)  AS quantite_vendue,
    SUM(cp.quantite * cp.prix_unitaire) AS revenus
FROM produits p
JOIN categories cat          ON p.id_categorie = cat.id_categorie
JOIN commandes_produits cp   ON p.id_produit = cp.id_produit
JOIN commandes co            ON cp.id_commande = co.id_commande
WHERE co.statut = 'validee'
GROUP BY p.id_produit, p.nom, cat.nom
ORDER BY quantite_vendue DESC
LIMIT 10;

-- ============================================================
-- REQUÊTE 7 : Utilisation de la vue v_client_summary
-- ============================================================
SELECT *
FROM v_client_summary
WHERE jours_depuis_achat <= 180
  AND nb_commandes >= 2
ORDER BY chiffre_affaires DESC;

-- ============================================================
-- REQUÊTE 8 : Distribution des segments par pays (via rfm_scores)
-- ============================================================
SELECT
    pays,
    segment,
    COUNT(*) AS nb_clients
FROM rfm_scores
GROUP BY pays, segment
ORDER BY pays, nb_clients DESC;
