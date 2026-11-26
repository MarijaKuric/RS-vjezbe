import asyncio
import aiohttp

SIMULACIJA = True
URL = "https://catfact.ninja/fact"


class Status503Error(Exception):
    pass


async def dohvati_cinjenicu(session, broj, pokusaj):
    if SIMULACIJA:
        if broj == 2 and pokusaj == 1:
            await asyncio.sleep(2.5)
        elif broj == 5:
            await asyncio.sleep(0.1)
            raise Status503Error("503 Service Unavailable")
        else:
            await asyncio.sleep(0.1)

        return {"fact": f"Simulirana činjenica #{broj}", "length": 45}

    async with session.get(URL) as resp:
        if resp.status == 503:
            raise Status503Error("503 Service Unavailable")
        resp.raise_for_status()
        return await resp.json()


async def dohvati_s_ponavljanjem(session, broj, semafor):
    odgode = (0.5, 1)
    broj_pokusaja = 0

    for pokusaj in range(1, 4):
        try:
            async with semafor:
                broj_pokusaja += 1
                print(f"Zahtjev {broj}, pokušaj {pokusaj}")
                rezultat = await asyncio.wait_for(dohvati_cinjenicu(session, broj, pokusaj), timeout=2)

            print(f"Zahtjev {broj}: uspjeh - {rezultat['fact']}")
            return {"uspjeh": True, "pokusaji": broj_pokusaja, "fact": rezultat["fact"]}

        except asyncio.TimeoutError:
            print(f"Zahtjev {broj}: timeout")
        except Status503Error:
            print(f"Zahtjev {broj}: 503 Service Unavailable")
        except aiohttp.ClientResponseError as e:
            print(f"Zahtjev {broj}: HTTP greška {e.status}")
            return {"uspjeh": False, "pokusaji": broj_pokusaja, "fact": f"HTTP greška {e.status}"}
        except aiohttp.ClientError as e:
            print(f"Zahtjev {broj}: greška ({e})")
            return {"uspjeh": False, "pokusaji": broj_pokusaja, "fact": str(e)}

        if pokusaj < 3:
            odgoda = odgode[pokusaj - 1]
            print(f"Zahtjev {broj}: čekam {odgoda}s...")
            await asyncio.sleep(odgoda)

    return {"uspjeh": False, "pokusaji": broj_pokusaja, "fact": "Neuspjeh nakon 3 pokušaja"}


async def main():
    semafor = asyncio.Semaphore(3)

    async with aiohttp.ClientSession() as session:
        zadaci = [dohvati_s_ponavljanjem(session, i, semafor) for i in range(1, 9)]
        rezultati = await asyncio.gather(*zadaci)

    uspjesni = sum(1 for r in rezultati if r["uspjeh"])
    ukupno_pokusaja = sum(r["pokusaji"] for r in rezultati)

    print("\n--- Konačni rezultati ---")
    for i, r in enumerate(rezultati, start=1):
        status = r["fact"] if r["uspjeh"] else f"neuspjeh ({r['fact']})"
        print(f"Zahtjev {i} ({r['pokusaji']} pokušaja): {status}")

    print(f"\nStatistika: {uspjesni}/{len(rezultati)} uspješnih, ukupno {ukupno_pokusaja} pokušaja")


if __name__ == "__main__":
    asyncio.run(main())