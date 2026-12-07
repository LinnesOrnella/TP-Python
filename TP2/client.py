import socket

HOTE = "127.0.0.1"
PORT = 6000


def main():
    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        client.connect((HOTE, PORT))
    except ConnectionRefusedError:
        print("Connexion refusée : le serveur n'est pas lancé.")
        return

    fichier = client.makefile("r", encoding="utf-8", errors="replace")
    try:
        while True:
            ligne = fichier.readline()
            if ligne == "":
                break  # le serveur a fermé la connexion
            ligne = ligne.rstrip("\r\n")

            if ligne.endswith(">"):
                # C'est une invite : on l'affiche, on lit le clavier et on envoie la réponse
                reponse = input(ligne + " ")
                client.sendall((reponse + "\n").encode("utf-8"))
            else:
                # Ligne normale : on l'affiche simplement
                print(ligne)
    except (KeyboardInterrupt, EOFError):
        # Ctrl+C, Ctrl+D (Linux/macOS) ou Ctrl+Z puis Entrée (Windows)
        print()
    except (ConnectionResetError, BrokenPipeError):
        print("Connexion perdue avec le serveur.")
    finally:
        client.close()


if __name__ == "__main__":
    main()
