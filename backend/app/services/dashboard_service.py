from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.donor import Donor
from app.models.hospital import Hospital
from app.models.blood_inventory import BloodInventory, InventoryStatus
from app.models.donation import Donation
from app.models.blood_request import BloodRequest, RequestStatus
from app.models.blood_camp import BloodCamp, CampStatus
from datetime import date


async def get_dashboard_stats(db: AsyncSession, role: str | None = None) -> dict:
    total_donors = (await db.execute(select(func.count(Donor.id)))).scalar()
    total_hospitals = (await db.execute(select(func.count(Hospital.id)))).scalar()
    available_units = (await db.execute(
        select(func.count(BloodInventory.id)).where(BloodInventory.status == InventoryStatus.AVAILABLE)
    )).scalar()
    total_donations = (await db.execute(select(func.count(Donation.id)))).scalar()
    total_requests = (await db.execute(select(func.count(BloodRequest.id)))).scalar()
    pending_requests = (await db.execute(
        select(func.count(BloodRequest.id)).where(BloodRequest.status == RequestStatus.PENDING)
    )).scalar()
    emergency_requests = (await db.execute(
        select(func.count(BloodRequest.id)).where(BloodRequest.is_emergency == True)
    )).scalar()
    upcoming_camps = (await db.execute(
        select(func.count(BloodCamp.id)).where(
            BloodCamp.status == CampStatus.UPCOMING,
            BloodCamp.camp_date >= date.today(),
        )
    )).scalar()

    return {
        "total_donors": total_donors,
        "total_hospitals": total_hospitals,
        "total_units_available": available_units,
        "total_donations": total_donations,
        "total_requests": total_requests,
        "pending_requests": pending_requests,
        "emergency_requests": emergency_requests,
        "upcoming_camps": upcoming_camps,
    }


async def get_blood_group_distribution(db: AsyncSession):
    result = await db.execute(
        select(Donor.blood_group, func.count(Donor.id)).group_by(Donor.blood_group)
    )
    return [{"blood_group": row[0].value, "count": row[1]} for row in result.all()]


async def get_donation_trends(db: AsyncSession):
    result = await db.execute(
        select(func.date(Donation.created_at), func.count(Donation.id))
        .group_by(func.date(Donation.created_at))
        .order_by(func.date(Donation.created_at).desc())
        .limit(30)
    )
    return [{"date": str(row[0]), "count": row[1]} for row in result.all()]


async def get_request_trends(db: AsyncSession):
    result = await db.execute(
        select(func.date(BloodRequest.created_at), func.count(BloodRequest.id))
        .group_by(func.date(BloodRequest.created_at))
        .order_by(func.date(BloodRequest.created_at).desc())
        .limit(30)
    )
    return [{"date": str(row[0]), "count": row[1]} for row in result.all()]


async def get_recent_activity(db: AsyncSession, limit: int = 10):
    donations = await db.execute(
        select(Donation).order_by(Donation.created_at.desc()).limit(limit)
    )
    requests = await db.execute(
        select(BloodRequest).order_by(BloodRequest.created_at.desc()).limit(limit)
    )
    return {
        "recent_donations": [
            {"id": d.id, "donor_id": d.donor_id, "blood_group": d.blood_group.value, "status": d.status.value}
            for d in donations.scalars().all()
        ],
        "recent_requests": [
            {"id": r.id, "hospital_id": r.hospital_id, "blood_group": r.blood_group.value, "status": r.status.value, "is_emergency": r.is_emergency}
            for r in requests.scalars().all()
        ],
    }
