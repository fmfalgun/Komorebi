from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    profile = relationship("UserProfile", back_populates="user", uselist=False)
    linkedin_credentials = relationship("LinkedInCredentials", back_populates="user", uselist=False)
    saved_jobs = relationship("SavedJob", back_populates="user")
    search_history = relationship("SearchHistory", back_populates="user")


class UserProfile(Base):
    __tablename__ = "user_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=False, unique=True)
    linkedin_profile_url = Column(String)
    resume_path = Column(String)
    parsed_skills = Column(JSON)  # List of skills extracted from resume
    parsed_education = Column(JSON)  # Education details
    parsed_experience = Column(JSON)  # Work experience
    preferred_locations = Column(JSON)  # List of preferred locations
    preferred_companies = Column(JSON)  # List of preferred companies (optional)
    company_types = Column(JSON)  # Types of companies (startup, enterprise, etc.)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    user = relationship("User", back_populates="profile")


class LinkedInCredentials(Base):
    __tablename__ = "linkedin_credentials"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=False, unique=True)
    encrypted_email = Column(String, nullable=False)  # Encrypted LinkedIn email
    encrypted_password = Column(String, nullable=False)  # Encrypted LinkedIn password
    session_cookies = Column(JSON)  # Store session cookies for reuse
    last_used = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    user = relationship("User", back_populates="linkedin_credentials")


class SavedJob(Base):
    __tablename__ = "saved_jobs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=False)
    job_title = Column(String, nullable=False)
    company_name = Column(String, nullable=False)
    location = Column(String)
    job_url = Column(String, nullable=False)
    description = Column(Text)
    posted_date = Column(String)
    job_type = Column(String)  # Full-time, Part-time, Contract, etc.
    salary_range = Column(String)
    match_reasons = Column(JSON)  # Why this job matched (location, skills, etc.)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    user = relationship("User", back_populates="saved_jobs")


class SearchHistory(Base):
    __tablename__ = "search_history"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=False)
    search_query = Column(String)
    filters_used = Column(JSON)  # Location, company, etc.
    results_count = Column(Integer)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    user = relationship("User", back_populates="search_history")
