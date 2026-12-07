from app.common.schemas import BaseSchema
from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, Field , field_validator
from typing import Any, Literal

class ChatThreadTitle(BaseModel):
    """聊天会话标题"""

    title: str = Field(min_length=1,max_length=200)

    # 这些注释 表示如果有值要传入，先执行注释中的对传入值进行处理的代码，之后再将值传入pydantic类型
    @field_validator("title",mode="before")
    @classmethod
    def normalize_title(cls,value:str) -> str:
        return value.strip()    # 自动对值进行 去空格 处理后 在传入值



class ChatThreadCreate(BaseSchema):  # 只要是传入的是请求体 就需要定义schema
    """创建聊天会话"""
    title: str       


class ChatThreadResponse(BaseSchema):
    """会话响应"""

    id: UUID
    title: str
    created_at: datetime
    updated_at: datetime


class ChatMessageResponse(BaseSchema):
    """历史消息"""

    role: Literal["user", "assistant"]
    content: str

class ChatHistoryResponse(BaseSchema):
    """会话历史响应"""

    thread_id : UUID
    messages: list[ChatMessageResponse]



