import asyncio

import aiohttp

BAZNI_URL = "http://10.111.1.161:8000"  
EMAIL = "mkuric@unipu.hr"              
LOZINKA = "YK5D5D"

async def health(session: aiohttp.ClientSession) -> None:
    async with session.get(f"{BAZNI_URL}/health") as resp:
        print("GET /health ->", resp.status, await resp.text())


async def login(session: aiohttp.ClientSession) -> str:
    payload = {"unipu_email": EMAIL, "lozinka": LOZINKA}
    async with session.post(f"{BAZNI_URL}/auth/login", json=payload) as resp:
        resp.raise_for_status()
        data = await resp.json()
        return data["access_token"]


async def dohvati_kamere(session: aiohttp.ClientSession, token: str):
    headers = {"Authorization": f"Bearer {token}"}
    async with session.get(f"{BAZNI_URL}/kamere", headers=headers) as resp:
        resp.raise_for_status()
        return await resp.json()


async def main() -> None:
    timeout = aiohttp.ClientTimeout(total=10)
    async with aiohttp.ClientSession(timeout=timeout) as session:
        await health(session)

        token = await login(session)
        print("Login OK, token dobiven.") 

        kamere = await dohvati_kamere(session, token)
        if isinstance(kamere, dict):
            kamere = kamere.get("kamere", kamere)

        for k in kamere:
            print(k) 

if __name__ == "__main__":
    asyncio.run(main())