import socket
import sqlite3
import threading
from datetime import datetime

HOTE = "127.0.0.1"
PORT = 6000
MENU = "1 : écrire un message   2 : voir la conversation   3 : qui est là >"
FICHIER_DB = "chat.db"


verrou = threading.Lock()
conversation = []   
connectes = set()   


db = sqlite3.connect(FICHIER_DB, check_same_thread=False)
db.execute("CREATE TABLE IF NOT EXISTS conversation (id INTEGER PRIMARY KEY, ligne TEXT)")
db.commit()


def charger_conversation():
    """BONUS 1 : recharge la conversation enregistrée dans chat.db."""
    for (ligne,) in db.execute("SELECT ligne FROM conversation ORDER BY id"):
        conversation.append(ligne)


def ajouter(ligne):
    """Ajoute une ligne à la conversation, l'enregistre dans chat.db et l'affiche."""
    with verrou:
        conversation.append(ligne)
        db.execute("INSERT INTO conversation (ligne) VALUES (?)", (ligne,))
        db.commit()
    print(ligne)


def envoyer(conn, texte):
    """Envoie une ligne au client (en UTF-8, terminée par un retour à la ligne)."""
    conn.sendall((texte + "\n").encode("utf-8"))


def recevoir(fichier):
    """Lit une ligne envoyée par le client. Renvoie None si le client est parti."""
    ligne = fichier.readline()
    if ligne == "":
        return None
    return ligne.rstrip("\r\n")


def gerer_client(conn):
    """Discussion avec un client. Chaque client a son propre thread."""
    fichier = conn.makefile("r", encoding="utf-8", errors="replace")
    pseudo = None
    try:
        
        while pseudo is None:
            envoyer(conn, "Choisissez un pseudo >")
            reponse = recevoir(fichier)
            if reponse is None:
                return  
            reponse = reponse.strip()
            if reponse == "":
                envoyer(conn, "Pseudo invalide.")
                continue
            
            with verrou:
                deja_pris = reponse in connectes
                if not deja_pris:
                    connectes.add(reponse)
            if deja_pris:
                envoyer(conn, "Ce pseudo est déjà connecté.")
            else:
                pseudo = reponse

        envoyer(conn, "Bienvenue " + pseudo + " !")
        ajouter("*** " + pseudo + " s'est connecté(e)")

        # 2. Le menu, en boucle
        while True:
            envoyer(conn, MENU)
            choix = recevoir(fichier)
            if choix is None:
                break
            choix = choix.strip()

            if choix == "1":
                envoyer(conn, "Votre message >")
                message = recevoir(fichier)
                if message is None:
                    break
                
                message = message.rstrip(" >\t")
                if message == "":
                    envoyer(conn, "Message vide.")
                else:
                    heure = datetime.now().strftime("%H:%M")
                    ajouter("[" + heure + "] " + pseudo + " : " + message)
                    envoyer(conn, "Message envoyé.")

            elif choix == "2":
                with verrou:
                    copie = list(conversation)
                envoyer(conn, "--- conversation ---")
                if len(copie) == 0:
                    envoyer(conn, "(vide)")
                for ligne in copie:
                    envoyer(conn, ligne)
                envoyer(conn, "--- fin ---")

            elif choix == "3":
                
                with verrou:
                    presents = sorted(connectes)
                envoyer(conn, "--- connectés ---")
                for nom in presents:
                    envoyer(conn, nom)
                envoyer(conn, "--- fin ---")

            else:
                envoyer(conn, "Choix invalide.")

    except (ConnectionResetError, BrokenPipeError, OSError):
        pass  
    finally:
        if pseudo is not None:
            with verrou:
                connectes.discard(pseudo)  
            ajouter("*** " + pseudo + " s'est déconnecté(e)")
        conn.close()


def main():
    charger_conversation()

    serveur = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    serveur.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    serveur.bind((HOTE, PORT))
    serveur.listen()
    
    serveur.settimeout(1)
    print("Serveur en écoute sur " + HOTE + ":" + str(PORT))
    if conversation:
        print("(" + str(len(conversation)) + " lignes rechargées depuis " + FICHIER_DB + ")")

    try:
        while True:
            try:
                conn, adresse = serveur.accept()
            except socket.timeout:
                continue
            conn.settimeout(None)
            
            t = threading.Thread(target=gerer_client, args=(conn,), daemon=True)
            t.start()
    except KeyboardInterrupt:
        print("\nArrêt du serveur.")
    finally:
        serveur.close()
        db.close()


if __name__ == "__main__":
    main()
