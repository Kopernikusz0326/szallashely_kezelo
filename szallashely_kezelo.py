
"""
SZÁLLÁSHELY-KEZELŐ ALKALMAZÁS

Főprogram:
- A program elindítása
- A felhasználó bejelentkeztetése
- A főmenü megjelenítése
- Szálláshelyek kezelése
- Foglalások kezelése
- Ajánlatok kezelése
- Statisztikák, szűrés és rendezés
- A program szabályos leállítása
"""

from datetime import datetime

from modellek import Cim, Szalloda, Panzio, Camping
from tarolo import SzallashelyTarolo
from foglalasok import Foglalas, FoglalasTarolo
from ajanlatok import Ajanlat, AjanlatTarolo
from felhasznalok import Felhasznalo, FelhasznaloTarolo
from szolgaltatasok import SzallashelySzolgaltatasok
from naplozas import Naplozas


def bekeres_szoveg(uzenet):
    """Nem üres szöveg bekérése."""
    while True:
        ertek = input(uzenet).strip()
        if ertek:
            return ertek
        print("Ez a mező nem lehet üres!")


def bekeres_egesz(uzenet):
    """Egész szám bekérése."""
    while True:
        try:
            return int(input(uzenet))
        except ValueError:
            print("Kérlek, egész számot adj meg!")


def bekeres_datum(uzenet):
    """Dátum bekérése ÉÉÉÉ-HH-NN formátumban."""
    while True:
        try:
            return datetime.strptime(
                input(uzenet).strip(),
                "%Y-%m-%d"
            ).date()
        except ValueError:
            print("Hibás dátum! Használd ezt a formátumot: 2026-12-01")


def bekeres_igen_nem(uzenet):
    """Igen/nem válasz bekérése."""
    while True:
        valasz = input(uzenet + " (i/n): ").strip().lower()

        if valasz in ("i", "igen"):
            return True
        if valasz in ("n", "nem"):
            return False

        print("Kérlek, i vagy n választ adj!")


def szallashely_ar(szallashely, ajanlat_tarolo):
    """Aktuális ár kiszámítása az érvényes kedvezménnyel."""
    ar = szallashely.aktualis_ar()
    mai_nap = datetime.now().date()

    for ajanlat in ajanlat_tarolo.ajanlatok:
        if (
            ajanlat.szallashely_id == szallashely.db_id
            and ajanlat.ervenyes_e(mai_nap)
        ):
            ar = ajanlat.kedvezmenyes_ar(ar)

    return round(ar, 2)


def szallashelyek_megjelenitese(szallashely_tarolo, ajanlat_tarolo):
    """Az összes szálláshely megjelenítése az aktuális árral."""
    print("\n--- SZÁLLÁSHELYEK ---")

    if not szallashely_tarolo:
        print("Nincs még rögzített szálláshely.")
        return

    for szallashely in szallashely_tarolo:
        print("\n------------------------------")
        print("Azonosító:", szallashely.azonosito)
        print("Típus:", szallashely.tipus)
        print("Fajta:", szallashely.fajta)
        print(
            "Cím:",
            szallashely.cim.iranyitoszam,
            szallashely.cim.varos,
            szallashely.cim.utca,
            szallashely.cim.hazszam
        )
        print(
            "Aktuális ár:",
            szallashely_ar(szallashely, ajanlat_tarolo),
            "Ft"
        )
        print("------------------------------")


def szallashely_letrehozasa(szallashely_tarolo):
    """Új szálláshely adatainak bekérése és mentése."""
    print("\n--- ÚJ SZÁLLÁSHELY ---")

    azonosito = bekeres_szoveg("Szálláshely azonosítója: ")
    fajta = bekeres_szoveg(
        "Fajta (üzleti / sport / gyógy / egyéb): "
    ).lower()

    iranyitoszam = bekeres_egesz("Irányítószám: ")
    varos = bekeres_szoveg("Város: ")
    utca = bekeres_szoveg("Utca: ")
    hazszam = bekeres_szoveg("Házszám: ")

    cim = Cim(iranyitoszam, varos, utca, hazszam)

    print("\nSzálláshely típusa:")
    print("1 – Szálloda")
    print("2 – Panzió")
    print("3 – Camping")

    tipus = input("Választás: ").strip()

    if tipus in ("1", "2"):
        alap_szobaar = float(
            bekeres_szoveg("Alap szobaár: ")
        )
        csillagok = bekeres_egesz("Csillagok száma (1-5): ")

        if tipus == "1":
            wellness = bekeres_igen_nem("Van wellness szolgáltatás?")
            szallashely = Szalloda(
                azonosito,
                fajta,
                cim,
                alap_szobaar,
                csillagok,
                wellness
            )
        else:
            reggeli = bekeres_igen_nem("Van reggeli?")
            szallashely = Panzio(
                azonosito,
                fajta,
                cim,
                alap_szobaar,
                csillagok,
                reggeli
            )

    elif tipus == "3":
        vizparti = bekeres_igen_nem("Vízparti a camping?")
        szallashely = Camping(
            azonosito,
            fajta,
            cim,
            vizparti
        )
    else:
        print("Érvénytelen szálláshelytípus!")
        return

    if szallashely_tarolo.hozzaad(szallashely):
        print("A szálláshely sikeresen mentve!")
    else:
        print("A szálláshely mentése nem sikerült!")


def szallashely_torlese(szallashely_tarolo):
    """Szálláshely törlése azonosító alapján."""
    azonosito = bekeres_szoveg("Törlendő szálláshely azonosítója: ")
    szallashely = szallashely_tarolo.keres(azonosito)

    if szallashely is None:
        print("Nem található ilyen szálláshely.")
        return

    if bekeres_igen_nem("Biztosan törölni szeretnéd?"):
        if szallashely_tarolo.torol(azonosito):
            print("A szálláshely törölve lett.")
        else:
            print("A törlés nem sikerült.")


def szallashely_modositasa(szallashely_tarolo):
    """Szálláshely adatainak módosítása."""
    azonosito = bekeres_szoveg("Módosítandó szálláshely azonosítója: ")
    regi = szallashely_tarolo.keres(azonosito)

    if regi is None:
        print("Nem található ilyen szálláshely.")
        return

    print("Új adatok megadása:")

    fajta = bekeres_szoveg(
        "Új fajta (üzleti / sport / gyógy / egyéb): "
    ).lower()

    iranyitoszam = bekeres_egesz("Új irányítószám: ")
    varos = bekeres_szoveg("Új város: ")
    utca = bekeres_szoveg("Új utca: ")
    hazszam = bekeres_szoveg("Új házszám: ")

    cim = Cim(iranyitoszam, varos, utca, hazszam)

    if isinstance(regi, Szalloda):
        uj = Szalloda(
            regi.azonosito,
            fajta,
            cim,
            regi.alap_szobaar,
            regi.csillagok_szama,
            regi.wellness
        )
    elif isinstance(regi, Panzio):
        uj = Panzio(
            regi.azonosito,
            fajta,
            cim,
            regi.alap_szobaar,
            regi.csillagok_szama,
            regi.reggeli
        )
    elif isinstance(regi, Camping):
        uj = Camping(
            regi.azonosito,
            fajta,
            cim,
            regi.vizparti
        )
    else:
        print("Ismeretlen szálláshelytípus!")
        return

    if szallashely_tarolo.modosit(azonosito, uj):
        print("A módosítás sikeres!")
    else:
        print("A módosítás nem sikerült!")


def foglalas_letrehozasa(foglalas_tarolo, szallashely_tarolo):
    """Új foglalás rögzítése."""
    print("\n--- ÚJ FOGLALÁS ---")

    szallashely_azonosito = bekeres_szoveg(
        "Szálláshely azonosítója: "
    )
    szallashely = szallashely_tarolo.keres(
        szallashely_azonosito
    )

    if szallashely is None:
        print("Nem található ilyen szálláshely.")
        return

    vendeg = bekeres_szoveg("Vendég neve: ")
    telefon = bekeres_szoveg("Telefonszám: ")
    email = bekeres_szoveg("E-mail-cím: ")

    kezdet = bekeres_datum("Érkezés (ÉÉÉÉ-HH-NN): ")
    vege = bekeres_datum("Távozás (ÉÉÉÉ-HH-NN): ")

    foglalas = Foglalas(
        szallashely.db_id,
        vendeg,
        telefon,
        email,
        kezdet,
        vege
    )

    if foglalas_tarolo.hozzaad(foglalas):
        print("A foglalás sikeresen mentve!")
    else:
        print("A foglalás mentése nem sikerült!")


def foglalasok_listazasa(foglalas_tarolo):
    """Az összes foglalás listázása."""
    print("\n--- ÖSSZES FOGLALÁS ---")

    if not foglalas_tarolo.foglalasok:
        print("Nincs rögzített foglalás.")
        return

    foglalas_tarolo.listaz()


def foglalasok_listazasa_idoszak_szerint(foglalas_tarolo):
    """Foglalások listázása egy megadott időszak alapján."""
    print("\n--- FOGLALÁSOK IDŐSZAK SZERINT ---")

    kezdet = bekeres_datum("Időszak kezdete (ÉÉÉÉ-HH-NN): ")
    vege = bekeres_datum("Időszak vége (ÉÉÉÉ-HH-NN): ")

    if kezdet >= vege:
        print("A kezdő dátumnak korábbinak kell lennie!")
        return

    talalatok = [
        foglalas
        for foglalas in foglalas_tarolo.foglalasok
        if foglalas.kezdet < vege and foglalas.vege > kezdet
    ]

    if not talalatok:
        print("Ebben az időszakban nincs foglalás.")
        return

    print("\nTalált foglalások:")
    foglalas_tarolo.listaz(kezdet, vege)


def foglalas_torlese(foglalas_tarolo):
    """Foglalás törlése adatbázis-azonosító alapján."""
    db_id = bekeres_egesz(
        "Törlendő foglalás adatbázis-azonosítója: "
    )

    if bekeres_igen_nem("Biztosan törölni szeretnéd?"):
        if foglalas_tarolo.torol(db_id):
            print("A foglalás törölve lett.")
        else:
            print("A foglalás törlése nem sikerült.")


def ajanlat_letrehozasa(ajanlat_tarolo, szallashely_tarolo):
    """Új időszakos kedvezmény rögzítése."""
    print("\n--- ÚJ IDŐSZAKOS AJÁNLAT ---")

    azonosito = bekeres_szoveg("Szálláshely azonosítója: ")
    szallashely = szallashely_tarolo.keres(azonosito)

    if szallashely is None:
        print("Nem található ilyen szálláshely.")
        return

    kedvezmeny = float(
        bekeres_szoveg("Kedvezmény százalékban: ")
    )

    ervenyes_tol = bekeres_datum("Érvényesség kezdete: ")
    ervenyes_ig = bekeres_datum("Érvényesség vége: ")

    ajanlat = Ajanlat(
        szallashely.db_id,
        kedvezmeny,
        ervenyes_tol,
        ervenyes_ig
    )

    if ajanlat_tarolo.hozzaad(ajanlat):
        print("Az ajánlat sikeresen mentve!")
    else:
        print("Az ajánlat mentése nem sikerült!")


def ajanlatok_listazasa(ajanlat_tarolo):
    """Ajánlatok listázása."""
    print("\n--- IDŐSZAKOS AJÁNLATOK ---")

    if not ajanlat_tarolo.ajanlatok:
        print("Nincs rögzített ajánlat.")
        return

    ajanlat_tarolo.listaz()


def ajanlat_torlese(ajanlat_tarolo):
    """Ajánlat törlése."""
    db_id = bekeres_egesz(
        "Törlendő ajánlat adatbázis-azonosítója: "
    )

    if bekeres_igen_nem("Biztosan törölni szeretnéd?"):
        if ajanlat_tarolo.torol(db_id):
            print("Az ajánlat törölve lett.")
        else:
            print("Az ajánlat törlése nem sikerült.")


def felhasznalo_letrehozasa(felhasznalo_tarolo, elso_admin=False):
    """Új felhasználó létrehozása."""
    print("\n--- ÚJ FELHASZNÁLÓ ---")

    nev = bekeres_szoveg("Felhasználónév: ")
    jelszo = bekeres_szoveg("Jelszó: ")

    if elso_admin:
        jogosultsag = "admin"
        print("Az első felhasználó admin jogosultságot kap.")
    else:
        jogosultsag = "felhasznalo"

        if bekeres_igen_nem("Admin jogosultságot kapjon?"):
            jogosultsag = "admin"

    felhasznalo = Felhasznalo(
        nev,
        jelszo,
        jogosultsag
    )

    if felhasznalo_tarolo.hozzaad(felhasznalo):
        print("A felhasználó sikeresen létrejött!")
    else:
        print("A felhasználó mentése nem sikerült!")


def felhasznalok_listazasa(felhasznalo_tarolo):
    """Az összes felhasználó adatainak megjelenítése."""
    print("\n--- FELHASZNÁLÓK ---")

    if not felhasznalo_tarolo.felhasznalok:
        print("Nincs rögzített felhasználó.")
        return

    for felhasznalo in felhasznalo_tarolo.felhasznalok:
        print("------------------------------")
        print("Adatbázis-azonosító:", felhasznalo.db_id)
        print("Felhasználónév:", felhasznalo.felhasznalonev)
        print("Jogosultság:", felhasznalo.jogosultsag)

    print("------------------------------")


def felhasznalo_torlese(
    felhasznalo_tarolo,
    bejelentkezett_felhasznalo
):
    """Felhasználó törlése, saját fiók és utolsó admin védelmével."""
    print("\n--- FELHASZNÁLÓ TÖRLÉSE ---")
    felhasznalok_listazasa(felhasznalo_tarolo)

    if not felhasznalo_tarolo.felhasznalok:
        return

    db_id = bekeres_egesz(
        "A törlendő felhasználó adatbázis-azonosítója: "
    )

    torlendo = next(
        (
            elem for elem in felhasznalo_tarolo.felhasznalok
            if elem.db_id == db_id
        ),
        None
    )

    if torlendo is None:
        print("Nem található ilyen felhasználó.")
        return

    if torlendo.db_id == bejelentkezett_felhasznalo.db_id:
        print("A bejelentkezett felhasználó saját fiókja nem törölhető!")
        return

    if torlendo.jogosultsag == "admin":
        adminok = [
            elem for elem in felhasznalo_tarolo.felhasznalok
            if elem.jogosultsag == "admin"
        ]

        if len(adminok) <= 1:
            print("Az utolsó adminisztrátor nem törölhető!")
            return

    if not bekeres_igen_nem(
        f"Biztosan törlöd ezt a felhasználót: "
        f"{torlendo.felhasznalonev}?"
    ):
        print("A törlés megszakítva.")
        return

    if felhasznalo_tarolo.torol(db_id):
        print("A felhasználó sikeresen törölve!")
    else:
        print("A felhasználó törlése nem sikerült!")


def bejelentkezes(felhasznalo_tarolo):
    """Felhasználó bejelentkeztetése."""
    print("\n--- BEJELENTKEZÉS ---")

    nev = bekeres_szoveg("Felhasználónév: ")
    jelszo = bekeres_szoveg("Jelszó: ")

    felhasznalo = felhasznalo_tarolo.bejelentkezes(
        nev,
        jelszo
    )

    if felhasznalo is None:
        print("Hibás felhasználónév vagy jelszó!")
        return None

    print("Sikeres bejelentkezés!")
    print("Jogosultság:", felhasznalo.jogosultsag)

    return felhasznalo


def fo_menu():
    """A főmenü megjelenítése."""
    print("\n========== FŐMENÜ ==========")
    print("1 – Szálláshelyek listázása")
    print("2 – Új szálláshely hozzáadása")
    print("3 – Szálláshely módosítása")
    print("4 – Szálláshely törlése")
    print("5 – Foglalás létrehozása")
    print("6 – Foglalások listázása")
    print("7 – Foglalás törlése")
    print("8 – Új időszakos ajánlat")
    print("9 – Ajánlatok listázása")
    print("10 – Ajánlat törlése")
    print("11 – Statisztikák")
    print("12 – Város szerinti darabszám")
    print("13 – Szálláshelyek szűrése")
    print("14 – Szálláshelyek rendezése")
    print("15 – Kijelentkezés")
    print("16 – Új felhasználó létrehozása")
    print("17 – Felhasználók listázása")
    print("18 – Felhasználó törlése")
    print("19 – Foglalások listázása időszak szerint")
    print("0 – Kilépés")
    print("============================")


def admin_menu(
    szallashely_tarolo,
    foglalas_tarolo,
    ajanlat_tarolo,
    szolgaltatasok,
    felhasznalo_tarolo,
    naplo,
    bejelentkezett_felhasznalo
):
    """Adminisztrátori főmenü."""
    while True:
        fo_menu()
        valasztas = input("Választás: ").strip()

        try:
            if valasztas == "1":
                szallashelyek_megjelenitese(
                    szallashely_tarolo,
                    ajanlat_tarolo
                )

            elif valasztas == "2":
                szallashely_letrehozasa(szallashely_tarolo)

            elif valasztas == "3":
                szallashely_modositasa(szallashely_tarolo)

            elif valasztas == "4":
                szallashely_torlese(szallashely_tarolo)

            elif valasztas == "5":
                foglalas_letrehozasa(
                    foglalas_tarolo,
                    szallashely_tarolo
                )

            elif valasztas == "6":
                foglalasok_listazasa(foglalas_tarolo)

            elif valasztas == "7":
                foglalas_torlese(foglalas_tarolo)

            elif valasztas == "8":
                ajanlat_letrehozasa(
                    ajanlat_tarolo,
                    szallashely_tarolo
                )

            elif valasztas == "9":
                ajanlatok_listazasa(ajanlat_tarolo)

            elif valasztas == "10":
                ajanlat_torlese(ajanlat_tarolo)

            elif valasztas == "11":
                szolgaltatasok.statisztikak()

            elif valasztas == "12":
                varos = bekeres_szoveg("Város neve: ")
                darab = szolgaltatasok.varos_szerinti_darabszam(varos)
                print(
                    f"{varos} városban {darab} szálláshely található."
                )

            elif valasztas == "13":
                print("1 – Azonosító")
                print("2 – Fajta")
                szempont = input("Szűrési szempont: ").strip()

                if szempont == "1":
                    feltetel = "azonosito"
                elif szempont == "2":
                    feltetel = "fajta"
                else:
                    print("Érvénytelen szűrési szempont!")
                    continue

                ertek = bekeres_szoveg("Keresett érték: ")
                eredmeny = szolgaltatasok.szures(feltetel, ertek)

                for elem in eredmeny:
                    print(elem)

                if not eredmeny:
                    print("Nincs találat.")

            elif valasztas == "14":
                print("1 – Azonosító")
                print("2 – Fajta")
                szempont = input("Rendezési szempont: ").strip()

                if szempont == "1":
                    rendezesi_szempont = "azonosito"
                elif szempont == "2":
                    rendezesi_szempont = "fajta"
                else:
                    print("Érvénytelen rendezési szempont!")
                    continue

                for elem in szolgaltatasok.rendezes(
                    rendezesi_szempont
                ):
                    print(elem)

            elif valasztas == "15":
                print("Sikeres kijelentkezés.")
                return "kijelentkezes"

            elif valasztas == "16":
                felhasznalo_letrehozasa(felhasznalo_tarolo)

            elif valasztas == "17":
                felhasznalok_listazasa(felhasznalo_tarolo)

            elif valasztas == "18":
                felhasznalo_torlese(
                    felhasznalo_tarolo,
                    bejelentkezett_felhasznalo
                )

            elif valasztas == "19":
                foglalasok_listazasa_idoszak_szerint(
                    foglalas_tarolo
                )

            elif valasztas == "0":
                if bekeres_igen_nem("Biztosan ki szeretnél lépni?"):
                    return "kilepes"

            else:
                print("Érvénytelen menüpont!")

        except (ValueError, TypeError) as hiba:
            print("Hiba:", hiba)
            naplo.hibas_bemenet(hiba)

        input("\nNyomj Entert a folytatáshoz...")


def felhasznaloi_menu(
    szallashely_tarolo,
    ajanlat_tarolo
):
    """Egyszerű felhasználói menü."""
    while True:
        print("\n====== FELHASZNÁLÓI MENÜ ======")
        print("1 – Szálláshelyek megtekintése")
        print("2 – Kilépés a menüből")

        valasztas = input("Választás: ").strip()

        if valasztas == "1":
            szallashelyek_megjelenitese(
                szallashely_tarolo,
                ajanlat_tarolo
            )

        elif valasztas == "2":
            return "kijelentkezes"

        else:
            print("Érvénytelen menüpont!")

        input("\nNyomj Entert a folytatáshoz...")


def main(interaktiv=False):
    """A program fő belépési pontja."""
    print("=" * 50)
    print("           SZÁLLÁSHELY-KEZELŐ")
    print("=" * 50)

    print("\nA program előkészítése folyamatban...")

    if not interaktiv:
        return

    naplo = Naplozas()
    naplo.program_indul()

    try:
        szallashely_tarolo = SzallashelyTarolo()
        foglalas_tarolo = FoglalasTarolo()
        ajanlat_tarolo = AjanlatTarolo()
        felhasznalo_tarolo = FelhasznaloTarolo()

        print("\nAdatok betöltése az adatbázisból...")

        if not szallashely_tarolo.betoltes_adatbazisbol():
            print("A szálláshelyek betöltése nem sikerült!")
            naplo.adatbazis_hiba(
                "Szálláshelyek betöltése sikertelen."
            )

        if not foglalas_tarolo.betoltes_adatbazisbol():
            print("A foglalások betöltése nem sikerült!")
            naplo.adatbazis_hiba(
                "Foglalások betöltése sikertelen."
            )

        if not ajanlat_tarolo.betoltes_adatbazisbol():
            print("Az ajánlatok betöltése nem sikerült!")
            naplo.adatbazis_hiba(
                "Ajánlatok betöltése sikertelen."
            )

        if not felhasznalo_tarolo.betoltes_adatbazisbol():
            print("A felhasználók betöltése nem sikerült!")
            naplo.adatbazis_hiba(
                "Felhasználók betöltése sikertelen."
            )

        szolgaltatasok = SzallashelySzolgaltatasok(
            szallashely_tarolo
        )

        print("\nAz adatok betöltése befejeződött.")

        if not felhasznalo_tarolo.felhasznalok:
            print("\nMég nincs felhasználó az adatbázisban.")
            felhasznalo_letrehozasa(
                felhasznalo_tarolo,
                elso_admin=True
            )

        while True:
            felhasznalo = bejelentkezes(felhasznalo_tarolo)

            if felhasznalo is None:
                if bekeres_igen_nem("Megpróbálod újra?"):
                    continue
                break

            if felhasznalo.jogosultsag == "admin":
                eredmeny = admin_menu(
                    szallashely_tarolo,
                    foglalas_tarolo,
                    ajanlat_tarolo,
                    szolgaltatasok,
                    felhasznalo_tarolo,
                    naplo,
                    felhasznalo
                )
            else:
                eredmeny = felhasznaloi_menu(
                    szallashely_tarolo,
                    ajanlat_tarolo
                )

            if eredmeny == "kilepes":
                break

    except Exception as hiba:
        print("Váratlan programhiba:", hiba)
        naplo.naplo_iras(f"Váratlan programhiba: {hiba}")

    finally:
        naplo.program_leall()
        print("\nA program leállt.")


if __name__ == "__main__":
    main(interaktiv=True)
