import asyncio
import aiohttp

URL = "https://catfact.ninja/fact"


async def dohvati_cinjenicu(session, broj):
    async with session.get(URL) as resp:
        resp.raise_for_status()
        data = await resp.json()
        print(f"Primljen odgovor #{broj}")
        return broj, data["fact"], data["length"]


async def main():
    async with aiohttp.ClientSession() as session:
        zadaci = [dohvati_cinjenicu(session, i) for i in range(1, 6)]
        rezultati = await asyncio.gather(*zadaci)

    broj, tekst, duljina = max(rezultati, key=lambda x: x[2])

    print(f"\nNajdulja činjenica (zahtjev #{broj}, {duljina} znakova):")
    print(tekst)


if __name__ == "__main__":
    asyncio.run(main())