from datetime import datetime

from pydantic import BaseModel, Field, field_validator


class OnboardingCreate(BaseModel):
    parent_name: str = Field(min_length=2, max_length=120)
    parent_phone: str = Field(min_length=8, max_length=32)
    child_phone: str = Field(min_length=8, max_length=32)
    morning_time: str = Field(description="24h HH:MM")

    @field_validator("morning_time")
    @classmethod
    def validate_hhmm(cls, value: str) -> str:
        parts = value.split(":")
        if len(parts) != 2:
            raise ValueError("Time must be HH:MM")
        hour, minute = parts
        if not (hour.isdigit() and minute.isdigit()):
            raise ValueError("Time must be HH:MM")
        h = int(hour)
        m = int(minute)
        if h < 0 or h > 23 or m < 0 or m > 59:
            raise ValueError("Time out of range")
        return f"{h:02d}:{m:02d}"


class OnboardingResponse(BaseModel):
    user_id: int
    is_active: bool
    message: str


class HealthResponse(BaseModel):
    status: str
    environment: str
    timestamp: datetime
