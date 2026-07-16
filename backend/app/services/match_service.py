from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.donor import Donor
from app.models.blood_request import BloodRequest
from app.utils.validators import get_compatible_blood_groups
from app.utils.geo import haversine


async def find_eligible_donors(
    db: AsyncSession,
    request_id: int,
    max_distance_km: float = 50.0,
    max_results: int = 20,
) -> list[dict]:
    request = await db.get(BloodRequest, request_id)
    if not request:
        raise ValueError("Request not found")

    compatible_groups = get_compatible_blood_groups(request.blood_group.value)

    result = await db.execute(
        select(Donor)
        .where(
            Donor.blood_group.in_(compatible_groups),
            Donor.is_available == True,
        )
    )
    donors = result.scalars().all()

    # For geolocation filtering: if we have hospital lat/lng from request
    # In practice, hospital lat/lng would come from the hospital record
    # For now, return donors sorted by blood group match quality
    scored = []
    for donor in donors:
        score = 0
        # Exact blood group match gets bonus
        if donor.blood_group == request.blood_group:
            score += 10
        # Recently donated donors get lower priority
        if donor.last_donation_date:
            from datetime import date
            days_since = (date.today() - donor.last_donation_date).days
            if days_since < 90:
                continue  # Skip donors in cooldown
            score += min(days_since / 30, 12)
        scored.append({"donor": donor, "score": score})

    scored.sort(key=lambda x: x["score"], reverse=True)
    return [
        {
            "donor_id": d["donor"].id,
            "first_name": d["donor"].first_name,
            "last_name": d["donor"].last_name,
            "blood_group": d["donor"].blood_group.value,
            "phone": d["donor"].phone,
            "city": d["donor"].city,
            "state": d["donor"].state,
            "latitude": d["donor"].latitude,
            "longitude": d["donor"].longitude,
            "distance_km": None,  # Would be computed if hospital coords available
            "score": d["score"],
        }
        for d in scored[:max_results]
    ]
