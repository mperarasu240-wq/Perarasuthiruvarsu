from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.confirmed_donor import ConfirmedDonor, ConfirmedDonorStatus
from app.models.donation import Donation, DonationStatus


async def confirm_donor(db: AsyncSession, request_id: int, donor_id: int, notes: str | None = None) -> ConfirmedDonor:
    existing = await db.execute(
        select(ConfirmedDonor).where(
            ConfirmedDonor.request_id == request_id,
            ConfirmedDonor.donor_id == donor_id,
        )
    )
    cd = existing.scalar_one_or_none()

    if cd:
        cd.status = ConfirmedDonorStatus.CONFIRMED
        cd.notes = notes
    else:
        # Create a donation record for tracking
        donation = Donation(
            donor_id=donor_id,
            request_id=request_id,
            blood_group="O+",  # Will be set from donor
            status=DonationStatus.PENDING,
        )
        db.add(donation)
        await db.flush()

        cd = ConfirmedDonor(
            request_id=request_id,
            donor_id=donor_id,
            donation_id=donation.id,
            notes=notes,
        )
        db.add(cd)

    await db.commit()
    await db.refresh(cd)
    return cd


async def get_confirmed_donors_for_request(db: AsyncSession, request_id: int):
    result = await db.execute(
        select(ConfirmedDonor).where(ConfirmedDonor.request_id == request_id).order_by(ConfirmedDonor.created_at.desc())
    )
    return result.scalars().all()


async def get_confirmed_donors_for_donor(db: AsyncSession, donor_id: int):
    result = await db.execute(
        select(ConfirmedDonor).where(ConfirmedDonor.donor_id == donor_id).order_by(ConfirmedDonor.created_at.desc())
    )
    return result.scalars().all()


async def update_confirmed_donor_status(db: AsyncSession, cd: ConfirmedDonor, status: str) -> ConfirmedDonor:
    cd.status = ConfirmedDonorStatus(status)
    # Sync donation status
    if cd.donation_id:
        donation = await db.get(Donation, cd.donation_id)
        if donation:
            donation_status_map = {
                "confirmed": DonationStatus.PENDING,
                "on_the_way": DonationStatus.ON_THE_WAY,
                "arrived": DonationStatus.ON_THE_WAY,
                "completed": DonationStatus.COMPLETED,
                "cancelled": DonationStatus.REJECTED,
            }
            if status in donation_status_map:
                donation.status = donation_status_map[status]

    await db.commit()
    await db.refresh(cd)
    return cd
