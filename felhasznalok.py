
import hashlib
import secrets
import hmac
import psycopg2

from adatbazis import adatbazis_kapcsolat


class Felhasznalo:
    def __init__(
        self,
        felhasznalonev,
        jelszo,
        jogosultsag="felhasznalo",
        db_id=None,
        so=None,
        jelszo_hash=None
    ):
        if not felhasznalonev.strip():
            raise ValueError("A felhasználónév nem lehet üres!")

        if not jelszo:
            raise ValueError("A jelszó nem lehet üres!")

        if jogosultsag not in ["admin", "felhasznalo"]:
            raise ValueError("Érvénytelen jogosultság!")

        self.felhasznalonev = felhasznalonev.strip()
        self.jogosultsag = jogosultsag
        self.db_id = db_id

        if so is None:
            self.so = secrets.token_hex(16)
            self.jelszo_hash = self.jelszo_titkositas(jelszo)
        else:
            self.so = so
            self.jelszo_hash = jelszo_hash

    def jelszo_titkositas(self, jelszo):
        """Biztonságos jelszóhash készítése PBKDF2 segítségével."""
        return hashlib.pbkdf2_hmac(
            "sha256",
            jelszo.encode("utf-8"),
            bytes.fromhex(self.so),
            600000
        ).hex()

    def jelszo_ellenorzes(self, jelszo):
        """Ellenőrzi a megadott jelszót."""
        uj_hash = self.jelszo_titkositas(jelszo)

        return hmac.compare_digest(self.jelszo_hash, uj_hash)

    def adatbazis_hash(self):
        """A só és a hash együttes tárolásához."""
        return f"{self.so}${self.jelszo_hash}"

    def __str__(self):
        return (
            f"Felhasználónév: {self.felhasznalonev}\n"
            f"Jogosultság: {self.jogosultsag}"
        )


class FelhasznaloTarolo:
    def __init__(self):
        self.felhasznalok = []

    def hozzaad(self, felhasznalo):
        if not isinstance(felhasznalo, Felhasznalo):
            raise ValueError("Csak felhasználó adható hozzá!")

        for elem in self.felhasznalok:
            if elem.felhasznalonev == felhasznalo.felhasznalonev:
                raise ValueError("Ez a felhasználónév már létezik!")

        if not self.mentes_adatbazisba(felhasznalo):
            return False

        self.felhasznalok.append(felhasznalo)
        return True

    def mentes_adatbazisba(self, felhasznalo):
        """Új felhasználó mentése PostgreSQL-adatbázisba."""
        conn = adatbazis_kapcsolat()

        if conn is None:
            return False

        cursor = None

        try:
            cursor = conn.cursor()

            cursor.execute(
                """
                INSERT INTO felhasznalok
                (felhasznalonev, jelszo_hash, jogosultsag)
                VALUES (%s, %s, %s)
                RETURNING id
                """,
                (
                    felhasznalo.felhasznalonev,
                    felhasznalo.adatbazis_hash(),
                    felhasznalo.jogosultsag
                )
            )

            felhasznalo.db_id = cursor.fetchone()[0]

            conn.commit()
            return True

        except psycopg2.Error as hiba:
            conn.rollback()
            print("Adatbázis-hiba a felhasználó mentésekor:", hiba)
            return False

        finally:
            if cursor:
                cursor.close()
            conn.close()

    def betoltes_adatbazisbol(self):
        """Felhasználók betöltése PostgreSQL-adatbázisból."""
        conn = adatbazis_kapcsolat()

        if conn is None:
            return False

        cursor = None

        try:
            cursor = conn.cursor()

            cursor.execute(
                """
                SELECT id, felhasznalonev, jelszo_hash, jogosultsag
                FROM felhasznalok
                ORDER BY id
                """
            )

            sorok = cursor.fetchall()
            betoltottak = []

            for sor in sorok:
                db_id, nev, tarolt_hash, jogosultsag = sor

                so, jelszo_hash = tarolt_hash.split("$", 1)

                felhasznalo = Felhasznalo(
                    nev,
                    "betolteshez_nem_hasznalt_jelszo",
                    jogosultsag,
                    db_id=db_id,
                    so=so,
                    jelszo_hash=jelszo_hash
                )

                betoltottak.append(felhasznalo)

            self.felhasznalok = betoltottak
            return True

        except (psycopg2.Error, ValueError) as hiba:
            print("Hiba a felhasználók betöltésekor:", hiba)
            return False

        finally:
            if cursor:
                cursor.close()
            conn.close()

    def torol(self, db_id):
        """Felhasználó törlése az adatbázisból."""
        felhasznalo = next(
            (elem for elem in self.felhasznalok if elem.db_id == db_id),
            None
        )

        if felhasznalo is None:
            return False

        conn = adatbazis_kapcsolat()

        if conn is None:
            return False

        cursor = None

        try:
            cursor = conn.cursor()

            cursor.execute(
                "DELETE FROM felhasznalok WHERE id = %s",
                (db_id,)
            )

            if cursor.rowcount == 0:
                conn.rollback()
                return False

            conn.commit()
            self.felhasznalok.remove(felhasznalo)

            return True

        except psycopg2.Error as hiba:
            conn.rollback()
            print("Adatbázis-hiba a felhasználó törlésekor:", hiba)
            return False

        finally:
            if cursor:
                cursor.close()
            conn.close()

    def bejelentkezes(self, felhasznalonev, jelszo):
        for elem in self.felhasznalok:
            if elem.felhasznalonev == felhasznalonev:
                if elem.jelszo_ellenorzes(jelszo):
                    return elem

        return None

    def keres(self, felhasznalonev):
        for elem in self.felhasznalok:
            if elem.felhasznalonev == felhasznalonev:
                return elem

        return None

    def listaz(self):
        for elem in self.felhasznalok:
            print(elem)
