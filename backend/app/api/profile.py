from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.user import UserProfile, LinkedInCredentials
from app.models.schemas import (
    UserProfileCreate, UserProfileUpdate, UserProfileResponse,
    LinkedInCredentialsCreate, LinkedInCredentialsResponse
)
from app.api.auth import get_current_user
from app.utils.encryption import encrypt_data, decrypt_data
from app.services.resume_parser import parse_resume
from app.core.config import settings
import os
import shutil
from datetime import datetime

router = APIRouter()


@router.get("/profile", response_model=UserProfileResponse)
def get_profile(current_user = Depends(get_current_user), db: Session = Depends(get_db)):
    """Get current user's profile."""
    profile = db.query(UserProfile).filter(UserProfile.user_id == current_user.id).first()

    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profile not found"
        )

    return profile


@router.put("/profile", response_model=UserProfileResponse)
def update_profile(
    profile_update: UserProfileUpdate,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update user profile."""
    profile = db.query(UserProfile).filter(UserProfile.user_id == current_user.id).first()

    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profile not found"
        )

    # Update fields
    if profile_update.linkedin_profile_url is not None:
        profile.linkedin_profile_url = profile_update.linkedin_profile_url
    if profile_update.preferred_locations is not None:
        profile.preferred_locations = profile_update.preferred_locations
    if profile_update.preferred_companies is not None:
        profile.preferred_companies = profile_update.preferred_companies
    if profile_update.company_types is not None:
        profile.company_types = profile_update.company_types

    db.commit()
    db.refresh(profile)

    return profile


@router.post("/profile/resume")
async def upload_resume(
    file: UploadFile = File(...),
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Upload and parse resume."""
    # Validate file type
    if not file.filename.endswith('.pdf'):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only PDF files are supported"
        )

    # Create upload directory if not exists
    upload_dir = settings.UPLOAD_DIR
    os.makedirs(upload_dir, exist_ok=True)

    # Save file
    file_path = os.path.join(upload_dir, f"{current_user.id}_{file.filename}")
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # Parse resume
    try:
        parsed_data = parse_resume(file_path)

        # Update profile with parsed data
        profile = db.query(UserProfile).filter(UserProfile.user_id == current_user.id).first()
        profile.resume_path = file_path
        profile.parsed_skills = parsed_data.get("skills", [])
        profile.parsed_education = parsed_data.get("education", {})
        profile.parsed_experience = parsed_data.get("experience", [])

        db.commit()

        return {
            "message": "Resume uploaded and parsed successfully",
            "parsed_data": {
                "skills": parsed_data.get("skills", []),
                "education": parsed_data.get("education", {}),
                "experience_count": len(parsed_data.get("experience", []))
            }
        }

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error parsing resume: {str(e)}"
        )


@router.post("/profile/linkedin-credentials", response_model=LinkedInCredentialsResponse)
def save_linkedin_credentials(
    credentials: LinkedInCredentialsCreate,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Save LinkedIn credentials (encrypted)."""
    # Check if credentials already exist
    existing = db.query(LinkedInCredentials).filter(
        LinkedInCredentials.user_id == current_user.id
    ).first()

    # Encrypt credentials
    encrypted_email = encrypt_data(credentials.linkedin_email)
    encrypted_password = encrypt_data(credentials.linkedin_password)

    if existing:
        # Update existing
        existing.encrypted_email = encrypted_email
        existing.encrypted_password = encrypted_password
        existing.last_used = datetime.utcnow()
        db.commit()
        db.refresh(existing)
        return existing
    else:
        # Create new
        new_creds = LinkedInCredentials(
            user_id=current_user.id,
            encrypted_email=encrypted_email,
            encrypted_password=encrypted_password
        )
        db.add(new_creds)
        db.commit()
        db.refresh(new_creds)
        return new_creds


@router.get("/profile/linkedin-credentials", response_model=LinkedInCredentialsResponse)
def get_linkedin_credentials_status(
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Check if LinkedIn credentials are saved."""
    credentials = db.query(LinkedInCredentials).filter(
        LinkedInCredentials.user_id == current_user.id
    ).first()

    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="LinkedIn credentials not found"
        )

    return credentials
