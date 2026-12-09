-- ============================================================
-- TP 3 : Clients et commandes (MySQL)
-- Tables : client, commande, commande_ligne
-- Prerequis : avoir execute donnees.sql dans votre schema et
-- avoir selectionne ce schema (double-clic dessus, ou USE nom_du_schema;)
-- Pour executer une requete : placer le curseur dessus, Ctrl+Entree
--
-- ATTENTION : les questions 4, 6, 10, 11, 12, 13 et 14 MODIFIENT les tables.
-- Il faut les executer dans l'ordre. Pour tout remettre a zero,
-- relancer donnees.sql (il supprime puis recree les tables client,
-- commande et commande_ligne ; commande_category, creee a la question 12,
-- doit etre supprimee a la main : DROP TABLE IF EXISTS commande_category;)
--
-- Si Workbench affiche l'erreur 1175 (safe update mode) sur un UPDATE
-- ou un DELETE, executer d'abord la ligne ci-dessous :
SET SQL_SAFE_UPDATES = 0;
-- ============================================================


-- Question 1 : utilisateur "Muriel" avec le mot de passe "test11" (encode en SHA1)
-- Attendu : 1 ligne (id 11, Muriel Dupuis, Paris)
SELECT *
FROM client
WHERE prenom = 'Muriel'
  AND password = SHA1('test11');


-- Question 2 : produits presents sur plusieurs commandes
-- Attendu : 19 lignes (Produit 6D : 4 commandes, Produit 67 : 3, puis 17 produits a 2 commandes)
SELECT nom, COUNT(DISTINCT commande_id) AS nb_commandes
FROM commande_ligne
GROUP BY nom
HAVING COUNT(DISTINCT commande_id) > 1
ORDER BY nb_commandes DESC, nom;


-- Question 3 : idem + liste des identifiants des commandes associees
-- Attendu : 19 lignes, par ex. Produit 6D -> "23, 29, 40, 41" ; Produit 67 -> "15, 17, 26"
SELECT nom,
       COUNT(DISTINCT commande_id) AS nb_commandes,
       GROUP_CONCAT(DISTINCT commande_id ORDER BY commande_id SEPARATOR ', ') AS commandes
FROM commande_ligne
GROUP BY nom
HAVING COUNT(DISTINCT commande_id) > 1
ORDER BY nb_commandes DESC, nom;


-- Question 4 : enregistrer le prix total dans chaque ligne (quantite x prix unitaire)
-- Attendu : "120 row(s) affected". Ligne 1 : 3 x 49.57 = 148.71
UPDATE commande_ligne
SET prix_total = ROUND(quantite * prix_unitaire, 2);

-- Verification :
SELECT id, commande_id, quantite, prix_unitaire, prix_total
FROM commande_ligne
LIMIT 5;


-- Question 5 : montant total par commande, avec la date et le prenom/nom du client
-- Attendu : 48 lignes. Ex. commande 1 : 2019-01-01, Arnaude Vallee, 508.63
SELECT c.id AS commande_id,
       c.date_achat,
       cl.prenom,
       cl.nom,
       ROUND(SUM(l.prix_total), 2) AS montant_total
FROM commande c
JOIN client cl ON cl.id = c.client_id
JOIN commande_ligne l ON l.commande_id = c.id
GROUP BY c.id, c.date_achat, cl.prenom, cl.nom
ORDER BY c.id;


-- Question 6 : enregistrer le montant total de chaque commande dans cache_prix_total
-- Attendu : "48 row(s) affected". Commande 1 : 508.63 ; commande 2 : 370.7 ; commande 4 : 2090.18
UPDATE commande c
SET c.cache_prix_total = (
    SELECT ROUND(SUM(l.prix_total), 2)
    FROM commande_ligne l
    WHERE l.commande_id = c.id
);

-- Verification :
SELECT id, date_achat, cache_prix_total FROM commande ORDER BY id LIMIT 5;


-- Question 7 : montant global de toutes les commandes, pour chaque mois
-- Attendu : 2 lignes (2019-01 : 21259.57 ; 2019-02 : 18616.68)
SELECT YEAR(date_achat) AS annee,
       MONTH(date_achat) AS mois,
       ROUND(SUM(cache_prix_total), 2) AS montant_global
FROM commande
GROUP BY YEAR(date_achat), MONTH(date_achat)
ORDER BY annee, mois;


-- Question 8 : les 10 clients ayant le plus grand montant de commandes
-- Attendu : 10 lignes, en tete Valentin Vespasien (5988.18), Patrick Saunier (3695.36), Gustave Collin (3625.17)
SELECT cl.id, cl.prenom, cl.nom,
       ROUND(SUM(c.cache_prix_total), 2) AS montant_total
FROM client cl
JOIN commande c ON c.client_id = cl.id
GROUP BY cl.id, cl.prenom, cl.nom
ORDER BY montant_total DESC
LIMIT 10;


-- Question 9 : montant total des commandes pour chaque date
-- Attendu : 41 lignes (41 dates differentes). Ex. 2019-01-01 : 508.63 ; 2019-01-07 : 2090.18
SELECT date_achat,
       ROUND(SUM(cache_prix_total), 2) AS montant_total
FROM commande
GROUP BY date_achat
ORDER BY date_achat;


-- Question 10 : ajouter la colonne "category" (valeur numerique) a la table commande
-- Attendu : colonne category (tinyint unsigned, NULL pour l'instant)
ALTER TABLE commande
ADD COLUMN category TINYINT UNSIGNED NULL;

-- Verification :
SHOW COLUMNS FROM commande;


-- Question 11 : renseigner la categorie selon le montant
-- 1 : moins de 200 | 2 : de 200 a 500 | 3 : de 500 a 1000 | 4 : plus de 1000
-- Attendu : "48 row(s) affected"
-- Choix pour les bornes : 200 et 500 vont en categorie 2, 1000 va en categorie 3
-- (aucune commande ne tombe pile sur ces valeurs dans les donnees).
UPDATE commande
SET category = CASE
    WHEN cache_prix_total < 200  THEN 1
    WHEN cache_prix_total <= 500 THEN 2
    WHEN cache_prix_total <= 1000 THEN 3
    ELSE 4
END;

-- Verification (attendu : cat. 1 = 6 commandes, cat. 2 = 7, cat. 3 = 19, cat. 4 = 16) :
SELECT category, COUNT(*) AS nb_commandes,
       MIN(cache_prix_total) AS min_montant, MAX(cache_prix_total) AS max_montant
FROM commande
GROUP BY category
ORDER BY category;


-- Question 12 : creer la table commande_category (descriptif des categories)
-- Attendu : "0 row(s) affected"
CREATE TABLE commande_category (
    id TINYINT UNSIGNED NOT NULL,
    description VARCHAR(255) NOT NULL,
    PRIMARY KEY (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;


-- Question 13 : inserer les 4 descriptifs
-- Attendu : "4 row(s) affected"
INSERT INTO commande_category (id, description) VALUES
(1, 'Commande de moins de 200 €'),
(2, 'Commande de 200 € à 500 €'),
(3, 'Commande de plus de 500 € à 1 000 €'),
(4, 'Commande de plus de 1 000 €');

-- Verification :
SELECT * FROM commande_category;


-- Question 14 : supprimer les commandes (et leurs lignes) anterieures au 1er fevrier 2019
-- En 2 requetes : d'abord les lignes (elles dependent des commandes), puis les commandes.
-- Attendu : 58 lignes supprimees, puis 24 commandes supprimees.
-- Reste ensuite : 24 commandes et 62 lignes de commande.
DELETE FROM commande_ligne
WHERE commande_id IN (SELECT id FROM commande WHERE date_achat < '2019-02-01');

DELETE FROM commande
WHERE date_achat < '2019-02-01';

-- Verification :
SELECT (SELECT COUNT(*) FROM commande) AS nb_commandes,
       (SELECT COUNT(*) FROM commande_ligne) AS nb_lignes;
