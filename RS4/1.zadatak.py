import asyncio
import time


async def posalji_zahtjev(kamera_id, trajanje):
    print(f"Šaljem zahtjev kameri {kamera_id}...")
    await asyncio.sleep(trajanje)
    print(f"Odgovor kamere {kamera_id}.")
    return kamera_id


async def main():
    t0 = time.perf_counter()
    rezultati_sekv = [
        await posalji_zahtjev(1, 3),
        await posalji_zahtjev(2, 1),
        await posalji_zahtjev(3, 2)
    ]
    print(f"Sekvencijalno: {rezultati_sekv} ({time.perf_counter() - t0:.2f}s)\n")

    t0 = time.perf_counter()
    rezultati_kon = await asyncio.gather(
        posalji_zahtjev(1, 3),
        posalji_zahtjev(2, 1),
        posalji_zahtjev(3, 2)
    )
    print(f"Konkurentno: {rezultati_kon} ({time.perf_counter() - t0:.2f}s)")


if __name__ == "__main__":
    asyncio.run(main())