
import hashlib
import secrets


class Felhasznalo:
    def __init__(self, felhasznalonev, jelszo, jogosultsag="felhasznalo"):

        if not felhasznalonev.strip():
            raise ValueError("A felhasználónév nem lehet üres!")

        if not jelszo:
            raise ValueError("A jelszó nem lehet üres!")

        if jogosultsag not in ["admin", "felhasznalo"]:
            raise ValueError("Érvénytelen jogosultság!")

        self.felhasznalonev = felhasznalonev.strip()
        self.jogosultsag = jogosultsag

        # Véletlenszerű só készítése a jelszó hash-eléséhez
        self.so = secrets.token_hex(16)
        self.jelszo_hash = self.jelszo_titkositas(jelszo)

    def jelszo_titkositas(self, jelszo):
        """A jelszó hash értékének előállítása."""
        adat = self.so + jelszo
        return hashlib.sha256(adat.encode()).hexdigest()

    def jelszo_ellenorzes(self, jelszo):
        """Ellenőrzi, hogy a megadott jelszó helyes-e."""
        return self.jelszo_hash == self.jelszo_titkositas(jelszo)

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

        self.felhasznalok.append(felhasznalo)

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
