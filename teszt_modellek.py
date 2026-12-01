from szallashely_kezelo import main
from modellek import Cim, Szalloda, Panzio, Camping
from adatbazis import adatbazis_kapcsolat
from tarolo import SzallashelyTarolo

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
    szalloda = Szalloda("HOTEL001", "üzleti", cim, 10000, 3, True)

    tarolo = SzallashelyTarolo()

    tarolo.hozzaad(szalloda)

    assert len(tarolo) == 1
    assert tarolo.keres("HOTEL001") == szalloda

    tarolo.torol("HOTEL001")

    assert len(tarolo) == 0