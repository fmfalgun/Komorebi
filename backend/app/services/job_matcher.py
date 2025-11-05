from typing import List, Dict, Optional
import re


class JobMatcher:
    """Match jobs based on user profile, skills, and preferences."""

    def __init__(
        self,
        user_skills: List[str],
        user_education: Dict,
        user_experience: List[Dict],
        preferred_locations: List[str],
        preferred_companies: Optional[List[str]] = None
    ):
        self.user_skills = [s.lower() for s in user_skills]
        self.user_education = user_education
        self.user_experience = user_experience
        self.preferred_locations = [loc.lower() for loc in preferred_locations]
        self.preferred_companies = [c.lower() for c in preferred_companies] if preferred_companies else []

    def match_job(self, job: Dict) -> tuple[bool, List[str]]:
        """
        Match a job against user profile.

        Returns:
            tuple: (is_match, match_reasons)
        """
        match_reasons = []
        is_match = False

        # 1. Priority: Location matching
        location_match = self._match_location(job.get("location", ""))
        if location_match:
            match_reasons.append(f"Location matches: {job.get('location')}")
            is_match = True

        # 2. LinkedIn profile matching (company match)
        if self.preferred_companies:
            company_match = self._match_company(job.get("company_name", ""))
            if company_match:
                match_reasons.append(f"Preferred company: {job.get('company_name')}")
                is_match = True

        # 3. Skills matching
        skill_matches = self._match_skills(job)
        if skill_matches:
            match_reasons.extend(skill_matches)
            is_match = True

        # 4. Education matching
        education_match = self._match_education(job)
        if education_match:
            match_reasons.append(education_match)
            is_match = True

        return is_match, match_reasons

    def _match_location(self, job_location: str) -> bool:
        """Check if job location matches preferred locations."""
        if not job_location:
            return False

        job_location_lower = job_location.lower()

        for preferred_loc in self.preferred_locations:
            if preferred_loc in job_location_lower or job_location_lower in preferred_loc:
                return True

        return False

    def _match_company(self, company_name: str) -> bool:
        """Check if company matches preferred companies."""
        if not company_name or not self.preferred_companies:
            return False

        company_lower = company_name.lower()

        for preferred_company in self.preferred_companies:
            if preferred_company in company_lower or company_lower in preferred_company:
                return True

        return False

    def _match_skills(self, job: Dict) -> List[str]:
        """Match user skills with job requirements."""
        skill_matches = []

        # Get job title and description
        job_text = f"{job.get('job_title', '')} {job.get('description', '')}".lower()

        # Check which user skills appear in the job
        matched_skills = []
        for skill in self.user_skills:
            if skill in job_text:
                matched_skills.append(skill.title())

        if matched_skills:
            # Limit to top 3 skills to avoid cluttering
            top_skills = matched_skills[:3]
            skill_matches.append(f"Skills match: {', '.join(top_skills)}")

        return skill_matches

    def _match_education(self, job: Dict) -> Optional[str]:
        """Match education requirements."""
        job_text = f"{job.get('job_title', '')} {job.get('description', '')}".lower()

        # Check for degree requirements
        if self.user_education.get("degrees"):
            degree_keywords = ["bachelor", "master", "phd", "degree"]
            for keyword in degree_keywords:
                if keyword in job_text:
                    return "Education requirements met"

        return None

    def filter_and_rank_jobs(self, jobs: List[Dict]) -> List[Dict]:
        """
        Filter jobs based on matching criteria and rank them.

        Returns:
            List of matched jobs with match_reasons added
        """
        matched_jobs = []

        for job in jobs:
            is_match, match_reasons = self.match_job(job)

            if is_match:
                job_copy = job.copy()
                job_copy["match_reasons"] = match_reasons
                job_copy["match_score"] = len(match_reasons)  # Simple scoring
                matched_jobs.append(job_copy)

        # Sort by match score (higher is better)
        matched_jobs.sort(key=lambda x: x.get("match_score", 0), reverse=True)

        return matched_jobs


def match_jobs_to_profile(
    jobs: List[Dict],
    user_skills: List[str],
    user_education: Dict,
    user_experience: List[Dict],
    preferred_locations: List[str],
    preferred_companies: Optional[List[str]] = None
) -> List[Dict]:
    """
    Convenience function to match jobs to user profile.

    Args:
        jobs: List of job dictionaries
        user_skills: List of user's skills
        user_education: User's education info
        user_experience: User's work experience
        preferred_locations: Preferred job locations
        preferred_companies: Optional preferred companies

    Returns:
        List of matched jobs with match_reasons
    """
    matcher = JobMatcher(
        user_skills=user_skills,
        user_education=user_education,
        user_experience=user_experience,
        preferred_locations=preferred_locations,
        preferred_companies=preferred_companies
    )

    return matcher.filter_and_rank_jobs(jobs)
