import csv
from sqlalchemy import create_engine, ForeignKey, select, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, Session



class Base(DeclarativeBase):
    pass


class Artist(Base):
    __tablename__ = "artists"
    artist_id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]


class Album(Base):
    __tablename__ = "albums"
    album_id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str]
    artist_id: Mapped[int] = mapped_column(ForeignKey("artists.artist_id"))


class Genre(Base):
    __tablename__ = "genres"
    genre_id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]


class Track(Base):
    __tablename__ = "tracks"
    track_id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    album_id: Mapped[int | None] = mapped_column(ForeignKey("albums.album_id"))
    genre_id: Mapped[int | None] = mapped_column(ForeignKey("genres.genre_id"))
    composer: Mapped[str | None]
    milliseconds: Mapped[int]
    unit_price: Mapped[float]


class Playlist(Base):
    __tablename__ = "playlists"
    playlist_id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]


class PlaylistTrack(Base):
    __tablename__ = "playlist_track"
    playlist_id: Mapped[int] = mapped_column(ForeignKey("playlists.playlist_id"), primary_key=True)
    track_id: Mapped[int] = mapped_column(ForeignKey("tracks.track_id"), primary_key=True)


class InvoiceLine(Base):
    __tablename__ = "invoice_line"
    invoice_line_id: Mapped[int] = mapped_column(primary_key=True)
    invoice_id: Mapped[int]
    track_id: Mapped[int] = mapped_column(ForeignKey("tracks.track_id"))
    unit_price: Mapped[float]
    quantity: Mapped[int]



engine = create_engine("sqlite:///chinook.db")


def charger_csv(session, classe, fichier):
    with open(fichier, newline="", encoding="utf-8") as f:
        for ligne in csv.DictReader(f):
            valeurs = {cle: (val if val != "" else None) for cle, val in ligne.items()}
            session.add(classe(**valeurs))


def creer_base():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        charger_csv(session, Artist, "data/artists.csv")
        charger_csv(session, Genre, "data/genres.csv")
        charger_csv(session, Playlist, "data/playlists.csv")
        charger_csv(session, Album, "data/albums.csv")
        charger_csv(session, Track, "data/tracks.csv")
        charger_csv(session, PlaylistTrack, "data/playlist_track.csv")
        charger_csv(session, InvoiceLine, "data/invoice_line.csv")
        session.commit()



def question1_artistes_alphabetique():
    with Session(engine) as session:
        requete = select(Artist.name).order_by(Artist.name)
        return session.scalars(requete).all()

def question2_artistes_commencant_par_a():
    with Session(engine) as session:
        requete = select(Artist.name).where(Artist.name.like("A%")).order_by(Artist.name)
        return session.scalars(requete).all()

def question3_morceaux_plus_longs():
    with Session(engine) as session:
        minutes = (Track.milliseconds / 60000.0).label("minutes")
        requete = select(Track.name, minutes).order_by(Track.milliseconds.desc()).limit(10)
        return session.execute(requete).all()

def question4_morceaux_par_genre():
    with Session(engine) as session:
        nb = func.count(Track.track_id).label("nb")
        requete = (select(Genre.name, nb).join(Track, Track.genre_id == Genre.genre_id)
                   .group_by(Genre.genre_id).order_by(nb.desc()))
        return session.execute(requete).all()

def question5_duree_moyenne():
    with Session(engine) as session:
        return session.scalar(select(func.avg(Track.milliseconds) / 60000.0))

def question6_albums_queen():
    with Session(engine) as session:
        requete = (select(Album.title).join(Artist, Album.artist_id == Artist.artist_id)
                   .where(Artist.name == "Queen"))
        return session.scalars(requete).all()

def question7_artistes_plus_albums():
    with Session(engine) as session:
        nb = func.count(Album.album_id).label("nb")
        requete = (select(Artist.name, nb).join(Album, Album.artist_id == Artist.artist_id)
                   .group_by(Artist.artist_id).order_by(nb.desc()).limit(10))
        return session.execute(requete).all()

def question8_albums_plus_longs():
    with Session(engine) as session:
        duree = (func.sum(Track.milliseconds) / 60000.0).label("minutes")
        requete = (select(Album.title, duree).join(Track, Track.album_id == Album.album_id)
                   .group_by(Album.album_id).order_by(duree.desc()).limit(5))
        return session.execute(requete).all()

def question9_nb_morceaux_iron_maiden():
    with Session(engine) as session:
        requete = (select(func.count(Track.track_id))
                   .join(Album, Track.album_id == Album.album_id)
                   .join(Artist, Album.artist_id == Artist.artist_id)
                   .where(Artist.name == "Iron Maiden"))
        return session.scalar(requete)

def question10_morceaux_brazilian_music():
    with Session(engine) as session:
        requete = (select(Track.name)
                   .join(PlaylistTrack, PlaylistTrack.track_id == Track.track_id)
                   .join(Playlist, PlaylistTrack.playlist_id == Playlist.playlist_id)
                   .where(Playlist.name == "Brazilian Music"))
        return session.scalars(requete).all()

def question11_genres_plus_rentables():
    with Session(engine) as session:
        revenu = func.sum(InvoiceLine.unit_price * InvoiceLine.quantity).label("revenu")
        requete = (select(Genre.name, revenu)
                   .join(Track, Track.genre_id == Genre.genre_id)
                   .join(InvoiceLine, InvoiceLine.track_id == Track.track_id)
                   .group_by(Genre.genre_id).order_by(revenu.desc()).limit(5))
        return session.execute(requete).all()

def question12_artistes_plus_rentables():
    with Session(engine) as session:
        revenu = func.sum(InvoiceLine.unit_price * InvoiceLine.quantity).label("revenu")
        requete = (select(Artist.name, revenu)
                   .join(Album, Album.artist_id == Artist.artist_id)
                   .join(Track, Track.album_id == Album.album_id)
                   .join(InvoiceLine, InvoiceLine.track_id == Track.track_id)
                   .group_by(Artist.artist_id).order_by(revenu.desc()).limit(5))
        return session.execute(requete).all()


def afficher(titre, resultat):
    print("\n" + titre)
    if isinstance(resultat, list):
        for ligne in resultat:
            if isinstance(ligne, str):
                print("  -", ligne)
            else:
                print("  -", " | ".join(str(round(v, 2)) if isinstance(v, float) else str(v) for v in ligne))
    else:
        print("  ", round(resultat, 2) if isinstance(resultat, float) else resultat)


if __name__ == "__main__":
    creer_base()
    afficher("1. Artistes par ordre alphabétique", question1_artistes_alphabetique())
    afficher("2. Artistes commençant par A", question2_artistes_commencant_par_a())
    afficher("3. Les 10 morceaux les plus longs (minutes)", question3_morceaux_plus_longs())
    afficher("4. Nombre de morceaux par genre", question4_morceaux_par_genre())
    afficher("5. Durée moyenne d'un morceau (minutes)", question5_duree_moyenne())
    afficher("6. Albums de Queen", question6_albums_queen())
    afficher("7. Les 10 artistes avec le plus d'albums", question7_artistes_plus_albums())
    afficher("8. Les 5 albums les plus longs (minutes)", question8_albums_plus_longs())
    afficher("9. Nombre de morceaux d'Iron Maiden", question9_nb_morceaux_iron_maiden())
    afficher("10. Morceaux de la playlist Brazilian Music", question10_morceaux_brazilian_music())
    afficher("11. Les 5 genres qui rapportent le plus", question11_genres_plus_rentables())
    afficher("12. Les 5 artistes qui rapportent le plus", question12_artistes_plus_rentables())