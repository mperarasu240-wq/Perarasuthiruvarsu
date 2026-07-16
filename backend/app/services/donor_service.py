from datetime import date

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.donor import Donor
from app.models.user import User, UserRole
from app.schemas.donor import DonorCreate, DonorUpdate
from app.utils.security import hash_password


async def get_donors(db: AsyncSession, skip: int = 0, limit: int = 20):
    result = await db.execute(select(Donor).offset(skip).limit(limit))
    return result.scalars().all()


async def get_donor(db: AsyncSession, donor_id: int) -> Donor | None:
    result = await db.execute(select(Donor).where(Donor.id == donor_id))
    return result.scalar_one_or_none()


async def get_donor_by_user_id(db: AsyncSession, user_id: int) -> Donor | None:
    result = await db.execute(select(Donor).where(Donor.user_id == user_id))
    return result.scalar_one_or_none()


async def create_donor(db: AsyncSession, data: DonorCreate, email: str, password: str) -> Donor:
    user = User(email=email, password_hash=hash_password(password), role=UserRole.DONOR)
    db.add(user)
    await db.flush()

    donor = Donor(user_id=user.id, **data.model_dump())
    db.add(donor)
    await db.commit()
    await db.refresh(donor)
    return donor


async def update_donor(db: AsyncSession, donor: Donor, data: DonorUpdate) -> Donor:
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(donor, field, value)
    await db.commit()
    await db.refresh(donor)
    return donor


async def delete_donor(db: AsyncSession, donor: Donor) -> None:
    user = await db.get(User, donor.user_id)
    await db.delete(donor)
    if user:
        await db.delete(user)
    await db.commit()


async def get_donor_eligibility(donor: Donor) -> dict:
    if not donor.last_donation_date:
        return {"donor_id": donor.id, "eligible": True, "days_since_last_donation": None, "message": "Eligible to donate - no prior donation recorded"}
    days = (date.today() - donor.last_donation_date).days
    if days >= 90:
        return {"donor_id": donor.id, "eligible": True, "days_since_last_donation": days, "message": "Eligible to donate"}
    return {"donor_id": donor.id, "eligible": False, "days_since_last_donation": days, "message": f"Not eligible. Wait {90 - days} more day(s)."}
