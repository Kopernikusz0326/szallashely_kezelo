from datetime import date


class Ajanlat:
    def __init__(self, szallashely_id, kedvezmeny, ervenyes_tol, ervenyes_ig):

        if kedvezmeny <= 0 or kedvezmeny > 100:
            raise ValueError("A kedvezmény 0 és 100 százalék között lehet!")

        if ervenyes_tol > ervenyes_ig:
            raise ValueError("Érvénytelen időszak!")

        self.szallashely_id = szallashely_id
        self.kedvezmeny = kedvezmeny
        self.ervenyes_tol = ervenyes_tol
        self.ervenyes_ig = ervenyes_ig

    def ervenyes_e(self, mai_nap):
        return self.ervenyes_tol <= mai_nap <= self.ervenyes_ig

    def kedvezmenyes_ar(self, eredeti_ar):
        return eredeti_ar - (eredeti_ar * self.kedvezmeny / 100)


class AjanlatTarolo:

    def __init__(self):
        self.ajanlatok = []

    def hozzaad(self, ajanlat):
        self.ajanlatok.append(ajanlat)

    def listaz(self):
        for ajanlat in self.ajanlatok:
            print(
                ajanlat.szallashely_id,
                ajanlat.kedvezmeny,
                ajanlat.ervenyes_tol,
                ajanlat.ervenyes_ig
            )