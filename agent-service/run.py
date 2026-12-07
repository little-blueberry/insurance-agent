# run.py —— 项目启动入口，替代命令行 uvicorn
import os
import sys
import asyncio

# 1. 必须在所有 import 之前设置策略（双保险）
if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

# 2. Monkey Patch：强制覆盖 uvicorn 的事件循环工厂函数
import uvicorn.loops.asyncio
uvicorn.loops.asyncio.asyncio_loop_factory = lambda use_subprocess=False: asyncio.SelectorEventLoop

# 3. 导入 uvicorn 并启动
import uvicorn

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",  # 你的 FastAPI 应用路径
        host="0.0.0.0",
        port=8001,
        reload=True,      # 开发时开启热重载
        loop="asyncio",   # 显式指定使用 asyncio 事件循环
    )