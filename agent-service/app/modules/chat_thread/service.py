from sqlalchemy.ext.asyncio import AsyncSession
from app.modules.chat_thread.repository import ChatThreadRepository
from app.modules.chat_thread.models import ChatThread
from .exceptions import ChatThreadNotFoundError
from langchain_core.messages import AIMessage, HumanMessage
from uuid import UUID
from langgraph.graph.state import CompiledStateGraph
from app.modules.chat_thread.schemas import ChatHistoryResponse,ChatMessageResponse
from app.agents.schemas import AdditionalInfo
from app.core.logging import get_logger
logger = get_logger(__name__)


class ChatThreadService:

    def __init__(self, session: AsyncSession ,agent: CompiledStateGraph) -> None:
        self.repository = ChatThreadRepository(session)
        self.session = session
        self.agent = agent

    async def add(self , user_id: int , title: str):
        # 对service的补充，让repository里面只进行增删改查的数据操作，service里面放业务
        # 用上下文管理器，开启事物，运行完成，自动commit，出现异常，自动rollback
        async with self.session.begin():  # 在service里面开启业务而不是在repository里面开启可以保证service里面的操作是一个事务，保证service里面的操作同事成功或同时失败
            # 创建一个对象，对象 映射 到数据库 一条数据
            chat_thread = ChatThread(user_id=user_id , title=title)
            # 新增对象，就是插入一条数据
            await self.repository.add(chat_thread)

            return chat_thread


    # 获取会话列表
    async def list_by_user_id(self, user_id: int):
        return await self.repository.list_by_user_id(user_id)


    # 重命名会话
    async def rename(self, user_id: int, id: str, title: str):
        async with self.session.begin():
            # 1.查询会话，校验会话是否属于当前用户
            chat_thread = await self.repository.required_owner(user_id,id)
            if not chat_thread:
                raise ChatThreadNotFoundError()  # 抛出自定义异常
            # 2.修改标题
            chat_thread.title = title
            # 3.刷新数据 
            await self.session.flush()  # 将修改的数据写进数据库
            await self.session.refresh(chat_thread) # 手动刷新一下chat_thread确保拿到的所有数据都是最新的，例如updated_at
            # 4.查询
            return chat_thread


    
    # 获取历史会话
    async def get_chat_history(
            self,
            thread_id: UUID,
            user_id: int,
    ) -> ChatHistoryResponse:
    # 1.校验会话归属 验证该会话是否属于该用户
        thread = await self.repository.required_owner(user_id, thread_id)
        if thread is None:
            raise ChatThreadNotFoundError

        # 2.读取Agent最新状态
        config = {"configurable": {"thread_id": str(thread_id)}}
        snapshot = await self.agent.aget_state(config)
        additional_infos = snapshot.values.get("additional_info", {})

        # 3.只保留用户消息和AI消息
        messages = []
        for message in snapshot.values.get("messages", []): # get 方式可以给默认值 ，此代码若无message 则返回空
            if isinstance(message, HumanMessage):   # isinstance() 判断对象是否是某个类
                role = "user"
            elif isinstance(message, AIMessage):
                role = "assistant"
            else:
                continue

            if message.text:
                messages.append(
                    ChatMessageResponse(
                        role=role,
                        content=message.text,
                        additional_info=additional_infos.get(message.id),
                    )
                )

        return ChatHistoryResponse(
            thread_id=thread_id,
            messages=messages,
        )  


    # 删除会话
    async def delete(
        self,
        thread_id: UUID,
        user_id: int,
    ) -> None:
        async with self.session.begin():
            # 1.校验会话归属
            thread = await self.repository.required_owner(user_id,thread_id )
            if thread is None:
                raise ChatThreadNotFoundError()
         

            # 2.删除Checkpointer中的会话状态
            await self.agent.checkpointer.adelete_thread(str(thread_id))

            # 3.删除会话元数据
            await self.repository.delete(thread)




