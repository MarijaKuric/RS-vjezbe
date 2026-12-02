
import asyncio
import aiohttp
import time

# --------------------------------
# POSTAVKE
# --------------------------------

BASE_URL = "http://10.111.1.161:8000"

EMAIL = "mkuric@unipu.hr"
LOZINKA = "YK5D5D"

INTERVAL = "jutro"

KAMERE = [
    "PU-01",
    "PU-02",
    "RO-01",
    "RO-02",
    "PO-01",
    "PO-02"
]


async def prijava(session):

    url = f"{BASE_URL}/auth/login"

    podaci = {
        "unipu_email": EMAIL,
        "lozinka": LOZINKA
    }

    async with session.post(url, json=podaci) as response:

        print("Status prijave:", response.status)

        data = await response.json()

        token = data["access_token"]

        session.headers.update({
            "Authorization": f"Bearer {token}"
        })

        print("Uspješna prijava!")

        return token


async def dohvati_ocitanje(session, kamera_id):

    url = f"{BASE_URL}/kamere/{kamera_id}/ocitanje"

    params = {
        "interval": INTERVAL
    }

    async with session.get(url, params=params) as response:

        data = await response.json(content_type=None)

        print(
            f"Kamera: {kamera_id} | "
            f"HTTP status: {response.status}"
        )

        return response.status, data


async def sekvencijalno(session):

    print("\n--- SEKVENCIJALNI DOHVAT ---")

    pocetak = time.perf_counter()

    uspjesni = 0

    for kamera in KAMERE:

        status, data = await dohvati_ocitanje(
            session, kamera
        )

        if status == 200:
            uspjesni += 1

    kraj = time.perf_counter()

    trajanje = kraj - pocetak

    print("\nRezultati sekvencijalnog dohvata:")
    print("Trajanje:", round(trajanje, 3), "sekundi")
    print("Uspješna očitanja:", uspjesni)

    return trajanje, uspjesni


async def konkurentno(session, ogranicenje):

    print(
        f"\n--- KONKURENTNI DOHVAT "
        f"(najviše {ogranicenje} zahtjeva) ---"
    )

    semafor = asyncio.Semaphore(ogranicenje)

    async def zahtjev(kamera):

        async with semafor:

            return await dohvati_ocitanje(
                session, kamera
            )

    pocetak = time.perf_counter()

    rezultati = await asyncio.gather(
        *(zahtjev(kamera) for kamera in KAMERE)
    )

    kraj = time.perf_counter()

    trajanje = kraj - pocetak

    uspjesni = sum(
        1 for status, data in rezultati
        if status == 200
    )

    print("\nRezultati konkurentnog dohvata:")
    print("Trajanje:", round(trajanje, 3), "sekundi")
    print("Uspješna očitanja:", uspjesni)

    return trajanje, uspjesni


async def main():

    timeout = aiohttp.ClientTimeout(total=10)

    async with aiohttp.ClientSession(
        timeout=timeout
    ) as session:

        await prijava(session)

        # 1. Sekvencijalno
        rezultat1 = await sekvencijalno(session)

        # 2. Konkurentno - najviše 2 zahtjeva
        rezultat2 = await konkurentno(session, 2)

        # 3. Konkurentno - najviše 6 zahtjeva
        rezultat3 = await konkurentno(session, 6)

        print("\n========== ZAVRŠNA TABLICA ==========")

        print("Sekvencijalno:")
        print(rezultat1)

        print("Konkurentno (2):")
        print(rezultat2)

        print("Konkurentno (6):")
        print(rezultat3)


if __name__ == "__main__":
    asyncio.run(main())
