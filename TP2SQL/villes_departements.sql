

-- Question 1 : les 10 villes les plus peuplees en 2012
SELECT ville_nom, ville_population_2012
FROM villes_france_free
ORDER BY ville_population_2012 DESC
LIMIT 10;


-- Question 2 : les 50 villes ayant la plus faible superficie

SELECT ville_nom, ville_surface
FROM villes_france_free
ORDER BY ville_surface ASC
LIMIT 50;


-- Question 3 : departements d'outre-mer (code commencant par 97)

SELECT *
FROM departement
WHERE departement_code LIKE '97%';


-- Question 4 : les 10 villes les plus peuplees en 2012 avec leur departement

SELECT v.ville_nom, v.ville_population_2012, d.departement_nom
FROM villes_france_free v
JOIN departement d ON v.ville_departement = d.departement_code
ORDER BY v.ville_population_2012 DESC
LIMIT 10;


-- Question 5 : nom, code et nombre de communes par departement, du plus grand nombre au plus petit

SELECT d.departement_nom, d.departement_code, COUNT(*) AS nb_communes
FROM departement d
JOIN villes_france_free v ON v.ville_departement = d.departement_code
GROUP BY d.departement_code, d.departement_nom
ORDER BY nb_communes DESC;


-- Question 6 : les 10 plus grands departements en superficie

SELECT d.departement_nom, d.departement_code, ROUND(SUM(v.ville_surface), 2) AS superficie_totale
FROM departement d
JOIN villes_france_free v ON v.ville_departement = d.departement_code
GROUP BY d.departement_code, d.departement_nom
ORDER BY superficie_totale DESC
LIMIT 10;


-- Question 7 : nombre de villes dont le nom commence par "Saint"

SELECT COUNT(*) AS nb_villes_saint
FROM villes_france_free
WHERE ville_nom LIKE 'Saint%';




-- Question 8 : noms de villes utilises plusieurs fois, les plus frequents en premier

SELECT ville_nom, COUNT(*) AS nb_communes
FROM villes_france_free
GROUP BY ville_nom
HAVING COUNT(*) > 1
ORDER BY nb_communes DESC;


-- Question 9 : villes dont la superficie est superieure a la superficie moyenne

SELECT ville_nom, ville_surface
FROM villes_france_free
WHERE ville_surface > (SELECT AVG(ville_surface) FROM villes_france_free);


-- Question 10 : departements de plus de 2 millions d'habitants (population 2012)

SELECT d.departement_nom, d.departement_code, SUM(v.ville_population_2012) AS population_2012
FROM departement d
JOIN villes_france_free v ON v.ville_departement = d.departement_code
GROUP BY d.departement_code, d.departement_nom
HAVING SUM(v.ville_population_2012) > 2000000
ORDER BY population_2012 DESC;


-- Question 11 : remplacer les tirets par un espace pour les villes commencant par "SAINT-"


-- Mise a jour des noms 
UPDATE villes_france_free
SET ville_nom = REPLACE(ville_nom, '-', ' ')
WHERE ville_nom LIKE 'SAINT-%';

SELECT ville_nom FROM villes_france_free WHERE ville_nom LIKE 'SAINT-%';


