import asyncio


async def dohvati_brzinu(kamera_id):
    if kamera_id == 1:
        await asyncio.sleep(0.2)
        return 48
    if kamera_id == 2:
        await asyncio.sleep(2)
        return 65
    if kamera_id == 3:
        await asyncio.sleep(0.1)
        raise ConnectionError("Greška u povezivanju")
    if kamera_id == 4:
        await asyncio.sleep(0.4)
        return 52


async def obradi_ocitanje(kamera_id):
    try:
        brzina = await asyncio.wait_for(dohvati_brzinu(kamera_id), timeout=1)
        print(f"Kamera {kamera_id}: {brzina} km/h")
        return brzina
    except asyncio.TimeoutError:
        print(f"Kamera {kamera_id}: istek vremena")
    except ConnectionError:
        print(f"Kamera {kamera_id}: greška u vezi")
    return None


async def main():
    zadaci = [obradi_ocitanje(i) for i in range(1, 5)]
    rezultati = await asyncio.gather(*zadaci)

    brzine = [b for b in rezultati if b is not None]

    if brzine:
        prosjek = sum(brzine) / len(brzine)
        print(f"\nProsječna brzina: {prosjek:.0f} km/h")
    else:
        print("\nNema uspješnih očitanja.")


if __name__ == "__main__":
    asyncio.run(main())