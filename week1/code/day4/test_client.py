import asyncio
import httpx

async def main():
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "http://127.0.0.1:8000/chat",
            json={"query": "hello", "temperature": 0.5},
        )
        print(response.status_code)
        print(response.json())

asyncio.run(main())