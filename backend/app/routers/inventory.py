from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import require_admin_or_hospital, require_admin
from app.models.user import User
from app.schemas.blood_inventory import InventoryCreate, InventoryUpdate, InventoryResponse
from app.services import inventory_service

router = APIRouter(prefix="/api/inventory", tags=["Inventory"])


@router.get("/", response_model=list[InventoryResponse])
async def list_inventory(
    skip: int = Query(0), limit: int = Query(20),
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_admin_or_hospital),
):
    return await inventory_service.get_inventory(db, skip, limit)


@router.post("/", response_model=InventoryResponse, status_code=status.HTTP_201_CREATED)
async def create_inventory_item(
    data: InventoryCreate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_admin),
):
    return await inventory_service.create_inventory_item(db, data)


@router.get("/summary")
async def inventory_summary(
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_admin_or_hospital),
):
    return await inventory_service.get_inventory_summary(db)


@router.get("/blood-group/{group}")
async def inventory_by_group(
    group: str,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_admin_or_hospital),
):
    return await inventory_service.get_inventory_by_blood_group(db, group)


@router.get("/{item_id}", response_model=InventoryResponse)
async def get_inventory_item(
    item_id: int,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_admin_or_hospital),
):
    item = await inventory_service.get_inventory_item(db, item_id)
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")
    return item


@router.put("/{item_id}", response_model=InventoryResponse)
async def update_inventory_item(
    item_id: int,
    data: InventoryUpdate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_admin),
):
    item = await inventory_service.get_inventory_item(db, item_id)
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")
    return await inventory_service.update_inventory_item(db, item, data)
