from playwright.async_api import async_playwright, TimeoutError as PlaywrightTimeoutError
from typing import List, Dict, Optional
import asyncio
import json
from datetime import datetime


class LinkedInJobScraper:
    """Search for jobs on LinkedIn using user's credentials."""

    def __init__(self, email: str, password: str):
        self.email = email
        self.password = password
        self.browser = None
        self.context = None
        self.page = None

    async def initialize(self):
        """Initialize browser and context."""
        playwright = await async_playwright().start()
        self.browser = await playwright.chromium.launch(headless=True)
        self.context = await self.browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        )
        self.page = await self.context.new_page()

    async def login(self) -> bool:
        """Login to LinkedIn using user credentials."""
        try:
            await self.page.goto('https://www.linkedin.com/login', wait_until='networkidle')

            # Fill login form
            await self.page.fill('input[name="session_key"]', self.email)
            await self.page.fill('input[name="session_password"]', self.password)

            # Click login button
            await self.page.click('button[type="submit"]')

            # Wait for navigation
            await self.page.wait_for_load_state('networkidle', timeout=10000)

            # Check if login was successful
            current_url = self.page.url
            if 'feed' in current_url or 'mynetwork' in current_url:
                return True
            else:
                return False

        except Exception as e:
            print(f"Login error: {e}")
            return False

    async def search_jobs(
        self,
        keywords: Optional[str] = None,
        location: Optional[str] = None,
        max_results: int = 50
    ) -> List[Dict]:
        """Search for jobs on LinkedIn."""
        jobs = []

        try:
            # Build search URL
            base_url = "https://www.linkedin.com/jobs/search/?"
            params = []

            if keywords:
                params.append(f"keywords={keywords.replace(' ', '%20')}")
            if location:
                params.append(f"location={location.replace(' ', '%20')}")

            search_url = base_url + "&".join(params) if params else base_url

            # Navigate to jobs search
            await self.page.goto(search_url, wait_until='networkidle')
            await asyncio.sleep(2)  # Wait for jobs to load

            # Scroll to load more jobs
            for _ in range(3):
                await self.page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                await asyncio.sleep(1)

            # Extract job listings
            job_cards = await self.page.query_selector_all('div.job-search-card')

            for card in job_cards[:max_results]:
                try:
                    job_data = await self._extract_job_data(card)
                    if job_data:
                        jobs.append(job_data)
                except Exception as e:
                    print(f"Error extracting job: {e}")
                    continue

            return jobs

        except Exception as e:
            print(f"Job search error: {e}")
            return jobs

    async def _extract_job_data(self, card) -> Optional[Dict]:
        """Extract job data from a job card element."""
        try:
            # Extract job title
            title_elem = await card.query_selector('h3.base-search-card__title')
            title = await title_elem.inner_text() if title_elem else "N/A"

            # Extract company name
            company_elem = await card.query_selector('h4.base-search-card__subtitle')
            company = await company_elem.inner_text() if company_elem else "N/A"

            # Extract location
            location_elem = await card.query_selector('span.job-search-card__location')
            location = await location_elem.inner_text() if location_elem else "N/A"

            # Extract job URL
            link_elem = await card.query_selector('a.base-card__full-link')
            job_url = await link_elem.get_attribute('href') if link_elem else ""

            # Extract posted date
            date_elem = await card.query_selector('time')
            posted_date = await date_elem.get_attribute('datetime') if date_elem else None

            # Get job details if URL is available
            description = ""
            job_type = ""
            salary_range = ""

            if job_url:
                try:
                    # Open job in new tab to get details
                    details_page = await self.context.new_page()
                    await details_page.goto(job_url, wait_until='networkidle', timeout=5000)

                    # Extract description
                    desc_elem = await details_page.query_selector('div.description__text')
                    if desc_elem:
                        description = (await desc_elem.inner_text())[:500]  # Limit to 500 chars

                    # Extract job type
                    type_elem = await details_page.query_selector('span.description__job-criteria-text')
                    if type_elem:
                        job_type = await type_elem.inner_text()

                    await details_page.close()
                except:
                    pass  # Skip if details can't be loaded

            return {
                "job_title": title.strip(),
                "company_name": company.strip(),
                "location": location.strip(),
                "job_url": job_url,
                "description": description.strip(),
                "posted_date": posted_date,
                "job_type": job_type.strip(),
                "salary_range": salary_range
            }

        except Exception as e:
            print(f"Error extracting job data: {e}")
            return None

    async def get_session_cookies(self) -> Dict:
        """Get session cookies for reuse."""
        cookies = await self.context.cookies()
        return {"cookies": cookies}

    async def load_session_cookies(self, session_data: Dict):
        """Load session cookies to skip login."""
        if session_data and "cookies" in session_data:
            await self.context.add_cookies(session_data["cookies"])

    async def close(self):
        """Close browser and cleanup."""
        if self.browser:
            await self.browser.close()


async def search_linkedin_jobs(
    email: str,
    password: str,
    keywords: Optional[str] = None,
    location: Optional[str] = None,
    session_cookies: Optional[Dict] = None,
    max_results: int = 50
) -> tuple[List[Dict], Optional[Dict]]:
    """
    Search LinkedIn jobs and return results with session cookies.

    Returns:
        tuple: (jobs_list, session_cookies)
    """
    scraper = LinkedInJobScraper(email, password)

    try:
        await scraper.initialize()

        # Try to load existing session
        if session_cookies:
            await scraper.load_session_cookies(session_cookies)
            await scraper.page.goto('https://www.linkedin.com/feed', wait_until='networkidle')

            # Check if session is still valid
            if 'login' in scraper.page.url:
                # Session expired, need to login again
                login_success = await scraper.login()
                if not login_success:
                    return [], None
        else:
            # Fresh login
            login_success = await scraper.login()
            if not login_success:
                return [], None

        # Search for jobs
        jobs = await scraper.search_jobs(keywords, location, max_results)

        # Get session cookies for future use
        new_cookies = await scraper.get_session_cookies()

        return jobs, new_cookies

    except Exception as e:
        print(f"LinkedIn scraper error: {e}")
        return [], None
    finally:
        await scraper.close()
