from datetime import datetime


class Naplozas:

    def __init__(self, fajlnev="program_naplo.txt"):
        self.fajlnev = fajlnev

    def naplo_iras(self, uzenet):
        """Üzenet mentése a naplófájlba időponttal."""

        idopont = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        with open(self.fajlnev, "a", encoding="utf-8") as fajl:
            fajl.write(f"[{idopont}] {uzenet}\n")

    def program_indul(self):
        self.naplo_iras("A program elindult.")

    def program_leall(self):
        self.naplo_iras("A program leállt.")

    def adatbazis_hiba(self, hiba):
        self.naplo_iras(f"Adatbázis-hiba: {hiba}")

    def hibas_bemenet(self, hiba):
        self.naplo_iras(f"Hibás felhasználói bemenet: {hiba}")