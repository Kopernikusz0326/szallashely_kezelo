from datetime import date


class Foglalas:
    def __init__(self, szallashely_id, vendeg_neve, telefonszam, email, kezdet, vege):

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


class FoglalasTarolo:

    def __init__(self):
        self.foglalasok = []

    def hozzaad(self, foglalas):

        for elem in self.foglalasok:
            if elem.szallashely_id == foglalas.szallashely_id:
                if foglalas.kezdet < elem.vege and foglalas.vege > elem.kezdet:
                    raise ValueError("Erre az időszakra már van foglalás!")

        self.foglalasok.append(foglalas)

    def listaz(self):
        for foglalas in self.foglalasok:
            print(foglalas.vendeg_neve, foglalas.kezdet, foglalas.vege)