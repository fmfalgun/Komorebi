from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.core.config import settings
from app.models.user import UserProfile, LinkedInCredentials, SavedJob, SearchHistory
from app.models.schemas import JobSearchRequest, JobSearchResponse, JobResponse
from app.api.auth import get_current_user
from app.utils.encryption import decrypt_data
from app.services.linkedin_scraper import search_linkedin_jobs
from app.services.job_matcher import match_jobs_to_profile
from datetime import datetime, timedelta

router = APIRouter()


@router.post("/search", response_model=JobSearchResponse)
async def search_jobs(
    search_request: JobSearchRequest,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Search for jobs on LinkedIn using user's credentials."""

    # Get user profile
    profile = db.query(UserProfile).filter(UserProfile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User profile not found"
        )

    # Get LinkedIn credentials
    linkedin_creds = db.query(LinkedInCredentials).filter(
        LinkedInCredentials.user_id == current_user.id
    ).first()

    if not linkedin_creds:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="LinkedIn credentials not found. Please add your LinkedIn credentials first."
        )

    # Check rate limiting
    today = datetime.utcnow().date()
    today_searches = db.query(SearchHistory).filter(
        SearchHistory.user_id == current_user.id,
        SearchHistory.created_at >= datetime.combine(today, datetime.min.time())
    ).count()

    if today_searches >= settings.MAX_SEARCHES_PER_USER_PER_DAY:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Daily search limit reached ({settings.MAX_SEARCHES_PER_USER_PER_DAY} searches per day)"
        )

    # Decrypt LinkedIn credentials
    linkedin_email = decrypt_data(linkedin_creds.encrypted_email)
    linkedin_password = decrypt_data(linkedin_creds.encrypted_password)

    # Determine search parameters
    keywords = search_request.keywords
    location = search_request.location

    # Use profile preferences if requested
    if search_request.use_profile_preferences:
        if not location and profile.preferred_locations:
            # Use first preferred location as default
            location = profile.preferred_locations[0]

    # Search LinkedIn
    try:
        jobs, session_cookies = await search_linkedin_jobs(
            email=linkedin_email,
            password=linkedin_password,
            keywords=keywords,
            location=location,
            session_cookies=linkedin_creds.session_cookies,
            max_results=settings.MAX_JOBS_PER_SEARCH
        )

        # Update session cookies
        if session_cookies:
            linkedin_creds.session_cookies = session_cookies
            linkedin_creds.last_used = datetime.utcnow()
            db.commit()

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error searching LinkedIn: {str(e)}"
        )

    # Match jobs to user profile
    if profile.parsed_skills or profile.preferred_locations:
        matched_jobs = match_jobs_to_profile(
            jobs=jobs,
            user_skills=profile.parsed_skills or [],
            user_education=profile.parsed_education or {},
            user_experience=profile.parsed_experience or [],
            preferred_locations=profile.preferred_locations or [],
            preferred_companies=profile.preferred_companies or []
        )
    else:
        matched_jobs = jobs

    # Save search history
    search_history = SearchHistory(
        user_id=current_user.id,
        search_query=keywords,
        filters_used={
            "location": location,
            "use_profile_preferences": search_request.use_profile_preferences
        },
        results_count=len(matched_jobs)
    )
    db.add(search_history)
    db.commit()

    return {
        "total_results": len(matched_jobs),
        "jobs": matched_jobs
    }


@router.post("/jobs/{job_id}/save")
def save_job(
    job_data: dict,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Save a job to user's saved jobs."""

    # Check if job already saved
    existing = db.query(SavedJob).filter(
        SavedJob.user_id == current_user.id,
        SavedJob.job_url == job_data.get("job_url")
    ).first()

    if existing:
        return {"message": "Job already saved"}

    # Save job
    saved_job = SavedJob(
        user_id=current_user.id,
        job_title=job_data.get("job_title"),
        company_name=job_data.get("company_name"),
        location=job_data.get("location"),
        job_url=job_data.get("job_url"),
        description=job_data.get("description"),
        posted_date=job_data.get("posted_date"),
        job_type=job_data.get("job_type"),
        salary_range=job_data.get("salary_range"),
        match_reasons=job_data.get("match_reasons", [])
    )

    db.add(saved_job)
    db.commit()

    return {"message": "Job saved successfully"}


@router.get("/saved", response_model=List[JobResponse])
def get_saved_jobs(
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get user's saved jobs."""
    saved_jobs = db.query(SavedJob).filter(
        SavedJob.user_id == current_user.id
    ).order_by(SavedJob.created_at.desc()).all()

    return saved_jobs


@router.delete("/saved/{job_id}")
def delete_saved_job(
    job_id: int,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a saved job."""
    job = db.query(SavedJob).filter(
        SavedJob.id == job_id,
        SavedJob.user_id == current_user.id
    ).first()

    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Saved job not found"
        )

    db.delete(job)
    db.commit()

    return {"message": "Job deleted successfully"}
