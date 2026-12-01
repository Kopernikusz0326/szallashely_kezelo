
import psycopg2
from adatbazis import adatbazis_kapcsolat


class Ajanlat:

    def __init__(
        self,
        szallashely_id,
        kedvezmeny,
        ervenyes_tol,
        ervenyes_ig,
        db_id=None
    ):

        if kedvezmeny <= 0 or kedvezmeny > 100:
            raise ValueError("A kedvezmény 0 és 100 százalék között lehet!")

        if ervenyes_tol > ervenyes_ig:
            raise ValueError("Érvénytelen időszak!")

        self.szallashely_id = szallashely_id
        self.kedvezmeny = kedvezmeny
        self.ervenyes_tol = ervenyes_tol
        self.ervenyes_ig = ervenyes_ig
        self.db_id = db_id

    def ervenyes_e(self, mai_nap):
        return self.ervenyes_tol <= mai_nap <= self.ervenyes_ig

    def kedvezmenyes_ar(self, eredeti_ar):
        return eredeti_ar - (eredeti_ar * self.kedvezmeny / 100)


class AjanlatTarolo:

    def __init__(self):
        self.ajanlatok = []

    def hozzaad(self, ajanlat):

        sikeres = self.mentes_adatbazisba(ajanlat)

        if not sikeres:
            return False

        self.ajanlatok.append(ajanlat)

        return True

    def listaz(self):

        for ajanlat in self.ajanlatok:
            print(
                ajanlat.szallashely_id,
                ajanlat.kedvezmeny,
                ajanlat.ervenyes_tol,
                ajanlat.ervenyes_ig
            )

    def mentes_adatbazisba(self, ajanlat):
        """Ajánlat mentése a PostgreSQL-adatbázisba."""

        conn = adatbazis_kapcsolat()

        if conn is None:
            return False

        kurzor = None

        try:
            kurzor = conn.cursor()

            kurzor.execute("""
                INSERT INTO ajanlatok
                (szallashely_id, kedvezmeny, ervenyes_tol, ervenyes_ig)
                VALUES (%s, %s, %s, %s)
                RETURNING id
            """, (
                ajanlat.szallashely_id,
                ajanlat.kedvezmeny,
                ajanlat.ervenyes_tol,
                ajanlat.ervenyes_ig
            ))

            ajanlat.db_id = kurzor.fetchone()[0]

            conn.commit()

            return True

        except psycopg2.Error as hiba:
            conn.rollback()
            print("Ajánlat mentési hiba:", hiba)
            return False

        finally:
            if kurzor is not None:
                kurzor.close()

            conn.close()

    def betoltes_adatbazisbol(self):
        """Ajánlatok betöltése a PostgreSQL-adatbázisból."""

        conn = adatbazis_kapcsolat()

        if conn is None:
            return False

        kurzor = None

        try:
            kurzor = conn.cursor()

            kurzor.execute("""
                SELECT id, szallashely_id, kedvezmeny,
                       ervenyes_tol, ervenyes_ig
                FROM ajanlatok
                ORDER BY id
            """)

            eredmenyek = kurzor.fetchall()

            self.ajanlatok = []

            for sor in eredmenyek:

                ajanlat = Ajanlat(
                    szallashely_id=sor[1],
                    kedvezmeny=float(sor[2]),
                    ervenyes_tol=sor[3],
                    ervenyes_ig=sor[4],
                    db_id=sor[0]
                )

                self.ajanlatok.append(ajanlat)

            return True

        except psycopg2.Error as hiba:
            print("Ajánlatok betöltési hiba:", hiba)
            return False

        finally:
            if kurzor is not None:
                kurzor.close()

            conn.close()

    def torol(self, db_id):
        """Ajánlat törlése az adatbázisból és a listából."""

        ajanlat = None

        for elem in self.ajanlatok:
            if elem.db_id == db_id:
                ajanlat = elem
                break

        if ajanlat is None:
            return False

        conn = adatbazis_kapcsolat()

        if conn is None:
            return False

        kurzor = None

        try:
            kurzor = conn.cursor()

            kurzor.execute(
                "DELETE FROM ajanlatok WHERE id = %s",
                (db_id,)
            )

            if kurzor.rowcount == 0:
                conn.rollback()
                return False

            conn.commit()

            self.ajanlatok.remove(ajanlat)

            return True

        except psycopg2.Error as hiba:
            conn.rollback()
            print("Ajánlat törlési hiba:", hiba)
            return False

        finally:
            if kurzor is not None:
                kurzor.close()

            conn.close()
