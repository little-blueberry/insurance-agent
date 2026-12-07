from typing import Annotated
from uuid import UUID
from fastapi import APIRouter, Depends, Header , Request
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import Response, status
from app.modules.chat_thread.schemas import ChatHistoryResponse

from app.infra.database import get_session
from app.modules.chat_thread.schemas import ChatThreadResponse , ChatThreadCreate
from .service import ChatThreadService

router = APIRouter(prefix = "/api/v1/chat-threads", tags=["会话管理的接口"])

def get_service(request:Request , session:AsyncSession = Depends(get_session))->ChatThreadService:
    return ChatThreadService(
        session=session,
        agent=request.app.state.agent,
    )

@router.post("", response_model=ChatThreadResponse)
async def create_chat_thread(
    request: ChatThreadCreate,
    user_id: Annotated[int, Header(alias="x-user-id")], # annotated是一个注解，第一个值是参数类型，第二个是来源，来源于header中的x-user-id
    service:ChatThreadService = Depends(get_service),
):
    """创建会话"""
    
    return await service.add(user_id, request.title)


# 获取会话列表
@router.get("", response_model=list[ChatThreadResponse])
async def list_by_user_id(
    user_id: Annotated[int, Header(alias="x-user-id")], # annotated是一个注解，第一个值是参数类型，第二个是来源，来源于header中的x-user-id
    service:ChatThreadService = Depends(get_service),
):
    """创建会话"""
    
    return await service.list_by_user_id(user_id)

# 重命名会话
@router.patch("/{thread_id}",response_model=ChatThreadResponse)
async def rename(
        user_id: Annotated[int, Header(alias="x-user-id")],  # 请求头里面的参数是不区分大小写的
        thread_id: UUID,
        request: ChatThreadCreate,
        service: ChatThreadService = Depends(get_service),
):
    """重命名会话"""

    return await service.rename(user_id, thread_id, request.title)



# 删除会话
from fastapi import Response, status

@router.delete(
    "/{thread_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_chat_thread(
    thread_id: UUID,
    user_id: Annotated[int, Header(alias="x-user-id")],
    service: ChatThreadService = Depends(get_service),
) -> Response:
    """删除指定会话"""

    await service.delete(thread_id, user_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# 获取会话
@router.get("/{thread_id}/messages", response_model=ChatHistoryResponse)
async def get_chat_history(
    thread_id: UUID,
    user_id: Annotated[int, Header(alias="x-user-id")],
    service: ChatThreadService = Depends(get_service),
):
    """查询指定会话的历史消息"""

    return await service.get_chat_history(thread_id, user_id)


