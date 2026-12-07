from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.logging import configure_logging, get_logger
import uvicorn

# 初始化日志系统
configure_logging(settings.logging.level)
logger = get_logger(__name__)


from contextlib import asynccontextmanager

# 生命周期管理（预留）
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info(f"【{settings.app.name}】应用启动中...")
    from app.infra.database import check_database, close_database
    from app.infra.checkpointer import init_checkpointer , close_checkpointer
    # from app.agents.insurance_advisor import init_insurance_agent
    from app.agents.orchestrator import init_insurance_orchestrator
    from app.rag import close_rag
    try:
        # 1.导入数据库管理函数，完成初始化
        await check_database()
        # 2.初始化checkpointer
        checkpointer = await init_checkpointer()
        # 3.初始化保险顾问
        # 初始化Agent，并将其保存到FastAPI的全局state中 ，一切进入FastAPI的请求都共享这个State
        app.state.agent = init_insurance_orchestrator(checkpointer) # app.state 是FastAPI的共享状态，用来保存与当前 FastAPI 应用实例共同存在的对象，state是可以向里面随意扩展的
    
        yield #  yield  之前的代码在程序开始前执行  之后的代码在程序结束后执行
    finally:
        # 2.关闭数据库连接池
        logger.info("应用关闭中... ")
        close_rag()  # 关闭rag rag中是使用了数据库，所以在数据库之前关闭
        await close_database()
        await close_checkpointer()

# 初始化FastAPI实例
app = FastAPI(
    title=settings.app.name,
    debug=settings.app.debug,
    lifespan=lifespan,
)


#测试接口，检查健康
@app.get("/health", summary="健康检测接口")
async def health_check() -> dict[str, str]:
    logger.info("执行健康检查")
    return {"status": "ok"}

from app.core.exceptions import ApplicationError
from fastapi.responses import JSONResponse 
from fastapi import Request
@app.exception_handler(ApplicationError) # 全局异常处理器要写在Fastapi的实例对象app后面  以及router挂在前面
async def handle_exception(request: Request, exc: ApplicationError): # 参数一：请求   参数二：要捕获的异常
    logger.error(f"处理异常：请求路径：{request.url} {exc.message}")
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "code": exc.code, 
            "message": exc.message
        }
    )


from app.modules.product.router import router as product_router 
from app.modules.chat_thread.router import router as chat_thread_router
from app.modules.chat.router import router as chat_router

app.include_router(product_router)
app.include_router(chat_thread_router)
app.include_router(chat_router)

import sys

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host=settings.app.host,
        port=settings.app.port,
        reload=False,
        loop= "asyncio:SelectorEventLoop" if sys.platform == "win32" else "auto",
    )

