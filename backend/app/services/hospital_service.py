from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.hospital import Hospital
from app.models.user import User, UserRole
from app.schemas.hospital import HospitalCreate, HospitalUpdate
from app.utils.security import hash_password


async def get_hospitals(db: AsyncSession, skip: int = 0, limit: int = 20):
    result = await db.execute(select(Hospital).offset(skip).limit(limit))
    return result.scalars().all()


async def get_hospital(db: AsyncSession, hospital_id: int) -> Hospital | None:
    result = await db.execute(select(Hospital).where(Hospital.id == hospital_id))
    return result.scalar_one_or_none()


async def get_hospital_by_user_id(db: AsyncSession, user_id: int) -> Hospital | None:
    result = await db.execute(select(Hospital).where(Hospital.user_id == user_id))
    return result.scalar_one_or_none()


async def create_hospital(db: AsyncSession, data: HospitalCreate, email: str, password: str) -> Hospital:
    user = User(email=email, password_hash=hash_password(password), role=UserRole.HOSPITAL)
    db.add(user)
    await db.flush()

    hospital = Hospital(user_id=user.id, **data.model_dump())
    db.add(hospital)
    await db.commit()
    await db.refresh(hospital)
    return hospital


async def update_hospital(db: AsyncSession, hospital: Hospital, data: HospitalUpdate) -> Hospital:
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(hospital, field, value)
    await db.commit()
    await db.refresh(hospital)
    return hospital


async def delete_hospital(db: AsyncSession, hospital: Hospital) -> None:
    user = await db.get(User, hospital.user_id)
    await db.delete(hospital)
    if user:
        await db.delete(user)
    await db.commit()
