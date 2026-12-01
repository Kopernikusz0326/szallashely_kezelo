
import psycopg2

from modellek import Szallashely, Cim, Szalloda, Panzio, Camping
from adatbazis import adatbazis_kapcsolat, sql_lekerdezes


class SzallashelyTarolo(list):

    def __init__(self):
        super().__init__()

    def hozzaad(self, szallashely):
        if not isinstance(szallashely, Szallashely):
            raise ValueError("Csak szálláshely adható hozzá!")

        for elem in self:
            if elem.azonosito == szallashely.azonosito:
                raise ValueError("Ez az azonosító már létezik!")

        # Mentés az adatbázisba
        sikeres = self.mentes_adatbazisba(szallashely)

        if not sikeres:
            return False

        # Hozzáadás a memóriában tárolt listához
        self.append(szallashely)

        return True

    def torol(self, azonosito):
        for elem in self:
            if elem.azonosito == azonosito:

                conn = adatbazis_kapcsolat()

                if conn is None:
                    return False

                kurzor = None

                try:
                    kurzor = conn.cursor()

                    kurzor.execute(
                        "DELETE FROM szallashelyek WHERE id = %s",
                        (elem.db_id,)
                    )

                    if kurzor.rowcount == 0:
                        conn.rollback()
                        return False

                    conn.commit()

                    # Törlés a Python-listából is
                    self.remove(elem)

                    return True

                except psycopg2.Error as hiba:
                    conn.rollback()
                    print("Törlési hiba:", hiba)
                    return False

                finally:
                    if kurzor is not None:
                        kurzor.close()

                    conn.close()

        return False

    def keres(self, azonosito):
        for elem in self:
            if elem.azonosito == azonosito:
                return elem

        return None

    def listaz(self):
        for elem in self:
            print(elem)

    def modosit(self, azonosito, uj_szallashely):
        for i in range(len(self)):
            if self[i].azonosito == azonosito:
                self[i] = uj_szallashely
                return True

        return False

    def betoltes_adatbazisbol(self):
        """Szálláshelyek betöltése az adatbázisból."""

        sql = """
            SELECT
                s.id,
                s.azonosito,
                s.fajta,
                s.iranyitoszam,
                s.varos,
                s.utca,
                s.hazszam,
                s.tipus,
                e.alap_szobaar,
                e.csillagok,
                sz.wellness,
                p.reggeli,
                c.vizparti
            FROM szallashelyek s
            LEFT JOIN epitett_szallashelyek e
                ON s.id = e.szallashely_id
            LEFT JOIN szallodak sz
                ON s.id = sz.szallashely_id
            LEFT JOIN panzio p
                ON s.id = p.szallashely_id
            LEFT JOIN campingek c
                ON s.id = c.szallashely_id
            ORDER BY s.id
        """

        eredmeny = sql_lekerdezes(sql)

        if eredmeny is None:
            return False

        self.clear()

        for sor in eredmeny:
            db_id = sor[0]
            azonosito = sor[1]
            fajta = sor[2]

            cim = Cim(
                sor[3],
                sor[4],
                sor[5],
                sor[6]
            )

            tipus = sor[7]

            if tipus == "szálloda":
                szallashely = Szalloda(
                    azonosito,
                    fajta,
                    cim,
                    sor[8],
                    sor[9],
                    sor[10],
                    db_id
                )

            elif tipus == "panzió":
                szallashely = Panzio(
                    azonosito,
                    fajta,
                    cim,
                    sor[8],
                    sor[9],
                    sor[11],
                    db_id
                )

            elif tipus == "camping":
                szallashely = Camping(
                    azonosito,
                    fajta,
                    cim,
                    sor[12],
                    db_id
                )

            else:
                continue

            # Betöltéskor nem mentünk újra az adatbázisba!
            self.append(szallashely)

        return True

    def mentes_adatbazisba(self, szallashely):
        """Új szálláshely mentése a PostgreSQL-adatbázisba."""

        conn = adatbazis_kapcsolat()

        if conn is None:
            return False

        kurzor = None

        try:
            kurzor = conn.cursor()

            # Alapadatok mentése
            sql = """
                INSERT INTO szallashelyek
                (azonosito, fajta, iranyitoszam, varos, utca, hazszam, tipus)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                RETURNING id
            """

            kurzor.execute(sql, (
                szallashely.azonosito,
                szallashely.fajta,
                szallashely.cim.iranyitoszam,
                szallashely.cim.varos,
                szallashely.cim.utca,
                szallashely.cim.hazszam,
                szallashely.tipus
            ))

            db_id = kurzor.fetchone()[0]

            # Szálloda adatainak mentése
            if isinstance(szallashely, Szalloda):

                kurzor.execute("""
                    INSERT INTO epitett_szallashelyek
                    (szallashely_id, alap_szobaar, csillagok)
                    VALUES (%s, %s, %s)
                """, (
                    db_id,
                    szallashely.alap_szobaar,
                    szallashely.csillagok_szama
                ))

                kurzor.execute("""
                    INSERT INTO szallodak
                    (szallashely_id, wellness)
                    VALUES (%s, %s)
                """, (db_id, szallashely.wellness))

            # Panzió adatainak mentése
            elif isinstance(szallashely, Panzio):

                kurzor.execute("""
                    INSERT INTO epitett_szallashelyek
                    (szallashely_id, alap_szobaar, csillagok)
                    VALUES (%s, %s, %s)
                """, (
                    db_id,
                    szallashely.alap_szobaar,
                    szallashely.csillagok_szama
                ))

                kurzor.execute("""
                    INSERT INTO panzio
                    (szallashely_id, reggeli)
                    VALUES (%s, %s)
                """, (db_id, szallashely.reggeli))

            # Camping adatainak mentése
            elif isinstance(szallashely, Camping):

                kurzor.execute("""
                    INSERT INTO campingek
                    (szallashely_id, vizparti)
                    VALUES (%s, %s)
                """, (db_id, szallashely.vizparti))

            else:
                raise ValueError("Ismeretlen szálláshelytípus!")

            conn.commit()

            szallashely.db_id = db_id

            return True

        except (psycopg2.Error, ValueError) as hiba:
            conn.rollback()
            print("Mentési hiba:", hiba)
            return False

        finally:
            if kurzor is not None:
                kurzor.close()

            conn.close()
