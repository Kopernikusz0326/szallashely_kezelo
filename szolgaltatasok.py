from modellek import EpitettSzallashely


class SzallashelySzolgaltatasok:

    def __init__(self, szallashelyek):
        self.szallashelyek = szallashelyek

    def statisztikak(self):
        """A szálláshelyek alapvető statisztikáinak elkészítése."""

        tipusok = {}
        epitett_ar = []

        for szallashely in self.szallashelyek:

            tipus = szallashely.tipus

            if tipus not in tipusok:
                tipusok[tipus] = 0

            tipusok[tipus] += 1

            if isinstance(szallashely, EpitettSzallashely):
                epitett_ar.append(szallashely.aktualis_ar())

        print("\n--- SZÁLLÁSHELY STATISZTIKÁK ---")

        print("\nSzálláshelyek típusonként:")
        for tipus, darab in tipusok.items():
            print(tipus, ":", darab)

        if epitett_ar:
            atlag = sum(epitett_ar) / len(epitett_ar)
            print("\nÉpített szálláshelyek átlagos szobaára:", round(atlag, 2), "Ft")
        else:
            print("\nNincs épített szálláshely.")

        if tipusok:
            leggyakoribb = max(tipusok, key=tipusok.get)
            print("Leggyakoribb szálláshely típus:", leggyakoribb)

    def varos_szerinti_darabszam(self, varos):
        """Megszámolja a megadott város szálláshelyeit."""

        darab = 0

        for szallashely in self.szallashelyek:
            if szallashely.cim.varos.lower() == varos.lower():
                darab += 1

        return darab

    def szures(self, feltetel, ertek):
        """Szálláshelyek szűrése azonosító vagy fajta alapján."""

        szuresi_feltetelek = {
            "azonosito": "azonosito",
            "fajta": "fajta"
        }

        if feltetel not in szuresi_feltetelek:
            raise ValueError("Érvénytelen szűrési feltétel!")

        eredmeny = []

        for szallashely in self.szallashelyek:
            adat = getattr(szallashely, szuresi_feltetelek[feltetel])

            if adat.lower() == ertek.lower():
                eredmeny.append(szallashely)

        return eredmeny

    def rendezes(self, szempont):
        """Szálláshelyek rendezése azonosító vagy fajta alapján."""

        rendezesi_szempontok = ["azonosito", "fajta"]

        if szempont not in rendezesi_szempontok:
            raise ValueError("Érvénytelen rendezési szempont!")

        return sorted(
            self.szallashelyek,
            key=lambda szallashely: getattr(szallashely, szempont)
        )