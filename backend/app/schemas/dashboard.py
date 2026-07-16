from pydantic import BaseModel


class DashboardStats(BaseModel):
    total_donors: int
    total_hospitals: int
    total_units_available: int
    total_donations: int
    total_requests: int
    pending_requests: int
    emergency_requests: int
    upcoming_camps: int


class BloodGroupDistribution(BaseModel):
    blood_group: str
    count: int
