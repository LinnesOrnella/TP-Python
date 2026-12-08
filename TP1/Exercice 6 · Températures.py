temp = input("Température à convertir (ex. 45F, 102C) : ")

unite = temp[-1].upper()
valeur = float(temp[:-1])

if unite == "C":
    resultat = valeur * 9 / 5 + 32
    print("La température en Fahrenheit est de", round(resultat), "degrés.")
elif unite == "F":
    resultat = (valeur - 32) * 5 / 9
    print("La température en Celsius est de", round(resultat), "degrés.")
else:
    print("Unité inconnue : terminez par C ou F.")
