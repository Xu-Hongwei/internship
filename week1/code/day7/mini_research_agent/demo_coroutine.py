import asyncio

async def search(query: str) -> str:
    print(f"正在检索： {query}")
    return "论文检索结果"

async def main() -> None:

    print("创建协程对象")

    coro = search("Transformer")

    print("协程对象", coro)

    print("开始执行携程")

    result = await coro

    print("获得结果：", result)

if __name__ == "__main__":
    asyncio.run(main())