# "import" toob kasutusele teise faili või teegi. Siin võtame teegist datetime
# ainult ühe asja: klassi datetime, millega saab kuupäevi kontrollida.
from datetime import datetime
import data

# ------------------------------------------------------------------
# ANDMED
# ------------------------------------------------------------------

# Täidetud data.harjumuste list(). Iga kirje on paar [harjumuse nimi, kuupäev], näiteks
# ["Reading", "2026-11-07"] tähendab: "7. novembril loeti".
# Kui sellist paari listis pole, siis sel päeval harjumust ei täidetud.


# ------------------------------------------------------------------
# FUNKTSIOONID
# ------------------------------------------------------------------


def lisa_harjumus(nimi):
    """Lisab uue harjumuse. Tagastab "" kui õnnestus, muidu veateate teksti."""

    nimi = nimi.strip() # kustutab tühikud nime algusest ja lõpust

    if nimi == "":
        return "Palun sisesta harjumuse nimi."

    # "in" kontrollib, kas nimi on juba listis. Kahte sama nimega harjumust ei lase.
    if nimi.lower() in [h.lower() for h in data.harjumuste_list()]:
        return "Selline harjumus on juba olemas."

    data.lisa_harjumus(nimi)
    return ""


def anna_harjumused():
    """Tagastab listi kõigist harjumustest."""
    return data.harjumuste_list()


def kustuta_harjumus(nimi):
    """Kustutab harjumuse ja kõik selle täitmise kirjed."""
    # (mitte ei tee uut sama nimega muutujat funktsiooni sisse).

    data.kustuta_harjumus(nimi) # kustutab tabelist sellenimelise funktsiooni


def kas_täidetud(nimi, kuupäev):
    """Tagastab True, kui harjumus on sellel kuupäeval täidetud, muidu False."""
    return (nimi, kuupäev) in data.täitmiste_list() 


def vaheta_täidetud(nimi, kuupäev):
    """Vahetab märget: kui harjumus oli täidetud, võtab märke ära, muidu paneb märke.

    Seda funktsiooni kutsub nupp "Mark done / not done".
    """
    data.vaheta_täidetud(nimi, kuupäev)


def kas_kuupäev_korras(kuupäev):
    """Tagastab True, kui tekst on kuupäev kujul AAAA-KK-PP, muidu False."""
    try:
        datetime.strptime(kuupäev, "%Y-%m-%d")
        return True
    except ValueError:
        return False

def mitu_täidetud_päeval(kuupäev):
    """Tagastab, mitu harjumust on antud kuupäeval täidetud.

    Dashboard kasutab seda, et näidata "2 / 4" (täidetud / kõik harjumused).
    """
    loendur = 0
    for kirje in data.täitmiste_list():
        if kirje[1] == kuupäev:
            loendur += 1 
    return loendur

def anna_ajalugu():
    """Tagastab viimased 30 päeva, millal midagi täideti.

    Tulemus on list paaridest (kuupäev, täidetud harjumuste nimed tekstina),
    näiteks [("2026-11-07", "Reading, Water")]. Uuemad päevad on ees.
    """

    # Esimene samm: grupeerime täidetud harjumused päevade kaupa.
    # paevad on sõnastik: võti on kuupäev ja väärtus on selle päeva harjumuste list.
    päevad = {}
    for nimi, päev in data.täitmiste_list(): # kirje [nimi, paev] jagatakse kaheks muutujaks
        if päev not in päevad:
            päevad[päev] = [] # selle päeva jaoks tühi list
        päevad[päev].append(nimi)

    # Teine samm: teeme tulemuse. sorted(..., reverse=True) järjestab kuupäevad
    # uuematest vanemateni ja [:30] võtab neist ainult esimesed 30.
    tulemus = []
    for päev in sorted(päevad, reverse=True)[:30]:
        # ", ".join(list) ühendab list tekstiks, nt ["a", "b"] -> "a, b"
        tulemus.append((päev, ", ".join(päevad[päev])))
    return tulemus