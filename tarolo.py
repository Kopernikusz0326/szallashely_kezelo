from modellek import Szallashely
from adatbazis import adatbazis_kapcsolat


class SzallashelyTarolo(list):

    def __init__(self):
        super().__init__()

    def hozzaad(self, szallashely):
        if not isinstance(szallashely, Szallashely):
            raise ValueError("Csak szálláshely adható hozzá!")

        for elem in self:
            if elem.azonosito == szallashely.azonosito:
                raise ValueError("Ez az azonosító már létezik!")

        self.append(szallashely)

    def torol(self, azonosito):
        for elem in self:
            if elem.azonosito == azonosito:
                self.remove(elem)
                return True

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