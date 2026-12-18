import asyncio
import httpx


async def main():
    url = "https://api.github.com/search/repositories"

    params = {
        "q": "DINOv3",
        "per_page": 5,
    }

    async with httpx.AsyncClient(
        timeout=10.0
    ) as client:

        response = await client.get(
            url,
            params=params,
        )

        response.raise_for_status()

        data = response.json()

        print("搜索结果数量：", data["total_count"])

        for repo in data["items"]:
            print(
                repo["full_name"],
                repo["stargazers_count"],
            )


asyncio.run(main())