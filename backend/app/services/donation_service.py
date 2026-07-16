from datetime import date

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.donation import Donation, DonationStatus
from app.models.blood_inventory import BloodInventory
from app.schemas.donation import DonationCreate, DonationStatusUpdate


async def get_donations(db: AsyncSession, skip: int = 0, limit: int = 20):
    result = await db.execute(select(Donation).offset(skip).limit(limit).order_by(Donation.created_at.desc()))
    return result.scalars().all()


async def get_donation(db: AsyncSession, donation_id: int) -> Donation | None:
    result = await db.execute(select(Donation).where(Donation.id == donation_id))
    return result.scalar_one_or_none()


async def get_donations_by_donor(db: AsyncSession, donor_id: int):
    result = await db.execute(select(Donation).where(Donation.donor_id == donor_id).order_by(Donation.created_at.desc()))
    return result.scalars().all()


async def create_donation(db: AsyncSession, data: DonationCreate) -> Donation:
    donation = Donation(**data.model_dump())
    db.add(donation)
    await db.commit()
    await db.refresh(donation)
    return donation


async def update_donation_status(db: AsyncSession, donation: Donation, status: str) -> Donation:
    donation.status = DonationStatus(status)
    if status == "completed":
        donation.donation_date = date.today()
        # Add to inventory
        inventory = BloodInventory(
            blood_group=donation.blood_group,
            quantity_ml=donation.quantity_ml,
            donation_id=donation.id,
            expiry_date=date.today().replace(year=date.today().year + 1),
        )
        db.add(inventory)
        # Update donor's last donation date
        from app.models.donor import Donor
        donor = await db.get(Donor, donation.donor_id)
        if donor:
            donor.last_donation_date = date.today()

    await db.commit()
    await db.refresh(donation)
    return donation


async def get_donation_history(db: AsyncSession, user_role: str, user_id: int | None = None, donor_id: int | None = None):
    query = select(Donation)
    if user_role == "donor" and donor_id:
        query = query.where(Donation.donor_id == donor_id)
    result = await db.execute(query.order_by(Donation.created_at.desc()))
    return result.scalars().all()
