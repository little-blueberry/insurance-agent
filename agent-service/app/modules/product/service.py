from sqlalchemy.ext.asyncio import AsyncSession
from app.modules.product.repository import ProductRepository
from app.modules.product.models import Product


class ProductService:

    def __init__(self, session: AsyncSession) -> None:
        self.repository = ProductRepository(session)
        self.session = session

    async def list_products(self, category: str | None = None) -> list[Product]:
        return await self.repository.query_by_category(category)    


    from decimal import Decimal

    async def list_candidates(
            self,
            categories: list[str],    # categories: 是一个列表 
            premium_min: Decimal | None ,
            limit_per_category:int ,
    )-> list[Product]:
        candidates_products : list[Product] =[]

        for category in dict.fromkeys(categories):
            products = await self.repository.find_limited_by_category(
                category,
                premium_min,
                limit_per_category
            )
            candidates_products.extend(products)   
            # extend() 是将内容物解包并添加到candidates_products后面
            # append() 是将内容物直接添加到candidates_products后面

        return candidates_products


    