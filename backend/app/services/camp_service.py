from datetime import date

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.blood_camp import BloodCamp, CampStatus
from app.models.camp_registration import CampRegistration, RegistrationStatus
from app.schemas.blood_camp import BloodCampCreate, BloodCampUpdate


async def get_camps(db: AsyncSession, skip: int = 0, limit: int = 20, upcoming_only: bool = False):
    query = select(BloodCamp)
    if upcoming_only:
        query = query.where(BloodCamp.status == CampStatus.UPCOMING, BloodCamp.camp_date >= date.today())
    result = await db.execute(query.offset(skip).limit(limit).order_by(BloodCamp.camp_date.desc()))
    return result.scalars().all()


async def get_upcoming_camps(db: AsyncSession):
    result = await db.execute(
        select(BloodCamp)
        .where(BloodCamp.status == CampStatus.UPCOMING, BloodCamp.camp_date >= date.today())
        .order_by(BloodCamp.camp_date)
    )
    return result.scalars().all()


async def get_camp(db: AsyncSession, camp_id: int) -> BloodCamp | None:
    result = await db.execute(select(BloodCamp).where(BloodCamp.id == camp_id))
    return result.scalar_one_or_none()


async def create_camp(db: AsyncSession, data: BloodCampCreate) -> BloodCamp:
    camp = BloodCamp(**data.model_dump())
    db.add(camp)
    await db.commit()
    await db.refresh(camp)
    return camp


async def update_camp(db: AsyncSession, camp: BloodCamp, data: BloodCampUpdate) -> BloodCamp:
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(camp, field, value)
    await db.commit()
    await db.refresh(camp)
    return camp


async def delete_camp(db: AsyncSession, camp: BloodCamp) -> None:
    await db.delete(camp)
    await db.commit()


async def register_for_camp(db: AsyncSession, camp_id: int, donor_id: int) -> CampRegistration:
    existing = await db.execute(
        select(CampRegistration).where(
            CampRegistration.camp_id == camp_id,
            CampRegistration.donor_id == donor_id,
        )
    )
    if existing.scalar_one_or_none():
        raise ValueError("Already registered for this camp")

    reg = CampRegistration(
        camp_id=camp_id,
        donor_id=donor_id,
        registration_date=date.today(),
    )
    db.add(reg)
    await db.commit()
    await db.refresh(reg)
    return reg


async def get_camp_registrations(db: AsyncSession, camp_id: int):
    result = await db.execute(
        select(CampRegistration).where(CampRegistration.camp_id == camp_id)
    )
    return result.scalars().all()
