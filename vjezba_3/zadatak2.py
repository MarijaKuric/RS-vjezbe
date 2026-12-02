
import asyncio
import aiohttp
import time

BAZNI_URL = "http://10.111.1.161:8000"
UNIPU_EMAIL = "mkuric@unipu.hr"
LOZINKA = "YK5D5D"

KAMERA_PU = "PU-02"
KAMERA_RO = "RO-02"


# ==================================================
# PRIJAVA
# ==================================================

async def prijava(session):
    url = f"{BAZNI_URL}/auth/login"

    podaci = {
        "unipu_email": UNIPU_EMAIL,
        "lozinka": LOZINKA
    }

    async with session.post(url, json=podaci) as odgovor:
        print("Status prijave:", odgovor.status)

        rezultat = await odgovor.json()

        if odgovor.status != 200:
            print("Prijava nije uspjela:", rezultat)
            return None

        print("Uspješna prijava!")
        return rezultat["access_token"]


# ==================================================
# DOHVAT OČITANJA KAMERE
# ==================================================

async def dohvati_ocitanje(
    session,
    kamera_id,
    token,
    scenarij="normalno",
    pokusaj=None,
    timeout=10
):
    url = f"{BAZNI_URL}/kamere/{kamera_id}/ocitanje"

    zaglavlja = {
        "Authorization": f"Bearer {token}"
    }

    parametri = {
        "scenarij": scenarij,
        "interval": "jutro"
    }

    if pokusaj is not None:
        parametri["pokusaj"] = pokusaj

    vremensko_ogranicenje = aiohttp.ClientTimeout(total=timeout)

    async with session.get(
        url,
        headers=zaglavlja,
        params=parametri,
        timeout=vremensko_ogranicenje
    ) as odgovor:

        tekst = await odgovor.text()

        return {
            "status": odgovor.status,
            "tekst": tekst,
            "retry_after": odgovor.headers.get("Retry-After")
        }


# ==================================================
# 2.1 TESTIRANJE SCENARIJA
# ==================================================

async def prvi_dio(session, token):
    print("\n========== 2.1 TESTIRANJE SCENARIJA ==========")

    print("\nScenarij normalno:")

    rezultat = await dohvati_ocitanje(
        session,
        KAMERA_PU,
        token,
        scenarij="normalno"
    )

    print("HTTP status:", rezultat["status"])
    print(rezultat["tekst"])

    print("\nScenarij poteskoce, pokusaj=1:")

    rezultat = await dohvati_ocitanje(
        session,
        KAMERA_PU,
        token,
        scenarij="poteskoce",
        pokusaj=1
    )

    print("HTTP status:", rezultat["status"])
    print(rezultat["tekst"])

    print("\nScenarij poteskoce, pokusaj=2:")

    rezultat = await dohvati_ocitanje(
        session,
        KAMERA_PU,
        token,
        scenarij="poteskoce",
        pokusaj=2
    )

    print("HTTP status:", rezultat["status"])
    print(rezultat["tekst"])


# ==================================================
# 2.2 RETRY MEHANIZAM
# ==================================================

async def ocitanje_s_retry(
    session,
    kamera_id,
    token,
    scenarij="normalno",
    timeout=10,
    backoff=False
):
    for pokusaj in range(1, 4):

        if backoff and pokusaj > 1:
            cekanje = 0.5 if pokusaj == 2 else 1.0

            print(
                f"Čekam {cekanje} sekundi prije "
                f"{pokusaj}. pokušaja..."
            )

            await asyncio.sleep(cekanje)

        print(f"Šaljem {pokusaj}. pokušaj za {kamera_id}...")

        pocetak = time.perf_counter()

        try:
            rezultat = await dohvati_ocitanje(
                session,
                kamera_id,
                token,
                scenarij=scenarij,
                pokusaj=pokusaj,
                timeout=timeout
            )

            trajanje = time.perf_counter() - pocetak
            status = rezultat["status"]

            print(
                f"Pokušaj {pokusaj}: HTTP {status}, "
                f"trajanje {trajanje:.2f} s"
            )

            if status == 200:
                print("Očitanje je uspješno!")
                return rezultat

            if status != 503:
                print("Primljen je status koji se ne ponavlja.")
                return rezultat

            print("Primljen je 503. Pokušavam ponovno.")

        except asyncio.TimeoutError:
            trajanje = time.perf_counter() - pocetak

            print(
                f"Pokušaj {pokusaj}: TIMEOUT nakon "
                f"{trajanje:.2f} s"
            )

    print("Dosegnut je najveći broj pokušaja.")
    return None


async def drugi_dio(session, token):
    print("\n========== 2.2 RETRY ZA PU-02 ==========")

    await ocitanje_s_retry(
        session,
        KAMERA_PU,
        token,
        scenarij="poteskoce"
    )


# ==================================================
# 2.3 EKSPONENCIJALNI BACKOFF
# ==================================================

async def treci_dio(session, token):
    print("\n========== 2.3 BACKOFF ZA RO-02 ==========")

    await ocitanje_s_retry(
        session,
        KAMERA_RO,
        token,
        scenarij="poteskoce",
        timeout=1,
        backoff=True
    )


# ==================================================
# 2.4 SLANJE 160 KONKURENTNIH ZAHTJEVA
# ==================================================

async def zahtjev_za_160(session, token, broj):
    try:
        rezultat = await dohvati_ocitanje(
            session,
            "RO-01",
            token,
            scenarij="normalno"
        )

        return {
            "broj": broj,
            "status": rezultat["status"],
            "retry_after": rezultat["retry_after"]
        }

    except (asyncio.TimeoutError, aiohttp.ClientError) as greska:
        print(f"Zahtjev {broj} nije uspio: {greska}")

        return {
            "broj": broj,
            "status": "GRESKA",
            "retry_after": None
        }


async def cetvrti_dio(session, token):
    print("\n========== 2.4 SLANJE 160 ZAHTJEVA ==========")

    pocetak = time.perf_counter()

    zadaci = [
        zahtjev_za_160(session, token, i)
        for i in range(1, 161)
    ]

    rezultati = await asyncio.gather(*zadaci)

    trajanje = time.perf_counter() - pocetak

    broj_200 = sum(r["status"] == 200 for r in rezultati)
    broj_429 = sum(r["status"] == 429 for r in rezultati)

    retry_vrijednosti = sorted({
        r["retry_after"]
        for r in rezultati
        if r["status"] == 429 and r["retry_after"] is not None
    })

    print("Ukupno zahtjeva:", len(rezultati))
    print("Uspješnih odgovora 200:", broj_200)
    print("Odbijenih odgovora 429:", broj_429)
    print("Trajanje:", round(trajanje, 2), "sekundi")
    print("Vrijednosti Retry-After:", retry_vrijednosti)

    return rezultati


# ==================================================
# 2.5 PONAVLJANJE ODBIJENIH ZAHTJEVA
# ==================================================

async def peti_dio(session, token, rezultati):
    print("\n========== 2.5 PONAVLJANJE ODBIJENIH ZAHTJEVA ==========")

    odbijeni = [
        r for r in rezultati
        if r["status"] == 429
    ]

    print("Broj prvotno odbijenih zahtjeva:", len(odbijeni))

    if not odbijeni:
        print("Nema odbijenih zahtjeva za ponavljanje.")
        return

    # Čitanje Retry-After zaglavlja
    retry_after = odbijeni[0]["retry_after"]

    if retry_after is None:
        print("Poslužitelj nije vratio Retry-After zaglavlje.")
        return

    try:
        cekanje = float(retry_after)
    except ValueError:
        print("Neispravna Retry-After vrijednost:", retry_after)
        return

    # Čekanje prije ponavljanja zahtjeva
    print(f"Čekanje {cekanje} sekundi prije ponavljanja...")
    await asyncio.sleep(cekanje)

    uspjesno = 0

    # Ponavljaju se samo zahtjevi koji su dobili HTTP 429
    for r in odbijeni:
        broj = r["broj"]

        for pokusaj in range(2, 4):

            print(
                f"\nZahtjev {broj}, "
                f"{pokusaj}. pokušaj..."
            )

            try:
                rezultat = await dohvati_ocitanje(
                    session,
                    "RO-01",
                    token,
                    scenarij="normalno",
                    pokusaj=pokusaj
                )

                status = rezultat["status"]

                print("HTTP status:", status)

                if status == 200:
                    uspjesno += 1
                    print("Zahtjev je uspješno izvršen!")
                    break

                if status != 429:
                    print("Zahtjev nije uspio.")
                    break

                nova_vrijednost = rezultat["retry_after"]

                if nova_vrijednost is None:
                    print("Nema Retry-After zaglavlja.")
                    break

                if pokusaj < 3:
                    cekanje = float(nova_vrijednost)

                    print(
                        f"Ponovno odbijeno. "
                        f"Čekam {cekanje} sekundi."
                    )

                    await asyncio.sleep(cekanje)

            except (asyncio.TimeoutError, aiohttp.ClientError) as greska:
                print(f"Greška kod zahtjeva {broj}: {greska}")
                break

    print("\n========== REZULTAT 2.5 ==========")
    print("Prvotno odbijenih zahtjeva:", len(odbijeni))
    print("Naknadno uspješnih zahtjeva:", uspjesno)
    print("Neuspješno ponovljenih:", len(odbijeni) - uspjesno)


# ==================================================
# GLAVNI PROGRAM
# ==================================================

async def main():
    konektor = aiohttp.TCPConnector(limit=160)

    async with aiohttp.ClientSession(
        connector=konektor
    ) as session:

        token = await prijava(session)

        if token is None:
            return

        await prvi_dio(session, token)

        await drugi_dio(session, token)

        await treci_dio(session, token)

        rezultati = await cetvrti_dio(session, token)

        await peti_dio(session, token, rezultati)


if __name__ == "__main__":
    asyncio.run(main())
