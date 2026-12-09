import csv
import sys
from datetime import date, datetime

from sqlalchemy import (create_engine, ForeignKey, Index, String, Date,
                        select, func, insert, text, exists, and_)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, Session


DOSSIER = sys.argv[1] if len(sys.argv) > 1 else "data_echantillon"
engine = create_engine(f"sqlite:///kbo_{DOSSIER}.db")




class Base(DeclarativeBase):
    pass


class Enterprise(Base):
    __tablename__ = "enterprise"
    enterprise_number: Mapped[str] = mapped_column(String, primary_key=True)
    status: Mapped[str | None]
    juridical_situation: Mapped[str | None]
    type_of_enterprise: Mapped[str | None]
    juridical_form: Mapped[str | None]
    juridical_form_cac: Mapped[str | None]
    start_date: Mapped[date | None] = mapped_column(Date)


class Establishment(Base):
    __tablename__ = "establishment"
    establishment_number: Mapped[str] = mapped_column(String, primary_key=True)
    start_date: Mapped[date | None] = mapped_column(Date)
    enterprise_number: Mapped[str] = mapped_column(
        ForeignKey("enterprise.enterprise_number"), index=True)


class Denomination(Base):
    __tablename__ = "denomination"
    id: Mapped[int] = mapped_column(primary_key=True)
    entity_number: Mapped[str] = mapped_column(index=True)
    language: Mapped[str | None]
    type_of_denomination: Mapped[str | None]
    denomination: Mapped[str | None]


class Address(Base):
    __tablename__ = "address"
    id: Mapped[int] = mapped_column(primary_key=True)
    entity_number: Mapped[str] = mapped_column(index=True)
    type_of_address: Mapped[str | None]
    country_nl: Mapped[str | None]
    country_fr: Mapped[str | None]
    zipcode: Mapped[str | None]
    municipality_nl: Mapped[str | None]
    municipality_fr: Mapped[str | None]
    street_nl: Mapped[str | None]
    street_fr: Mapped[str | None]
    house_number: Mapped[str | None]
    box: Mapped[str | None]
    extra_address_info: Mapped[str | None]
    date_striking_off: Mapped[date | None] = mapped_column(Date)


class Contact(Base):
    __tablename__ = "contact"
    id: Mapped[int] = mapped_column(primary_key=True)
    entity_number: Mapped[str] = mapped_column(index=True)
    entity_contact: Mapped[str | None]
    contact_type: Mapped[str | None]
    value: Mapped[str | None]


class Activity(Base):
    __tablename__ = "activity"
    id: Mapped[int] = mapped_column(primary_key=True)
    entity_number: Mapped[str] = mapped_column(index=True)
    activity_group: Mapped[str | None]
    nace_version: Mapped[str | None]
    nace_code: Mapped[str | None]   
    classification: Mapped[str | None]


class Code(Base):
    __tablename__ = "code"
    category: Mapped[str] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(primary_key=True)
    language: Mapped[str] = mapped_column(primary_key=True)
    description: Mapped[str | None]


# ---------- 2. Création des tables et chargement par lots ----------

COLONNES = {
    "EnterpriseNumber": "enterprise_number", "EstablishmentNumber": "establishment_number",
    "EntityNumber": "entity_number", "Status": "status",
    "JuridicalSituation": "juridical_situation", "TypeOfEnterprise": "type_of_enterprise",
    "JuridicalForm": "juridical_form", "JuridicalFormCAC": "juridical_form_cac",
    "StartDate": "start_date", "Language": "language",
    "TypeOfDenomination": "type_of_denomination", "Denomination": "denomination",
    "TypeOfAddress": "type_of_address", "CountryNL": "country_nl", "CountryFR": "country_fr",
    "Zipcode": "zipcode", "MunicipalityNL": "municipality_nl", "MunicipalityFR": "municipality_fr",
    "StreetNL": "street_nl", "StreetFR": "street_fr", "HouseNumber": "house_number",
    "Box": "box", "ExtraAddressInfo": "extra_address_info", "DateStrikingOff": "date_striking_off",
    "EntityContact": "entity_contact", "ContactType": "contact_type", "Value": "value",
    "ActivityGroup": "activity_group", "NaceVersion": "nace_version", "NaceCode": "nace_code",
    "Classification": "classification", "Category": "category", "Code": "code",
    "Description": "description",
}
COLONNES_DATE = {"start_date", "date_striking_off"}
TAILLE_LOT = 10_000


def convertir(colonne, valeur):
    if valeur == "":
        return None
    if colonne in COLONNES_DATE:
        return datetime.strptime(valeur, "%d-%m-%Y").date()   
    return valeur


def charger_csv(classe, fichier):
    """Charge un CSV par lots de TAILLE_LOT lignes (un seul INSERT par lot)."""
    total = 0
    with open(f"{DOSSIER}/{fichier}", newline="", encoding="utf-8") as f, engine.begin() as conn:
        lot = []
        for ligne in csv.DictReader(f):
            lot.append({COLONNES[k]: convertir(COLONNES[k], v) for k, v in ligne.items()})
            if len(lot) == TAILLE_LOT:
                conn.execute(insert(classe), lot)
                total += len(lot)
                lot = []
        if lot:
            conn.execute(insert(classe), lot)
            total += len(lot)
    print(f"  {fichier} : {total} lignes")


def creer_base():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    print("Chargement des données :")
    charger_csv(Code, "code.csv")
    charger_csv(Enterprise, "enterprise.csv")
    charger_csv(Establishment, "establishment.csv")
    charger_csv(Denomination, "denomination.csv")
    charger_csv(Address, "address.csv")
    charger_csv(Contact, "contact.csv")
    charger_csv(Activity, "activity.csv")


# ----------  Vérification que l'échantillon est bien choisi ----------

def verifier_relations():
    """Contrôles : aucune ligne orpheline, et les relations existent bien dans les données."""
    with Session(engine) as session:
        total = session.scalar(select(func.count()).select_from(Enterprise))
        entites = (select(Enterprise.enterprise_number)
                   .union(select(Establishment.establishment_number))).subquery()
        controles = {}
        # 1. Lignes orphelines (qui pointent vers une entreprise/un établissement absent)
        controles["Établissements sans entreprise"] = session.scalar(
            select(func.count()).select_from(Establishment)
            .where(Establishment.enterprise_number.not_in(select(Enterprise.enterprise_number))))
        for classe in [Denomination, Address, Contact, Activity]:
            controles[f"Lignes orphelines dans {classe.__tablename__}"] = session.scalar(
                select(func.count()).select_from(classe)
                .where(classe.entity_number.not_in(select(entites.c[0]))))
        # 2. Part des entreprises qui ont des données liées
        for nom, classe in [("une dénomination", Denomination), ("une adresse", Address),
                            ("un contact", Contact), ("une activité", Activity)]:
            n = session.scalar(select(func.count(func.distinct(classe.entity_number)))
                               .where(classe.entity_number.in_(select(Enterprise.enterprise_number))))
            controles[f"Entreprises avec {nom}"] = f"{n} / {total} ({100 * n / total:.0f} %)"
        n = session.scalar(select(func.count(func.distinct(Establishment.enterprise_number))))
        controles["Entreprises avec au moins un établissement"] = f"{n} / {total} ({100 * n / total:.0f} %)"
    return controles


# ---------- 3. Les questions ----------

def q1_sieges_bruxelles():
    """Entreprises dont le siège (REGO) est à Bruxelles, avec leur dénomination officielle en français."""
    nom_fr = and_(Denomination.entity_number == Enterprise.enterprise_number,
                  Denomination.type_of_denomination == "001",   # 001 = dénomination officielle
                  Denomination.language == "1")                 # 1 = français
    requete = (select(Enterprise.enterprise_number, Denomination.denomination)
               .join(Address, Address.entity_number == Enterprise.enterprise_number)
               .outerjoin(Denomination, nom_fr)
               .where(Address.type_of_address == "REGO", Address.municipality_fr == "Bruxelles")
               .order_by(Enterprise.enterprise_number))
    with Session(engine) as session:
        return session.execute(requete).all()


def q2_actives_centenaires_sans_telephone():
    """Entreprises actives, créées il y a plus de 100 ans, sans aucun numéro de téléphone."""
    aujourdhui = date.today()
    il_y_a_100_ans = aujourdhui.replace(year=aujourdhui.year - 100, day=min(aujourdhui.day, 28))
    a_un_telephone = exists().where(Contact.entity_number == Enterprise.enterprise_number,
                                    Contact.contact_type == "TEL")
    requete = (select(Enterprise.enterprise_number, Enterprise.start_date)
               .where(Enterprise.status == "AC",
                      Enterprise.start_date < il_y_a_100_ans,
                      ~a_un_telephone)
               .order_by(Enterprise.start_date))
    with Session(engine) as session:
        return session.execute(requete).all()


def q3_plus_d_etablissements():
    """Les 10 entreprises qui ont le plus d'établissements."""
    nb = func.count(Establishment.establishment_number).label("nb")
    requete = (select(Establishment.enterprise_number, nb)
               .group_by(Establishment.enterprise_number)
               .order_by(nb.desc())
               .limit(10))
    with Session(engine) as session:
        return session.execute(requete).all()


def q4_formes_juridiques_actives():
    """Nombre d'entreprises actives par forme juridique (libellé en français)."""
    nb = func.count(Enterprise.enterprise_number).label("nb")
    requete = (select(Code.description, nb)
               .join(Code, and_(Code.category == "JuridicalForm",
                                Code.code == Enterprise.juridical_form,
                                Code.language == "FR"))
               .where(Enterprise.status == "AC")
               .group_by(Code.description)
               .order_by(nb.desc()))
    with Session(engine) as session:
        return session.execute(requete).all()


def code_restauration_service_complet():
    """Étape préalable à la question 5 : retrouver le code NACE 2025 dans la table code."""
    requete = select(Code.code).where(Code.category == "Nace2025",
                                      Code.language == "FR",
                                      Code.description == "Restauration à service complet")
    with Session(engine) as session:
        return session.scalar(requete)


def requete_q5():
    code = code_restauration_service_complet()
    nom = (select(Denomination.denomination)
           .where(Denomination.entity_number == Enterprise.enterprise_number,
                  Denomination.type_of_denomination == "001")
           .limit(1).scalar_subquery())
    return (select(Enterprise.enterprise_number, nom.label("denomination"))
            .join(Activity, Activity.entity_number == Enterprise.enterprise_number)
            .where(Activity.classification == "MAIN",
                   Activity.nace_version == "2025",
                   Activity.nace_code == code)
            .distinct()
            .order_by(Enterprise.enterprise_number))


def q5_restaurants_service_complet():
    """Entreprises dont l'activité principale (MAIN, NACE 2025) est la restauration à service complet."""
    with Session(engine) as session:
        return session.execute(requete_q5()).all()


def q6_index_nace_code():
    """Plan d'exécution de la requête 5, avant puis après l'index sur activity.nace_code."""
    index = Index("ix_activity_nace_code", Activity.nace_code)
    sql = str(requete_q5().compile(engine, compile_kwargs={"literal_binds": True}))
    with engine.begin() as conn:
        index.drop(conn, checkfirst=True)
        avant = [ligne[-1] for ligne in conn.execute(text("EXPLAIN QUERY PLAN " + sql))]
        index.create(conn)
        apres = [ligne[-1] for ligne in conn.execute(text("EXPLAIN QUERY PLAN " + sql))]
    return avant, apres


# ---------- 4. Affichage ----------

def afficher(titre, resultat, max_lignes=15):
    print("\n" + titre)
    if isinstance(resultat, list):
        print(f"  ({len(resultat)} résultats)")
        for ligne in resultat[:max_lignes]:
            print("  -", " | ".join(str(v) for v in ligne))
        if len(resultat) > max_lignes:
            print("  ...")
    else:
        print("  ", resultat)


if __name__ == "__main__":
    print("Données utilisées :", DOSSIER)
    creer_base()
    print("\nVérification des relations :")
    for controle, valeur in verifier_relations().items():
        print(f"  {controle} : {valeur}")
    afficher("1. Sièges à Bruxelles (dénomination officielle FR)", q1_sieges_bruxelles())
    afficher("2. Actives, plus de 100 ans, sans téléphone", q2_actives_centenaires_sans_telephone())
    afficher("3. Les 10 entreprises avec le plus d'établissements", q3_plus_d_etablissements())
    afficher("4. Entreprises actives par forme juridique", q4_formes_juridiques_actives(), max_lignes=50)
    print("\n5. Code NACE 2025 « Restauration à service complet » :", code_restauration_service_complet())
    afficher("5. Restaurants à service complet (activité principale)", q5_restaurants_service_complet())
    avant, apres = q6_index_nace_code()
    print("\n6. Plan d'exécution de la requête 5")
    print("  AVANT l'index :")
    for etape in avant:
        print("   ", etape)
    print("  APRÈS l'index :")
    for etape in apres:
        print("   ", etape)
