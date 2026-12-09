
import csv
import os
import random
import shutil
import sys

SOURCE = sys.argv[1] if len(sys.argv) > 1 else "data_complet"
CIBLE = sys.argv[2] if len(sys.argv) > 2 else "data_echantillon"
TAILLE = 20_000

os.makedirs(CIBLE, exist_ok=True)
random.seed(42)


def filtrer(nom, garder):
    """Lit SOURCE/nom.csv ligne par ligne (sans tout charger en mémoire) et
    écrit dans CIBLE/nom.csv les lignes pour lesquelles garder(ligne) est vrai."""
    n = 0
    with open(f"{SOURCE}/{nom}.csv", newline="", encoding="utf-8") as fe, \
         open(f"{CIBLE}/{nom}.csv", "w", newline="", encoding="utf-8") as fs:
        lecteur, ecrivain = csv.reader(fe), csv.writer(fs)
        ecrivain.writerow(next(lecteur))
        for ligne in lecteur:
            if garder(ligne):
                ecrivain.writerow(ligne)
                n += 1
    print(f"  {nom}.csv : {n} lignes")


# 1. Tirage au hasard des entreprises
with open(f"{SOURCE}/enterprise.csv", newline="", encoding="utf-8") as f:
    lecteur = csv.reader(f)
    next(lecteur)
    tous_les_numeros = [ligne[0] for ligne in lecteur]
entreprises = set(random.sample(tous_les_numeros, TAILLE))
print("Création de l'échantillon :")
filtrer("enterprise", lambda l: l[0] in entreprises)

# 2. Leurs établissements (colonne 2 = EnterpriseNumber)
etablissements = set()
def garder_etablissement(l):
    if l[2] in entreprises:
        etablissements.add(l[0])
        return True
    return False
filtrer("establishment", garder_etablissement)

# 3. Les tables liées (colonne 0 = EntityNumber : entreprise ou établissement)
entites = entreprises | etablissements
for nom in ["denomination", "address", "contact", "activity"]:
    filtrer(nom, lambda l: l[0] in entites)

# 4. La table des libellés, en entier
shutil.copy(f"{SOURCE}/code.csv", f"{CIBLE}/code.csv")
print("  code.csv : copiée en entier")
