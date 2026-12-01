
import psycopg2


def adatbazis_kapcsolat():
    try:
        conn = psycopg2.connect(
            host="localhost",
            database="szallashely_kezelo",
            user="postgres",
            password="162479",
            port="5432"
        )

        print("Sikeres adatbázis-kapcsolat!")
        return conn

    except psycopg2.Error as hiba:
        print("Adatbázis-kapcsolati hiba:", hiba)
        return None


def sql_vegrehajtas(sql, adatok=None):
    """SQL-parancs végrehajtása az adatbázisban."""

    conn = adatbazis_kapcsolat()

    if conn is None:
        return None

    try:
        kurzor = conn.cursor()

        kurzor.execute(sql, adatok)

        conn.commit()

        return kurzor

    except psycopg2.Error as hiba:
        conn.rollback()
        print("SQL végrehajtási hiba:", hiba)
        return None

    finally:
        conn.close()

kapcsolat = adatbazis_kapcsolat()


def sql_lekerdezes(sql, adatok=None):
    """Adatok lekérdezése a PostgreSQL-adatbázisból."""

    conn = adatbazis_kapcsolat()

    if conn is None:
        return None

    try:
        kurzor = conn.cursor()
        kurzor.execute(sql, adatok)

        eredmeny = kurzor.fetchall()

        kurzor.close()

        return eredmeny

    except psycopg2.Error as hiba:
        print("Adatbázis-lekérdezési hiba:", hiba)
        return None

    finally:
        conn.close()
