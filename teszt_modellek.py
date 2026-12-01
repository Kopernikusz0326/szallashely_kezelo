from szallashely_kezelo import main


def test_main(capsys):
    main()

    output = capsys.readouterr().out

    assert "SZÁLLÁSHELY-KEZELŐ" in output
    assert "A program előkészítése folyamatban..." in output