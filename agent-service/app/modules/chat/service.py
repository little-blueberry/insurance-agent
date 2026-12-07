from langchain_core.messages import HumanMessage , AIMessage
from langgraph.graph.state import CompiledStateGraph
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi.sse import ServerSentEvent
from collections.abc import AsyncIterator
from langgraph.stream import CustomTransformer
from aiostream import stream as astream
from app.agents.schemas import AdditionalInfo

from app.modules.chat.schemas import ChatRequest
from app.modules.chat_thread.exceptions import ChatThreadNotFoundError
from app.modules.chat_thread.repository import ChatThreadRepository


class ChatService:
    def __init__(self, session: AsyncSession, agent: CompiledStateGraph):
        self.repository = ChatThreadRepository(session)
        self.agent = agent

    async def chat_stream( self , user_id: int , request: ChatRequest) -> AsyncIterator[ServerSentEvent]:
        """实现Agent流式对话的函数"""
        # 1.校验会话是否属于当前用户
        thread = await self.repository.required_owner(
            user_id,
            request.thread_id,
        )
        if thread is None:
            raise ChatThreadNotFoundError()

        # 2.调用Agent
        # 2.1.消息输入 -- 组织消息  
        _input = {"messages": [HumanMessage(content=request.message)]}
        # 2.2.会话ID -- 组织config ， 实现会话记忆
        config = {"configurable": {"thread_id": str(request.thread_id)}}
        # 2.3.调用Agent  使用v3协议获取异步事件流
        stream = await self.agent.astream_events(
            _input,
            config,
            version="v3",
            transformers=[CustomTransformer],
        )

        # 2.2.1.记录AIMessage的ID和引用信息
        final_message_id: str | None = None
        additional_info: AdditionalInfo = {}



        # # 返回结果  只读取消息中的文本增量
        # async for message in stream.messages:
        #     async for chunk in message.text:
        #         yield ServerSentEvent(data=chunk,event="message")


    # astream_events的v3模式中，stream.messages只能处理父Graph的消息流，无法处理子Graph的消息流。
    # 所以在前端接收不到子图的stream
    # 解决方案有两种：
    # 方式1、 使用stream.subgraphs (这种方式比较麻烦)： 分别向从stream中获取两种不同类型的时间  
    # - messages：父Graph消息流   - subgraphs：子Graph消息流
    # uv add aiostream  使用 合并异步事件流  如下：
        # # 2.3.只读取消息中的文本增量
        # async def stream_messages():
        #     async for message in stream.messages:
        #         async for text in message.text:
        #             yield ServerSentEvent(data=text, event="message")

        # # 2.4.判断是否有subgraphs事件
        # async def stream_subgraphs():
        #     async for sub_stream in stream.subgraphs:
        #         async for message in sub_stream.messages:
        #             async for text in message.text:
        #                 yield ServerSentEvent(data=text, event="message")

        # # 2.5.合并Message处理和subgraphs事件处理
        # merged = astream.merge(stream_messages(), stream_subgraphs())
        # async with merged.stream() as streamer:
        #     async for event in streamer:
        #         yield event


        # 方式2、自定义stream  就是不使用官方的stream.messages，而是自定义stream的处理逻辑
        async for event in stream:
            method = event['method']
            # 判断事件类型，可以是messages、interrupts等等
            if method == 'messages':
                data = event['params']['data'][0]
                if isinstance(data, AIMessage):
                    yield ServerSentEvent(data=data.text, event="message")
                elif data.get('delta') and data['delta'].get('text'):
                    yield ServerSentEvent(data=data['delta'].get('text'), event="message")
                elif data.get('event') == 'message-start' and data.get('id'):
                    # 第一个消息片段会传递Message的id
                    final_message_id = data.get('id')


            if method == 'custom':
                    data = event["params"]["data"]
                    if isinstance(data, dict) and data.get("type") == "additional_info":
                        additional_info = data.get("data", {})
                        yield ServerSentEvent(data=additional_info, event="additional_info")

            if final_message_id and additional_info:
                    # 将additional_info更新到state中
                    await self.agent.aupdate_state(
                        config,
                        {"additional_info": {final_message_id: additional_info}}    
                    )    




         # 2.4.返回结束标识
        yield ServerSentEvent(data="[DONE]", event="done")