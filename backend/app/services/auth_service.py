from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User, UserRole
from app.models.donor import Donor
from app.models.hospital import Hospital
from app.schemas.auth import RegisterRequest
from app.utils.security import create_access_token, create_refresh_token, hash_password, verify_password


async def register_user(db: AsyncSession, data: RegisterRequest) -> User:
    existing = await db.execute(select(User).where(User.email == data.email))
    if existing.scalar_one_or_none():
        raise ValueError("Email already registered")

    role = UserRole(data.role)
    user = User(email=data.email, password_hash=hash_password(data.password), role=role)
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user


async def authenticate_user(db: AsyncSession, email: str, password: str) -> dict | None:
    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()
    if not user or not verify_password(password, user.password_hash) or not user.is_active:
        return None

    access_token = create_access_token({"sub": user.id})
    refresh_token = create_refresh_token({"sub": user.id})
    return {"access_token": access_token, "refresh_token": refresh_token, "token_type": "bearer"}


async def refresh_access_token(db: AsyncSession, refresh: str) -> dict | None:
    from app.utils.security import decode_token
    payload = decode_token(refresh)
    if not payload or payload.get("type") != "refresh":
        return None

    user_id = payload.get("sub")
    result = await db.execute(select(User).where(User.id == user_id, User.is_active == True))
    user = result.scalar_one_or_none()
    if not user:
        return None

    access_token = create_access_token({"sub": user.id})
    new_refresh = create_refresh_token({"sub": user.id})
    return {"access_token": access_token, "refresh_token": new_refresh, "token_type": "bearer"}


async def get_current_user_profile(db: AsyncSession, user: User) -> dict:
    profile = {"id": user.id, "email": user.email, "role": user.role.value, "is_active": user.is_active}

    if user.role == UserRole.DONOR:
        donor_result = await db.execute(select(Donor).where(Donor.user_id == user.id))
        donor = donor_result.scalar_one_or_none()
        if donor:
            profile["donor"] = {
                "id": donor.id, "first_name": donor.first_name, "last_name": donor.last_name,
                "blood_group": donor.blood_group.value if donor.blood_group else None,
                "phone": donor.phone, "city": donor.city, "is_available": donor.is_available,
            }
    elif user.role == UserRole.HOSPITAL:
        hosp_result = await db.execute(select(Hospital).where(Hospital.user_id == user.id))
        hospital = hosp_result.scalar_one_or_none()
        if hospital:
            profile["hospital"] = {
                "id": hospital.id, "name": hospital.name, "phone": hospital.phone, "city": hospital.city,
            }

    return profile
