from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.blood_inventory import BloodInventory, InventoryStatus
from app.schemas.blood_inventory import InventoryCreate, InventoryUpdate


async def get_inventory(db: AsyncSession, skip: int = 0, limit: int = 20):
    result = await db.execute(select(BloodInventory).offset(skip).limit(limit))
    return result.scalars().all()


async def get_inventory_item(db: AsyncSession, item_id: int) -> BloodInventory | None:
    result = await db.execute(select(BloodInventory).where(BloodInventory.id == item_id))
    return result.scalar_one_or_none()


async def create_inventory_item(db: AsyncSession, data: InventoryCreate) -> BloodInventory:
    item = BloodInventory(**data.model_dump())
    db.add(item)
    await db.commit()
    await db.refresh(item)
    return item


async def update_inventory_item(db: AsyncSession, item: BloodInventory, data: InventoryUpdate) -> BloodInventory:
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(item, field, value)
    await db.commit()
    await db.refresh(item)
    return item


async def get_inventory_summary(db: AsyncSession):
    result = await db.execute(
        select(BloodInventory.blood_group, func.sum(BloodInventory.quantity_ml), func.count(BloodInventory.id))
        .where(BloodInventory.status == InventoryStatus.AVAILABLE)
        .group_by(BloodInventory.blood_group)
    )
    return [
        {"blood_group": row[0].value if hasattr(row[0], 'value') else row[0], "total_ml": float(row[1] or 0), "count": row[2]}
        for row in result.all()
    ]


async def get_inventory_by_blood_group(db: AsyncSession, blood_group: str):
    result = await db.execute(
        select(BloodInventory).where(BloodInventory.blood_group == blood_group, BloodInventory.status == InventoryStatus.AVAILABLE)
    )
    return result.scalars().all()
