from decimal import Decimal
from langchain.tools import tool
from fastapi.encoders import jsonable_encoder
from app.infra.database import AsyncSessionFactory
from app.modules.product.schemas import ProductResponse
from app.modules.product.service import ProductService
from app.modules.product.models import Product

@tool
async def query_candidate_products( # 全部参数都有模型来决定，参数的默认值也由可以模型来决定
    category: list[str],
    premium_min: Decimal | None = None,
    limit_per_category: int = 5,
) :
    """
    根据险种和保费条件查询可用于推荐的候选保险产品。当用户咨询具体保险产品或需要保险产品推荐时使用。
        Args:
        premium_min:最低保费上，可是参数，只返回最低保费小于该值的产品。
        limit_per_category:每个险种最多返回的产品数量，可选参数，默认5
        categories:产品分类列表,可选值为 medical、critical_illness、life、accident
    """
    async with AsyncSessionFactory() as session: # 直接手动获取一个session 不可以使用get_session() 这个是给router使用的
        # 1.初始化Service
        service = ProductService(session) 
        # 2.调用Service ， 得到产品
        products:list[Product] = await service.list_candidates(
            category,
            premium_min,
            limit_per_category
        )
        # 3.返回结果给AI ， 最好转换为json返回
        return jsonable_encoder(products) # Fastapi 内置的 自动转json的方法


@tool
async def query_product_clause(
    query: str,
    k: int,
    product_id: int,
) -> str:
    """查询指定保险产品的条款内容。

    Args:
        query: 需要从保险条款中查询的问题。
        product_id: 保险产品ID。
    """
    from app.rag import retriever
    
    chunks = await retriever.retrieve(query, k, product_id)
    if not chunks:
        return "没有查询到相关保险条款。"

    return "\n\n".join(
        f"章节：{' > '.join(chunk.section_path)}\n"
        f"内容：{chunk.content}"
        for chunk in chunks
    )


