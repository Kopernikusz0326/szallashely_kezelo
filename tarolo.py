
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

        sikeres = self.mentes_adatbazisba(szallashely)

        if not sikeres:
            return False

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
        if not isinstance(uj_szallashely, Szallashely):
            raise ValueError("Csak szálláshelyre lehet módosítani!")

        for elem in self:
            if elem.azonosito == azonosito:

                # Az azonosító nem változhat
                for masik in self:
                    if masik is not elem and masik.azonosito == uj_szallashely.azonosito:
                        raise ValueError("Ez az azonosító már létezik!")

                uj_szallashely.db_id = elem.db_id

                sikeres = self.modositas_adatbazisban(
                    azonosito,
                    uj_szallashely
                )

                if not sikeres:
                    return False

                index = self.index(elem)
                self[index] = uj_szallashely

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

    def modositas_adatbazisban(self, azonosito, uj_szallashely):
        """Meglévő szálláshely módosítása az adatbázisban."""

        conn = adatbazis_kapcsolat()

        if conn is None:
            return False

        kurzor = None

        try:
            kurzor = conn.cursor()

            db_id = uj_szallashely.db_id

            # Alapadatok módosítása
            kurzor.execute("""
                UPDATE szallashelyek
                SET fajta = %s,
                    iranyitoszam = %s,
                    varos = %s,
                    utca = %s,
                    hazszam = %s
                WHERE id = %s AND azonosito = %s
            """, (
                uj_szallashely.fajta,
                uj_szallashely.cim.iranyitoszam,
                uj_szallashely.cim.varos,
                uj_szallashely.cim.utca,
                uj_szallashely.cim.hazszam,
                db_id,
                azonosito
            ))

            if kurzor.rowcount == 0:
                conn.rollback()
                return False

            # Szálloda módosítása
            if isinstance(uj_szallashely, Szalloda):

                kurzor.execute("""
                    UPDATE epitett_szallashelyek
                    SET alap_szobaar = %s,
                        csillagok = %s
                    WHERE szallashely_id = %s
                """, (
                    uj_szallashely.alap_szobaar,
                    uj_szallashely.csillagok_szama,
                    db_id
                ))

                kurzor.execute("""
                    UPDATE szallodak
                    SET wellness = %s
                    WHERE szallashely_id = %s
                """, (uj_szallashely.wellness, db_id))

            # Panzió módosítása
            elif isinstance(uj_szallashely, Panzio):

                kurzor.execute("""
                    UPDATE epitett_szallashelyek
                    SET alap_szobaar = %s,
                        csillagok = %s
                    WHERE szallashely_id = %s
                """, (
                    uj_szallashely.alap_szobaar,
                    uj_szallashely.csillagok_szama,
                    db_id
                ))

                kurzor.execute("""
                    UPDATE panzio
                    SET reggeli = %s
                    WHERE szallashely_id = %s
                """, (uj_szallashely.reggeli, db_id))

            # Camping módosítása
            elif isinstance(uj_szallashely, Camping):

                kurzor.execute("""
                    UPDATE campingek
                    SET vizparti = %s
                    WHERE szallashely_id = %s
                """, (uj_szallashely.vizparti, db_id))

            else:
                raise ValueError("Ismeretlen szálláshelytípus!")

            conn.commit()

            return True

        except (psycopg2.Error, ValueError) as hiba:
            conn.rollback()
            print("Módosítási hiba:", hiba)
            return False

        finally:
            if kurzor is not None:
                kurzor.close()

            conn.close()
