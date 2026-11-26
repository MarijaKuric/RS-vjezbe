import asyncio

trajanja = [0.8, 0.6, 0.1]


async def dohvati_brzinu(pokusaj):
    await asyncio.sleep(trajanja[pokusaj - 1])
    return 54


async def dohvati_s_ponavljanjem():
    odgoda = 0.5

    for pokusaj in range(1, 4):
        print(f"\nPokušaj {pokusaj}:")
        try:
            brzina = await asyncio.wait_for(dohvati_brzinu(pokusaj), timeout=0.3)
            print(f"Uspjeh: {brzina} km/h")
            return brzina
        except asyncio.TimeoutError:
            print("Isteklo vrijeme.")
            if pokusaj < 3:
                print(f"Ponavljam za {odgoda}s...")
                await asyncio.sleep(odgoda)
                odgoda *= 2

    print("\nSva tri pokušaja neuspješna.")
    return None


async def main():
    rezultat = await dohvati_s_ponavljanjem()
    print(f"\nKonačni rezultat: {rezultat}")


if __name__ == "__main__":
    asyncio.run(main())