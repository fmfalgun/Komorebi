from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime


# User Schemas
class UserCreate(BaseModel):
    email: EmailStr
    password: str
    full_name: Optional[str] = None


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: int
    email: str
    full_name: Optional[str]
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str


# Profile Schemas
class UserProfileCreate(BaseModel):
    linkedin_profile_url: Optional[str] = None
    preferred_locations: Optional[List[str]] = None
    preferred_companies: Optional[List[str]] = None
    company_types: Optional[List[str]] = None


class UserProfileUpdate(BaseModel):
    linkedin_profile_url: Optional[str] = None
    preferred_locations: Optional[List[str]] = None
    preferred_companies: Optional[List[str]] = None
    company_types: Optional[List[str]] = None


class UserProfileResponse(BaseModel):
    id: int
    user_id: int
    linkedin_profile_url: Optional[str]
    parsed_skills: Optional[List[str]]
    parsed_education: Optional[dict]
    parsed_experience: Optional[List[dict]]
    preferred_locations: Optional[List[str]]
    preferred_companies: Optional[List[str]]
    company_types: Optional[List[str]]
    resume_path: Optional[str]

    class Config:
        from_attributes = True


# LinkedIn Credentials
class LinkedInCredentialsCreate(BaseModel):
    linkedin_email: str
    linkedin_password: str


class LinkedInCredentialsResponse(BaseModel):
    id: int
    user_id: int
    last_used: Optional[datetime]
    has_credentials: bool = True

    class Config:
        from_attributes = True


# Job Schemas
class JobResponse(BaseModel):
    id: int
    job_title: str
    company_name: str
    location: Optional[str]
    job_url: str
    description: Optional[str]
    posted_date: Optional[str]
    job_type: Optional[str]
    salary_range: Optional[str]
    match_reasons: Optional[List[str]]

    class Config:
        from_attributes = True


class JobSearchRequest(BaseModel):
    keywords: Optional[str] = None
    location: Optional[str] = None
    use_profile_preferences: bool = True


class JobSearchResponse(BaseModel):
    total_results: int
    jobs: List[JobResponse]
