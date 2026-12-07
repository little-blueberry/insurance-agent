from psycopg.rows import dict_row
from psycopg_pool import AsyncConnectionPool
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
from app.core.config import settings
from app.core.logging import get_logger
logger = get_logger(__name__)


# 1. 定义一个异步初始化函数
async def init_checkpointer():
    global checkpoint_pool, checkpointer # global 告诉 Python，在函数内部修改的变量，是函数外面（全局）的那个变量，而不是在函数内部新建一个同名的局部变量
    
    checkpoint_pool = AsyncConnectionPool(
        conninfo=settings.db.checkpoint_url,
        min_size=1,
        max_size=5,
        kwargs={
            "autocommit": True,
            "prepare_threshold": 0,
            "row_factory": dict_row,
        },
        open=False,
    )
    
    # 初始化连接
    await checkpoint_pool.open()
    # 等待连接池就绪
    await checkpoint_pool.wait()

    # 初始化checkpointer
    checkpointer = AsyncPostgresSaver(checkpoint_pool)
    # 自动建表
    await checkpointer.setup()
    logger.info("Checkpointer初始化成功~✅️")
    return checkpointer 

# 2. 提供一个关闭连接池的方法，供程序退出时调用
async def close_checkpointer()->None:
    """关闭数据库连接池"""
    await checkpoint_pool.close()
    logger.info("✅ Checkpointer 已关闭！")