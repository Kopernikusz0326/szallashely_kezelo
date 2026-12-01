
"""
02 - MODELLEK

A szálláshely-kezelő alkalmazás osztályai.
"""


# --------------------------------------------------
# 1. SZÁLLÁSHELYEK LEHETSÉGES FAJTÁI
# --------------------------------------------------

FAJTAK = ["üzleti", "sport", "gyógy", "egyéb"]


# --------------------------------------------------
# 2. CÍM OSZTÁLY
# --------------------------------------------------

class Cim:

    def __init__(self, iranyitoszam, varos, utca, hazszam):

        if not isinstance(iranyitoszam, int):
            raise ValueError("Az irányítószámnak egész számnak kell lennie.")

        if not 1000 <= iranyitoszam <= 9999:
            raise ValueError("Az irányítószám 1000 és 9999 között lehet.")

        if not varos.strip():
            raise ValueError("A város neve nem lehet üres.")

        if not utca.strip():
            raise ValueError("Az utca neve nem lehet üres.")

        if not str(hazszam).strip():
            raise ValueError("A házszám nem lehet üres.")

        self.iranyitoszam = iranyitoszam
        self.varos = varos.strip()
        self.utca = utca.strip()
        self.hazszam = str(hazszam).strip()

    def __str__(self):

        return (
            f"{self.iranyitoszam} {self.varos}, "
            f"{self.utca} {self.hazszam}"
        )


# --------------------------------------------------
# 3. SZÁLLÁSHELY ALOSZTÁLY
# --------------------------------------------------

class Szallashely:

    def __init__(self, azonosito, fajta, cim, db_id=None):

        if not isinstance(azonosito, str) or len(azonosito) != 8:
            raise ValueError("Az azonosító pontosan 8 karakteres legyen.")

        if not azonosito.strip():
            raise ValueError("Az azonosító nem lehet üres.")

        if fajta not in FAJTAK:
            raise ValueError("Érvénytelen szálláshely-fajta.")

        if not isinstance(cim, Cim):
            raise ValueError("Érvénytelen cím.")

        self.azonosito = azonosito
        self.fajta = fajta
        self.cim = cim
        self.db_id = db_id

    def aktualis_ar(self):
        raise NotImplementedError(
            "Minden szálláshelynek saját árkalkulációval kell rendelkeznie."
        )

    def __str__(self):

        return (
            f"Azonosító: {self.azonosito}\n"
            f"Típus: {self.tipus}\n"
            f"Fajta: {self.fajta}\n"
            f"Cím: {self.cim}\n"
            f"Aktuális ár: {self.aktualis_ar()} Ft"
        )


# --------------------------------------------------
# 4. ÉPÍTETT SZÁLLÁSHELY
# --------------------------------------------------

class EpitettSzallashely(Szallashely):

    def __init__(
        self,
        azonosito,
        fajta,
        cim,
        alap_szobaar,
        csillagok_szama,
        db_id=None
    ):

        super().__init__(azonosito, fajta, cim, db_id)

        try:
            alap_szobaar = float(alap_szobaar)
        except (ValueError, TypeError):
            raise ValueError("Az alap szobaár csak szám lehet.")

        if alap_szobaar <= 0 or alap_szobaar == float("inf") or alap_szobaar != alap_szobaar:
            raise ValueError("Az alap szobaárnak pozitív számnak kell lennie.")

        if not isinstance(csillagok_szama, int) or isinstance(csillagok_szama, bool):
            raise ValueError("A csillagok számának egész számnak kell lennie.")

        if not 1 <= csillagok_szama <= 5:
            raise ValueError("A csillagok száma 1 és 5 között lehet.")

        self.alap_szobaar = alap_szobaar
        self.csillagok_szama = csillagok_szama

    def aktualis_ar(self):

        return self.alap_szobaar + (
            self.alap_szobaar / 10 * self.csillagok_szama
        )


# --------------------------------------------------
# 5. SZÁLLODA
# --------------------------------------------------

class Szalloda(EpitettSzallashely):

    def __init__(
        self,
        azonosito,
        fajta,
        cim,
        alap_szobaar,
        csillagok_szama,
        wellness,
        db_id=None
    ):

        super().__init__(
            azonosito,
            fajta,
            cim,
            alap_szobaar,
            csillagok_szama,
            db_id
        )

        if not isinstance(wellness, bool):
            raise ValueError("A wellness értéke igaz vagy hamis lehet.")

        self.wellness = wellness
        self.tipus = "szálloda"

    def __str__(self):

        return (
            super().__str__()
            + f"\nCsillagok száma: {self.csillagok_szama}"
            + f"\nWellness: {'Van' if self.wellness else 'Nincs'}"
        )


# --------------------------------------------------
# 6. PANZIÓ
# --------------------------------------------------

class Panzio(EpitettSzallashely):

    def __init__(
        self,
        azonosito,
        fajta,
        cim,
        alap_szobaar,
        csillagok_szama,
        reggeli,
        db_id=None
    ):

        super().__init__(
            azonosito,
            fajta,
            cim,
            alap_szobaar,
            csillagok_szama,
            db_id
        )

        if not isinstance(reggeli, bool):
            raise ValueError("A reggeli értéke igaz vagy hamis lehet.")

        self.reggeli = reggeli
        self.tipus = "panzió"

    def __str__(self):

        return (
            super().__str__()
            + f"\nCsillagok száma: {self.csillagok_szama}"
            + f"\nReggeli: {'Van' if self.reggeli else 'Nincs'}"
        )


# --------------------------------------------------
# 7. CAMPING
# --------------------------------------------------

class Camping(Szallashely):

    def __init__(
        self,
        azonosito,
        fajta,
        cim,
        vizparti,
        db_id=None
    ):

        super().__init__(azonosito, fajta, cim, db_id)

        if not isinstance(vizparti, bool):
            raise ValueError("A vízparti értéke igaz vagy hamis lehet.")

        self.vizparti = vizparti
        self.tipus = "camping"

    def aktualis_ar(self):

        if self.vizparti:
            return 5000

        return 3500

    def __str__(self):

        return (
            super().__str__()
            + f"\nVízparti: {'Igen' if self.vizparti else 'Nem'}"
        )
