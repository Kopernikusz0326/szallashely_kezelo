
import psycopg2
from adatbazis import adatbazis_kapcsolat


class Foglalas:

    def __init__(
        self,
        szallashely_id,
        vendeg_neve,
        telefonszam,
        email,
        kezdet,
        vege,
        db_id=None
    ):

        if not vendeg_neve.strip():
            raise ValueError("A vendég neve nem lehet üres!")

        if not telefonszam.strip():
            raise ValueError("A telefonszám nem lehet üres!")

        if not email.strip():
            raise ValueError("Az e-mail-cím nem lehet üres!")

        if kezdet >= vege:
            raise ValueError("A foglalás vége későbbi legyen a kezdeténél!")

        self.szallashely_id = szallashely_id
        self.vendeg_neve = vendeg_neve
        self.telefonszam = telefonszam
        self.email = email
        self.kezdet = kezdet
        self.vege = vege
        self.db_id = db_id


class FoglalasTarolo:

    def __init__(self):
        self.foglalasok = []

    def ellenoriz_utkozest_adatbazisban(self, foglalas):
        """Ellenőrzi az átfedő foglalásokat az adatbázisban."""

        conn = adatbazis_kapcsolat()

        if conn is None:
            return None

        kurzor = None

        try:
            kurzor = conn.cursor()

            kurzor.execute("""
                SELECT EXISTS (
                    SELECT 1
                    FROM foglalasok
                    WHERE szallashely_id = %s
                    AND kezdet < %s
                    AND vege > %s
                )
            """, (
                foglalas.szallashely_id,
                foglalas.vege,
                foglalas.kezdet
            ))

            eredmeny = kurzor.fetchone()[0]

            return eredmeny

        except psycopg2.Error as hiba:
            print("Foglalási ütközés ellenőrzési hiba:", hiba)
            return None

        finally:
            if kurzor is not None:
                kurzor.close()

            conn.close()

    def hozzaad(self, foglalas):

        # Ellenőrzés a memóriában
        for elem in self.foglalasok:

            if elem.szallashely_id == foglalas.szallashely_id:

                if foglalas.kezdet < elem.vege and foglalas.vege > elem.kezdet:
                    raise ValueError("Erre az időszakra már van foglalás!")

        # Ellenőrzés az adatbázisban
        utkozes = self.ellenoriz_utkozest_adatbazisban(foglalas)

        if utkozes is None:
            return False

        if utkozes:
            raise ValueError("Erre az időszakra már van foglalás!")

        # Mentés az adatbázisba
        sikeres = self.mentes_adatbazisba(foglalas)

        if not sikeres:
            return False

        self.foglalasok.append(foglalas)

        return True

    def listaz(self, kezdet=None, vege=None):

        if (kezdet is None) != (vege is None):
            raise ValueError("Mindkét dátumot meg kell adni!")

        if kezdet is not None:

            if kezdet >= vege:
                raise ValueError("A kezdő dátumnak korábbinak kell lennie!")

        for foglalas in self.foglalasok:

            if kezdet is not None:

                if foglalas.kezdet >= vege or foglalas.vege <= kezdet:
                    continue

            print(
                foglalas.vendeg_neve,
                foglalas.kezdet,
                foglalas.vege
            )

    def mentes_adatbazisba(self, foglalas):
        """Foglalás mentése a PostgreSQL-adatbázisba."""

        conn = adatbazis_kapcsolat()

        if conn is None:
            return False

        kurzor = None

        try:
            kurzor = conn.cursor()

            kurzor.execute("""
                INSERT INTO foglalasok
                (szallashely_id, vendeg_neve, telefonszam,
                 email, kezdet, vege)
                VALUES (%s, %s, %s, %s, %s, %s)
                RETURNING id
            """, (
                foglalas.szallashely_id,
                foglalas.vendeg_neve,
                foglalas.telefonszam,
                foglalas.email,
                foglalas.kezdet,
                foglalas.vege
            ))

            db_id = kurzor.fetchone()[0]

            conn.commit()

            foglalas.db_id = db_id

            return True

        except psycopg2.Error as hiba:
            conn.rollback()
            print("Foglalás mentési hiba:", hiba)
            return False

        finally:
            if kurzor is not None:
                kurzor.close()

            conn.close()

    def betoltes_adatbazisbol(self):
        """Foglalások betöltése a PostgreSQL-adatbázisból."""

        conn = adatbazis_kapcsolat()

        if conn is None:
            return False

        kurzor = None

        try:
            kurzor = conn.cursor()

            kurzor.execute("""
                SELECT id, szallashely_id, vendeg_neve,
                       telefonszam, email, kezdet, vege
                FROM foglalasok
                ORDER BY id
            """)

            eredmenyek = kurzor.fetchall()

            self.foglalasok = []

            for sor in eredmenyek:

                foglalas = Foglalas(
                    szallashely_id=sor[1],
                    vendeg_neve=sor[2],
                    telefonszam=sor[3],
                    email=sor[4],
                    kezdet=sor[5],
                    vege=sor[6],
                    db_id=sor[0]
                )

                self.foglalasok.append(foglalas)

            return True

        except psycopg2.Error as hiba:
            print("Foglalások betöltési hiba:", hiba)
            return False

        finally:
            if kurzor is not None:
                kurzor.close()

            conn.close()

    def torol(self, db_id):
        """Foglalás törlése az adatbázisból és a listából."""

        foglalas = None

        for elem in self.foglalasok:

            if elem.db_id == db_id:
                foglalas = elem
                break

        if foglalas is None:
            return False

        conn = adatbazis_kapcsolat()

        if conn is None:
            return False

        kurzor = None

        try:
            kurzor = conn.cursor()

            kurzor.execute(
                "DELETE FROM foglalasok WHERE id = %s",
                (db_id,)
            )

            if kurzor.rowcount == 0:
                conn.rollback()
                return False

            conn.commit()

            self.foglalasok.remove(foglalas)

            return True

        except psycopg2.Error as hiba:
            conn.rollback()
            print("Foglalás törlési hiba:", hiba)
            return False

        finally:
            if kurzor is not None:
                kurzor.close()

            conn.close()
