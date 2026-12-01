from szallashely_kezelo import main
from modellek import Cim, Szalloda, Panzio, Camping
from adatbazis import adatbazis_kapcsolat
from tarolo import SzallashelyTarolo
from datetime import date
from foglalasok import Foglalas, FoglalasTarolo
from ajanlatok import Ajanlat, AjanlatTarolo
from felhasznalok import Felhasznalo, FelhasznaloTarolo
from szolgaltatasok import SzallashelySzolgaltatasok
from naplozas import Naplozas


def tesztadat_torlese(azonosito):
    """Próbarekord törlése az adatbázisból."""

    conn = adatbazis_kapcsolat()

    if conn is not None:
        try:
            kurzor = conn.cursor()
            kurzor.execute(
                "DELETE FROM szallashelyek WHERE azonosito = %s",
                (azonosito,)
            )
            conn.commit()
            kurzor.close()
        finally:
            conn.close()


def test_foprogram(capsys):
    main()
    output = capsys.readouterr().out

    assert "SZÁLLÁSHELY-KEZELŐ" in output
    assert "A program előkészítése folyamatban..." in output


def test_szalloda():
    cim = Cim(1051, "Budapest", "Váci utca", "10")
    szalloda = Szalloda("HOTEL001", "üzleti", cim, 10000, 3, True)

    assert szalloda.aktualis_ar() == 13000
    assert szalloda.wellness == True


def test_panzio():
    cim = Cim(2000, "Szentendre", "Fő utca", "5")
    panzio = Panzio("PANZIO01", "egyéb", cim, 10000, 2, True)

    assert panzio.aktualis_ar() == 12000
    assert panzio.reggeli == True


def test_camping():
    cim = Cim(2500, "Esztergom", "Duna utca", "3")
    camping = Camping("CAMPING1", "sport", cim, True)

    assert camping.aktualis_ar() == 5000
    assert camping.vizparti == True


def test_adatbazis_kapcsolat():
    conn = adatbazis_kapcsolat()

    assert conn is not None

    conn.close()


def test_tarolo():
    cim = Cim(1051, "Budapest", "Váci utca", "10")
    szalloda = Szalloda("TESZT998", "üzleti", cim, 10000, 3, True)

    tarolo = SzallashelyTarolo()

    tesztadat_torlese("TESZT998")

    try:
        sikeres = tarolo.hozzaad(szalloda)

        assert sikeres == True
        assert len(tarolo) == 1
        assert tarolo.keres("TESZT998") == szalloda

        tarolo.torol("TESZT998")

        assert len(tarolo) == 0

    finally:
        tesztadat_torlese("TESZT998")


def test_foglalas(monkeypatch):
    foglalas = Foglalas(
        1,
        "Kovács Péter",
        "06301234567",
        "peter@email.com",
        date(2027, 6, 1),
        date(2027, 6, 5)
    )

    tarolo = FoglalasTarolo()

    monkeypatch.setattr(
        tarolo,
        "ellenoriz_utkozest_adatbazisban",
        lambda foglalas: False
    )

    def teszt_mentes(foglalas):
        foglalas.db_id = 1
        return True

    monkeypatch.setattr(
        tarolo,
        "mentes_adatbazisba",
        teszt_mentes
    )

    assert tarolo.hozzaad(foglalas) == True
    assert len(tarolo.foglalasok) == 1
    assert tarolo.foglalasok[0].vendeg_neve == "Kovács Péter"


def test_ajanlat():
    ajanlat = Ajanlat(
        1, 20,
        date(2027, 6, 1),
        date(2027, 6, 30)
    )

    assert ajanlat.kedvezmeny == 20
    assert ajanlat.ervenyes_e(date(2027, 6, 15)) == True
    assert ajanlat.ervenyes_e(date(2027, 7, 1)) == False


def test_kedvezmenyes_ar():
    ajanlat = Ajanlat(
        1, 20,
        date(2027, 6, 1),
        date(2027, 6, 30)
    )

    assert ajanlat.kedvezmenyes_ar(10000) == 8000


def test_ajanlat_tarolo(monkeypatch):
    ajanlat = Ajanlat(
        1, 20,
        date(2027, 6, 1),
        date(2027, 6, 30)
    )

    tarolo = AjanlatTarolo()

    monkeypatch.setattr(
        tarolo,
        "mentes_adatbazisba",
        lambda ajanlat: True
    )

    assert tarolo.hozzaad(ajanlat) == True
    assert len(tarolo.ajanlatok) == 1


def test_felhasznalo():
    felhasznalo = Felhasznalo("tesztuser", "titkos123", "admin")

    assert felhasznalo.felhasznalonev == "tesztuser"
    assert felhasznalo.jogosultsag == "admin"
    assert felhasznalo.jelszo_ellenorzes("titkos123") == True
    assert felhasznalo.jelszo_ellenorzes("rosszjelszo") == False


def test_felhasznalo_tarolo(monkeypatch):
    felhasznalo = Felhasznalo("tesztuser", "titkos123")
    tarolo = FelhasznaloTarolo()

    # Ez a teszt csak a memóriabeli tárolást ellenőrzi.
    monkeypatch.setattr(
        tarolo,
        "mentes_adatbazisba",
        lambda felhasznalo: True
    )

    assert tarolo.hozzaad(felhasznalo) is True
    assert len(tarolo.felhasznalok) == 1
    assert tarolo.keres("tesztuser") == felhasznalo


def test_bejelentkezes(monkeypatch):
    felhasznalo = Felhasznalo("tesztuser", "titkos123")
    tarolo = FelhasznaloTarolo()

    # A bejelentkezési teszthez nem szükséges valódi adatbázismentés.
    monkeypatch.setattr(
        tarolo,
        "mentes_adatbazisba",
        lambda felhasznalo: True
    )

    assert tarolo.hozzaad(felhasznalo) is True
    assert tarolo.bejelentkezes("tesztuser", "titkos123") == felhasznalo
    assert tarolo.bejelentkezes("tesztuser", "hibas") is None
    assert tarolo.bejelentkezes("masikuser", "titkos123") is None


def test_szallashely_statisztikak():
    cim = Cim(1051, "Budapest", "Váci utca", "10")

    szalloda = Szalloda("HOTEL001", "üzleti", cim, 10000, 3, True)
    panzio = Panzio("PANZIO01", "egyéb", cim, 12000, 2, True)
    camping = Camping("CAMPING1", "sport", cim, True)

    szolgaltatas = SzallashelySzolgaltatasok(
        [szalloda, panzio, camping]
    )

    szolgaltatas.statisztikak()


def test_varos_szerinti_darabszam():
    cim1 = Cim(1051, "Budapest", "Váci utca", "10")
    cim2 = Cim(6720, "Szeged", "Kossuth utca", "5")

    szalloda = Szalloda("HOTEL001", "üzleti", cim1, 10000, 3, True)
    panzio = Panzio("PANZIO01", "egyéb", cim2, 12000, 2, True)

    szolgaltatas = SzallashelySzolgaltatasok([szalloda, panzio])

    assert szolgaltatas.varos_szerinti_darabszam("Budapest") == 1
    assert szolgaltatas.varos_szerinti_darabszam("Szeged") == 1
    assert szolgaltatas.varos_szerinti_darabszam("Pécs") == 0


def test_szures():
    cim = Cim(1051, "Budapest", "Váci utca", "10")

    szalloda = Szalloda("HOTEL001", "üzleti", cim, 10000, 3, True)
    panzio = Panzio("PANZIO01", "egyéb", cim, 12000, 2, True)

    szolgaltatas = SzallashelySzolgaltatasok([szalloda, panzio])

    assert szolgaltatas.szures("azonosito", "HOTEL001") == [szalloda]
    assert szolgaltatas.szures("fajta", "egyéb") == [panzio]


def test_rendezes():
    cim = Cim(1051, "Budapest", "Váci utca", "10")

    szalloda = Szalloda("HOTEL001", "üzleti", cim, 10000, 3, True)
    panzio = Panzio("PANZIO01", "egyéb", cim, 12000, 2, True)

    szolgaltatas = SzallashelySzolgaltatasok([panzio, szalloda])

    eredmeny = szolgaltatas.rendezes("azonosito")

    assert eredmeny == [szalloda, panzio]


def test_naplozas(tmp_path):
    fajl = tmp_path / "teszt_naplo.txt"

    naplo = Naplozas(str(fajl))

    naplo.naplo_iras("Tesztüzenet")
    naplo.program_indul()
    naplo.program_leall()
    naplo.adatbazis_hiba("Kapcsolati hiba")
    naplo.hibas_bemenet("Hibás azonosító")

    tartalom = fajl.read_text(encoding="utf-8")

    assert "Tesztüzenet" in tartalom
    assert "A program elindult." in tartalom
    assert "A program leállt." in tartalom
    assert "Adatbázis-hiba: Kapcsolati hiba" in tartalom
    assert "Hibás felhasználói bemenet: Hibás azonosító" in tartalom


def test_adatbazisbol_betoltes():
    tarolo = SzallashelyTarolo()

    sikeres = tarolo.betoltes_adatbazisbol()

    assert sikeres == True
    assert len(tarolo) == 3

    assert tarolo.keres("HOTEL001") is not None
    assert tarolo.keres("PANZIO01") is not None
    assert tarolo.keres("CAMPING1") is not None

    print("Sikeres adatbázis-betöltési teszt!")


def test_szalloda_mentese_adatbazisba():
    tarolo = SzallashelyTarolo()

    cim = Cim(1051, "Budapest", "Teszt utca", "1")

    szalloda = Szalloda(
        "TESZT999",
        "üzleti",
        cim,
        10000,
        3,
        True
    )

    tesztadat_torlese("TESZT999")

    try:
        sikeres = tarolo.mentes_adatbazisba(szalloda)

        assert sikeres == True
        assert szalloda.db_id is not None

        print("Sikeres szálloda-adatbázisba mentési teszt!")

    finally:
        tesztadat_torlese("TESZT999")


def test_szallashely_torlese_adatbazisbol():
    cim = Cim(1051, "Budapest", "Toroltes utca", "1")

    szalloda = Szalloda(
        "TESZT997",
        "üzleti",
        cim,
        10000,
        3,
        True
    )

    tarolo = SzallashelyTarolo()

    tesztadat_torlese("TESZT997")

    try:
        sikeres = tarolo.hozzaad(szalloda)

        assert sikeres == True
        assert len(tarolo) == 1

        torles_sikeres = tarolo.torol("TESZT997")

        assert torles_sikeres == True
        assert len(tarolo) == 0
        assert tarolo.keres("TESZT997") is None

        conn = adatbazis_kapcsolat()
        kurzor = conn.cursor()

        kurzor.execute(
            "SELECT id FROM szallashelyek WHERE azonosito = %s",
            ("TESZT997",)
        )

        eredmeny = kurzor.fetchone()

        kurzor.close()
        conn.close()

        assert eredmeny is None

        print("Sikeres adatbázis-törlési teszt!")

    finally:
        tesztadat_torlese("TESZT997")


def test_szallashely_modositasa_adatbazisban():
    tarolo = SzallashelyTarolo()

    tesztadat_torlese("TESZT996")

    cim = Cim(1051, "Budapest", "Teszt utca", "1")

    szalloda = Szalloda(
        "TESZT996",
        "üzleti",
        cim,
        10000,
        3,
        True
    )

    try:
        sikeres = tarolo.hozzaad(szalloda)

        assert sikeres == True

        uj_cim = Cim(6720, "Szeged", "Kossuth utca", "20")

        uj_szalloda = Szalloda(
            "TESZT996",
            "sport",
            uj_cim,
            15000,
            5,
            False
        )

        sikeres = tarolo.modosit("TESZT996", uj_szalloda)

        assert sikeres == True

        assert tarolo.keres("TESZT996").cim.varos == "Szeged"
        assert tarolo.keres("TESZT996").alap_szobaar == 15000
        assert tarolo.keres("TESZT996").csillagok_szama == 5
        assert tarolo.keres("TESZT996").wellness == False

        conn = adatbazis_kapcsolat()
        kurzor = conn.cursor()

        kurzor.execute("""
            SELECT s.varos, s.fajta, e.alap_szobaar,
                   e.csillagok, sz.wellness
            FROM szallashelyek s
            JOIN epitett_szallashelyek e
                ON s.id = e.szallashely_id
            JOIN szallodak sz
                ON s.id = sz.szallashely_id
            WHERE s.azonosito = %s
        """, ("TESZT996",))

        eredmeny = kurzor.fetchone()

        kurzor.close()
        conn.close()

        assert eredmeny[0] == "Szeged"
        assert eredmeny[1] == "sport"
        assert float(eredmeny[2]) == 15000
        assert eredmeny[3] == 5
        assert eredmeny[4] == False

        print("Sikeres szálláshely-módosítási teszt!")

    finally:
        tesztadat_torlese("TESZT996")


def test_foglalas_mentese_adatbazisba():
    conn = adatbazis_kapcsolat()
    kurzor = conn.cursor()

    try:
        kurzor.execute("SELECT id FROM szallashelyek LIMIT 1")
        eredmeny = kurzor.fetchone()

        assert eredmeny is not None, "Nincs szálláshely az adatbázisban!"

        szallashely_id = eredmeny[0]

    finally:
        kurzor.close()
        conn.close()

    foglalas = Foglalas(
        szallashely_id,
        "Teszt Vendég",
        "06123456789",
        "teszt@example.com",
        date(2040, 6, 1),
        date(2040, 6, 5)
    )

    tarolo = FoglalasTarolo()

    try:
        assert tarolo.hozzaad(foglalas) == True
        assert foglalas.db_id is not None

    finally:
        if foglalas.db_id is not None:
            conn = adatbazis_kapcsolat()
            kurzor = conn.cursor()

            try:
                kurzor.execute(
                    "DELETE FROM foglalasok WHERE id = %s",
                    (foglalas.db_id,)
                )
                conn.commit()

            finally:
                kurzor.close()
                conn.close()


def test_foglalasok_betoltese_adatbazisbol():
    conn = adatbazis_kapcsolat()
    kurzor = conn.cursor()

    try:
        kurzor.execute("SELECT id FROM szallashelyek LIMIT 1")
        eredmeny = kurzor.fetchone()

        assert eredmeny is not None, "Nincs szálláshely az adatbázisban!"

        szallashely_id = eredmeny[0]

    finally:
        kurzor.close()
        conn.close()

    foglalas = Foglalas(
        szallashely_id,
        "Betöltés Teszt",
        "06123456789",
        "betoltes@example.com",
        date(2041, 6, 1),
        date(2041, 6, 5)
    )

    tarolo = FoglalasTarolo()

    try:
        assert tarolo.hozzaad(foglalas) == True

        uj_tarolo = FoglalasTarolo()

        assert uj_tarolo.betoltes_adatbazisbol() == True

        betoltott = None

        for elem in uj_tarolo.foglalasok:
            if elem.db_id == foglalas.db_id:
                betoltott = elem
                break

        assert betoltott is not None
        assert betoltott.vendeg_neve == "Betöltés Teszt"

    finally:
        if foglalas.db_id is not None:
            conn = adatbazis_kapcsolat()
            kurzor = conn.cursor()

            try:
                kurzor.execute(
                    "DELETE FROM foglalasok WHERE id = %s",
                    (foglalas.db_id,)
                )
                conn.commit()

            finally:
                kurzor.close()
                conn.close()


def test_foglalas_torlese_adatbazisbol():
    conn = adatbazis_kapcsolat()
    kurzor = conn.cursor()

    try:
        kurzor.execute("SELECT id FROM szallashelyek LIMIT 1")
        eredmeny = kurzor.fetchone()

        assert eredmeny is not None, "Nincs szálláshely az adatbázisban!"

        szallashely_id = eredmeny[0]

    finally:
        kurzor.close()
        conn.close()

    foglalas = Foglalas(
        szallashely_id,
        "Törlés Teszt",
        "06123456789",
        "torles@example.com",
        date(2042, 6, 1),
        date(2042, 6, 5)
    )

    tarolo = FoglalasTarolo()

    assert tarolo.hozzaad(foglalas) == True
    assert foglalas.db_id is not None

    assert tarolo.torol(foglalas.db_id) == True
    assert foglalas not in tarolo.foglalasok

    conn = adatbazis_kapcsolat()
    kurzor = conn.cursor()

    try:
        kurzor.execute(
            "SELECT id FROM foglalasok WHERE id = %s",
            (foglalas.db_id,)
        )

        eredmeny = kurzor.fetchone()

        assert eredmeny is None

    finally:
        kurzor.close()
        conn.close()


def test_foglalasok_listazasa_idoszak_szerint(capsys):
    tarolo = FoglalasTarolo()

    foglalas1 = Foglalas(
        1,
        "Kovács Péter",
        "0611111111",
        "peter@example.com",
        date(2043, 6, 5),
        date(2043, 6, 15)
    )

    foglalas2 = Foglalas(
        2,
        "Nagy Anna",
        "0622222222",
        "anna@example.com",
        date(2043, 6, 12),
        date(2043, 6, 18)
    )

    foglalas3 = Foglalas(
        3,
        "Tóth Béla",
        "0633333333",
        "bela@example.com",
        date(2043, 7, 1),
        date(2043, 7, 5)
    )

    tarolo.foglalasok.extend([
        foglalas1,
        foglalas2,
        foglalas3
    ])

    tarolo.listaz(
        date(2043, 6, 10),
        date(2043, 6, 20)
    )

    output = capsys.readouterr().out

    assert "Kovács Péter" in output
    assert "Nagy Anna" in output
    assert "Tóth Béla" not in output


def test_adatbazisbeli_foglalasi_utkozes():
    conn = adatbazis_kapcsolat()
    kurzor = conn.cursor()

    try:
        kurzor.execute("SELECT id FROM szallashelyek LIMIT 1")
        eredmeny = kurzor.fetchone()

        assert eredmeny is not None, "Nincs szálláshely az adatbázisban!"

        szallashely_id = eredmeny[0]

        kurzor.execute("""
            DELETE FROM foglalasok
            WHERE email IN (
                'utkozes1@example.com',
                'utkozes2@example.com'
            )
        """)

        conn.commit()

    finally:
        kurzor.close()
        conn.close()

    elso_foglalas = Foglalas(
        szallashely_id,
        "Első Tesztvendég",
        "0611111111",
        "utkozes1@example.com",
        date(2044, 6, 1),
        date(2044, 6, 5)
    )

    masodik_foglalas = Foglalas(
        szallashely_id,
        "Második Tesztvendég",
        "0622222222",
        "utkozes2@example.com",
        date(2044, 6, 3),
        date(2044, 6, 7)
    )

    elso_tarolo = FoglalasTarolo()

    try:
        assert elso_tarolo.hozzaad(elso_foglalas) == True

        masodik_tarolo = FoglalasTarolo()

        try:
            masodik_tarolo.hozzaad(masodik_foglalas)

            assert False, "Az átfedő foglalást nem akadályozta meg!"

        except ValueError as hiba:
            assert "már van foglalás" in str(hiba)

    finally:
        conn = adatbazis_kapcsolat()

        if conn is not None:
            try:
                kurzor = conn.cursor()

                kurzor.execute("""
                    DELETE FROM foglalasok
                    WHERE email IN (
                        'utkozes1@example.com',
                        'utkozes2@example.com'
                    )
                """)

                conn.commit()

            finally:
                kurzor.close()
                conn.close()


def test_ajanlat_mentese_adatbazisba():
    conn = adatbazis_kapcsolat()
    kurzor = conn.cursor()

    try:
        kurzor.execute("SELECT id FROM szallashelyek LIMIT 1")
        eredmeny = kurzor.fetchone()

        assert eredmeny is not None, "Nincs szálláshely az adatbázisban!"

        szallashely_id = eredmeny[0]

    finally:
        kurzor.close()
        conn.close()

    ajanlat = Ajanlat(
        szallashely_id,
        20,
        date(2045, 6, 1),
        date(2045, 6, 30)
    )

    tarolo = AjanlatTarolo()

    try:
        assert tarolo.hozzaad(ajanlat) == True
        assert ajanlat.db_id is not None

    finally:
        if ajanlat.db_id is not None:
            conn = adatbazis_kapcsolat()
            kurzor = conn.cursor()

            try:
                kurzor.execute(
                    "DELETE FROM ajanlatok WHERE id = %s",
                    (ajanlat.db_id,)
                )
                conn.commit()

            finally:
                kurzor.close()
                conn.close()


def test_ajanlatok_betoltese_adatbazisbol():
    conn = adatbazis_kapcsolat()
    kurzor = conn.cursor()

    try:
        kurzor.execute("SELECT id FROM szallashelyek LIMIT 1")
        eredmeny = kurzor.fetchone()

        assert eredmeny is not None

        szallashely_id = eredmeny[0]

    finally:
        kurzor.close()
        conn.close()

    ajanlat = Ajanlat(
        szallashely_id,
        15,
        date(2046, 6, 1),
        date(2046, 6, 30)
    )

    tarolo = AjanlatTarolo()

    try:
        assert tarolo.hozzaad(ajanlat) == True

        uj_tarolo = AjanlatTarolo()

        assert uj_tarolo.betoltes_adatbazisbol() == True

        betoltott = None

        for elem in uj_tarolo.ajanlatok:
            if elem.db_id == ajanlat.db_id:
                betoltott = elem
                break

        assert betoltott is not None
        assert betoltott.kedvezmeny == 15

    finally:
        if ajanlat.db_id is not None:
            conn = adatbazis_kapcsolat()
            kurzor = conn.cursor()

            try:
                kurzor.execute(
                    "DELETE FROM ajanlatok WHERE id = %s",
                    (ajanlat.db_id,)
                )
                conn.commit()

            finally:
                kurzor.close()
                conn.close()


def test_ajanlat_torlese_adatbazisbol():
    conn = adatbazis_kapcsolat()
    kurzor = conn.cursor()

    try:
        kurzor.execute("SELECT id FROM szallashelyek LIMIT 1")
        eredmeny = kurzor.fetchone()

        assert eredmeny is not None

        szallashely_id = eredmeny[0]

    finally:
        kurzor.close()
        conn.close()

    ajanlat = Ajanlat(
        szallashely_id,
        25,
        date(2047, 6, 1),
        date(2047, 6, 30)
    )

    tarolo = AjanlatTarolo()

    assert tarolo.hozzaad(ajanlat) == True
    assert ajanlat.db_id is not None

    try:
        assert tarolo.torol(ajanlat.db_id) == True
        assert ajanlat not in tarolo.ajanlatok

        conn = adatbazis_kapcsolat()
        kurzor = conn.cursor()

        try:
            kurzor.execute(
                "SELECT id FROM ajanlatok WHERE id = %s",
                (ajanlat.db_id,)
            )

            assert kurzor.fetchone() is None

        finally:
            kurzor.close()
            conn.close()

    finally:
        # Biztonsági takarítás, ha a teszt közben hiba történik
        if ajanlat.db_id is not None:
            conn = adatbazis_kapcsolat()

            if conn is not None:
                try:
                    kurzor = conn.cursor()
                    kurzor.execute(
                        "DELETE FROM ajanlatok WHERE id = %s",
                        (ajanlat.db_id,)
                    )
                    conn.commit()
                    kurzor.close()

                finally:
                    conn.close()


def teszt_felhasznalo_adat_torlese(felhasznalonev):
    """A teszt során létrehozott felhasználó biztonságos törlése."""
    conn = adatbazis_kapcsolat()

    if conn is None:
        return

    kurzor = None
    try:
        kurzor = conn.cursor()
        kurzor.execute(
            "DELETE FROM felhasznalok WHERE felhasznalonev = %s",
            (felhasznalonev,)
        )
        conn.commit()
    finally:
        if kurzor is not None:
            kurzor.close()
        conn.close()


def test_felhasznalo_mentese_adatbazisba():
    nev = "teszt_db_mentes_user"
    teszt_felhasznalo_adat_torlese(nev)

    tarolo = FelhasznaloTarolo()
    felhasznalo = Felhasznalo(nev, "titkos123", "felhasznalo")

    try:
        assert tarolo.hozzaad(felhasznalo) is True
        assert felhasznalo.db_id is not None

        conn = adatbazis_kapcsolat()
        assert conn is not None
        kurzor = conn.cursor()
        try:
            kurzor.execute(
                "SELECT felhasznalonev, jogosultsag, jelszo_hash "
                "FROM felhasznalok WHERE id = %s",
                (felhasznalo.db_id,)
            )
            sor = kurzor.fetchone()

            assert sor is not None
            assert sor[0] == nev
            assert sor[1] == "felhasznalo"
            assert "$" in sor[2]
        finally:
            kurzor.close()
            conn.close()
    finally:
        teszt_felhasznalo_adat_torlese(nev)


def test_felhasznalok_betoltese_adatbazisbol():
    nev = "teszt_db_betoltes_user"
    teszt_felhasznalo_adat_torlese(nev)

    tarolo = FelhasznaloTarolo()
    felhasznalo = Felhasznalo(nev, "titkos123", "admin")

    try:
        assert tarolo.hozzaad(felhasznalo) is True

        betolto_tarolo = FelhasznaloTarolo()
        assert betolto_tarolo.betoltes_adatbazisbol() is True

        betoltott = betolto_tarolo.keres(nev)

        assert betoltott is not None
        assert betoltott.db_id == felhasznalo.db_id
        assert betoltott.jogosultsag == "admin"
        assert betoltott.jelszo_ellenorzes("titkos123") is True
        assert betoltott.jelszo_ellenorzes("hibas") is False
    finally:
        teszt_felhasznalo_adat_torlese(nev)


def test_felhasznalo_torlese_adatbazisbol():
    nev = "teszt_db_torles_user"
    teszt_felhasznalo_adat_torlese(nev)

    tarolo = FelhasznaloTarolo()
    felhasznalo = Felhasznalo(nev, "titkos123")

    try:
        assert tarolo.hozzaad(felhasznalo) is True
        assert felhasznalo.db_id is not None
        assert tarolo.keres(nev) == felhasznalo

        assert tarolo.torol(felhasznalo.db_id) is True
        assert tarolo.keres(nev) is None
        assert felhasznalo not in tarolo.felhasznalok

        conn = adatbazis_kapcsolat()
        assert conn is not None
        kurzor = conn.cursor()
        try:
            kurzor.execute(
                "SELECT id FROM felhasznalok WHERE felhasznalonev = %s",
                (nev,)
            )
            assert kurzor.fetchone() is None
        finally:
            kurzor.close()
            conn.close()
    finally:
        teszt_felhasznalo_adat_torlese(nev)