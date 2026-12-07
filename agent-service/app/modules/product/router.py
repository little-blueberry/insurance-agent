from fastapi import APIRouter , Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.infra.database import get_session
from app.modules.product.service import ProductService
from app.modules.product.schemas import ProductResponse
from decimal import Decimal
from fastapi import Query

router = APIRouter(
    prefix="/api/v1/products",
    tags=["产品管理相关接口"],
)

# 优化router 将路由中创建service 封装为一个方法
def get_product_service(session: AsyncSession = Depends(get_session)):
    service = ProductService(session)
    yield service



# list_products返回的是Product 路由返回的是ProductResponse  FastAPI 会自动转换 要Product中ProductResponse的部分
@router.get("", response_model=list[ProductResponse]) # 这里的返回类型和service中的类型不同也没事，FastAPI会去找这两种类型自动转换
async def list_products(
    category: str | None = None,
    service: ProductService = Depends(get_product_service),
) -> list[ProductResponse]:
    # 1. 创建service
    # service = ProductService(session) 封装为了一个方法，参数中依赖注入get_product_service
    # 2.执行查询
    return await service.list_products(category)


@router.get("candidates",response_model=list[ProductResponse])
async def list_candidates(
    category: list[str] =Query(min_length=1) ,  # categories 没有默认值 因此至少要传一个险种
    premium_min: Decimal | None = None,         # premium_min 必须大于0
    limit_per_category: int = 5,                # limit_per_category 限制在1~10之间 防止一次查询返回过多数据
    service: ProductService = Depends(get_product_service), 
) -> list[ProductResponse]:
    return await service.list_candidates(
        category,
        premium_min,
        limit_per_category
    )



