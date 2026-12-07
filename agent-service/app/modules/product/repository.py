# """
# 在SQLAlchemy 2.x中  将execute()和scalar()结合了  只执行scalar() 就包含了execute()
# 必须使用execute():
#      执行更新或删除操作
#      查询多列数据 - 并非完整对象的时候 - 例如 下面这个只需要查询name 和 price的时候
#      执行聚合查询 - 例如 统计总人数、求平均值
# """



from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.product.models import Product
from decimal import Decimal


class ProductRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def query_by_category(
        self,
        category: str | None = None,    # 给一个默认值 就不需要必须传
    ) -> list[Product]:
        # 1. 动态查询条件 组装查询条件
        # 1.1.默认只查询active状态的产品 上架的商品
        conditions = [Product.status == "active"]
        # 1.2.如果有category，则添加category过滤
        if category:
            conditions.append(Product.category == category)

        # 2.查询产品列表
        # 执行查询
        #  SELECT * FROM "product"
        #  WHERE status = 'active' AND category = 'medical' 
        #  ORDER BY id ASC
        products = await self.session.scalars(
            select(Product)
            .where(*conditions)
            .order_by(Product.id.asc())
        )
        return products.all()



    async def find_limited_by_category(
            self,
            category: str | None = None,
            premium_min: Decimal | None = None,   # premium_min表示保费下限
            limit: int = 10
    ) -> list[Product]:
        conditions = [
            Product.status == "active",
            Product.category == category,
        ]
        if premium_min is not None :
            conditions.append(Product.min_premium < premium_min)

        result = await self.session.execute(
            select(Product)
            .where(*conditions)
            .order_by(                                    # asc()  升序  desc()  降序
                Product.min_premium.asc().nullslast(),  #  在升序是默认null会排在前面  nullslast  在进行数据库排序时，强制将 NULL（空值）排在所有数据的最后面
                Product.id.asc()
            )
            .limit(limit)
        )
        return result.scalars().all()
        



    