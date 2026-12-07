from sqlalchemy.ext.asyncio import AsyncSession 
from sqlalchemy import select
from uuid import UUID
from app.modules.chat_thread.models import ChatThread

class ChatThreadRepository:

    def __init__(self, session: AsyncSession):
        self.session = session

    # async def add(self ,user_id: int, title: str)-> ChatThread:
    #     chat_thread = ChatThread(user_id=user_id, title=title)
    #     self.session.add(chat_thread)
    #     return chat_thread

    # 新增会话
    # 这里的和上面不同的是 add() 只负责将对象加入当前Session ， 事物由Service统一管理
    #也就是说repository只负责数据操作 （数据库的增删改查）
    async def add(self, chat_thread: ChatThread):
        self.session.add(chat_thread)



    # 查询会话列表
    async def list_by_user_id(self, user_id: int):
        # 1.根据user_id查询会话列表
        threads = await self.session.scalars(  # 也可以使用execute() ，简化使用sccalars() ，一样的效果
            select(ChatThread)
            .where(ChatThread.user_id == user_id)
            .order_by(ChatThread.updated_at.desc(),ChatThread.created_at.desc())
        )
        # 2.返回会话列表
        return threads.all()



    # 重命名会话
    async def required_owner(self, user_id: int , thread_id: UUID):
        return await self.session.scalar(    # 仅在repository中执行增删改查的操作，所以这里仅查询，update的操作放在service
            # select * from chat_threads where id = ? and user_id = ?
            select(ChatThread)
            .where(ChatThread.id == thread_id , ChatThread.user_id == user_id)
        )


    # 删除会话
    async def delete(self, thread: ChatThread) -> None:
        await self.session.delete(thread)



