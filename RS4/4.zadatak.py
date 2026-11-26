import asyncio
import time

aktivnih = 0
maks_aktivnih = 0


async def obradi_zahtjev(broj, semafor):
    global aktivnih, maks_aktivnih

    async with semafor:
        aktivnih += 1
        maks_aktivnih = max(maks_aktivnih, aktivnih)
        print(f"Zahtjev {broj} počinje (aktivnih: {aktivnih})")

        await asyncio.sleep(1)

        aktivnih -= 1
        print(f"Zahtjev {broj} završava (aktivnih: {aktivnih})")


async def main():
    global aktivnih, maks_aktivnih

    for limit in (3, 4):
        aktivnih = 0
        maks_aktivnih = 0

        print(f"\nOgraničenje: {limit}")
        semafor = asyncio.Semaphore(limit)
        t0 = time.perf_counter()

        zadaci = [obradi_zahtjev(i, semafor) for i in range(1, 9)]
        await asyncio.gather(*zadaci)

        print(f"Najveći broj aktivnih: {maks_aktivnih} ({time.perf_counter() - t0:.2f}s)")


if __name__ == "__main__":
    asyncio.run(main())