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
