# Komorebi - Open Source Job Search Platform

Komorebi is an AI-powered job search platform that helps you find relevant job opportunities based on your LinkedIn profile, resume, skills, and preferences. It uses your LinkedIn credentials to legitimately search for jobs on your behalf, matching them intelligently to your profile.

## Features

- **Smart Job Matching**: Matches jobs based on your skills, education, experience, and location preferences
- **LinkedIn Integration**: Uses your LinkedIn credentials to search for jobs (no scraping, legitimate searches)
- **Resume Parsing**: Automatically extracts skills, education, and experience from your PDF resume
- **Personalized Preferences**: Set preferred locations, companies, and company types
- **Job Saving**: Save interesting jobs for later review
- **Rate Limiting**: Built-in protection with configurable daily search limits
- **Privacy-First**: Your LinkedIn credentials are encrypted and stored securely
- **Open Source**: Fully open source under MIT license

## Tech Stack

### Backend
- **FastAPI**: High-performance Python web framework
- **PostgreSQL**: Robust relational database
- **Playwright**: Browser automation for LinkedIn job search
- **SQLAlchemy**: Python SQL toolkit and ORM
- **PyPDF2**: PDF resume parsing
- **Cryptography**: Secure credential encryption

### Frontend
- **React 18**: Modern UI library
- **TypeScript**: Type-safe JavaScript
- **Vite**: Fast build tool
- **React Router**: Client-side routing
- **Zustand**: Lightweight state management
- **Axios**: HTTP client

### Deployment
- **Docker & Docker Compose**: Containerized deployment
- **Nginx**: Web server for frontend

## Installation

### Prerequisites

- Docker and Docker Compose (recommended)
- OR Python 3.11+, Node.js 18+, and PostgreSQL 15+

### Option 1: Docker (Recommended)

1. **Clone the repository**
   ```bash
   git clone https://github.com/fmfalgun/Komorebi.git
   cd Komorebi
   ```

2. **Configure environment variables**
   ```bash
   # Backend
   cp backend/.env.example backend/.env
   # Edit backend/.env and change SECRET_KEY to a secure random string

   # Frontend
   cp frontend/.env.example frontend/.env
   ```

3. **Build and run with Docker Compose**
   ```bash
   docker-compose up --build
   ```

4. **Access the application**
   - Frontend: http://localhost
   - Backend API: http://localhost:8000
   - API Docs: http://localhost:8000/docs

### Option 2: Local Development

#### Backend Setup

1. **Navigate to backend directory**
   ```bash
   cd backend
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Install Playwright browsers**
   ```bash
   playwright install chromium
   ```

5. **Install spaCy model**
   ```bash
   python -m spacy download en_core_web_sm
   ```

6. **Set up PostgreSQL database**
   ```bash
   # Create database
   createdb komorebi_db

   # Or using psql
   psql -U postgres
   CREATE DATABASE komorebi_db;
   CREATE USER komorebi_user WITH PASSWORD 'komorebi_pass';
   GRANT ALL PRIVILEGES ON DATABASE komorebi_db TO komorebi_user;
   ```

7. **Configure environment**
   ```bash
   cp .env.example .env
   # Edit .env with your database credentials and secret key
   ```

8. **Run the backend**
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

#### Frontend Setup

1. **Navigate to frontend directory**
   ```bash
   cd frontend
   ```

2. **Install dependencies**
   ```bash
   npm install
   ```

3. **Configure environment**
   ```bash
   cp .env.example .env
   ```

4. **Run the frontend**
   ```bash
   npm run dev
   ```

5. **Access the application**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000

## Usage

### 1. Register an Account

- Visit the application homepage
- Click "Register" and create an account with your email and password

### 2. Set Up Your Profile

After registration, you'll be guided through profile setup:

- **Upload Resume**: Upload your PDF resume for automatic skill extraction
- **LinkedIn Credentials**: Provide your LinkedIn email and password (encrypted and stored securely)
- **Set Preferences**: Configure preferred locations, companies, and company types

### 3. Search for Jobs

- Enter job keywords (e.g., "Software Engineer", "Data Scientist")
- Optionally specify a location
- Click "Search Jobs" to find matching opportunities
- Jobs will be ranked based on how well they match your profile

### 4. Manage Jobs

- View job details, descriptions, and match reasons
- Save interesting jobs for later review
- Access saved jobs from the "Saved Jobs" page
- Click "View Job" to open the job posting on LinkedIn

## Configuration

### Backend Environment Variables

```env
# Database
DATABASE_URL=postgresql://komorebi_user:komorebi_pass@localhost:5432/komorebi_db

# Security (CHANGE THIS!)
SECRET_KEY=your-secret-key-change-this-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=10080

# LinkedIn Rate Limiting
MAX_SEARCHES_PER_USER_PER_DAY=10
MAX_JOBS_PER_SEARCH=50

# Application
BACKEND_CORS_ORIGINS=["http://localhost:3000","http://localhost:5173"]
UPLOAD_DIR=./uploads
```

### Frontend Environment Variables

```env
VITE_API_URL=http://localhost:8000/api/v1
```

## API Documentation

Once the backend is running, visit http://localhost:8000/docs for interactive API documentation (Swagger UI).

### Key Endpoints

- `POST /api/v1/auth/register` - Register new user
- `POST /api/v1/auth/login` - Login user
- `GET /api/v1/users/profile` - Get user profile
- `PUT /api/v1/users/profile` - Update user profile
- `POST /api/v1/users/profile/resume` - Upload resume
- `POST /api/v1/users/profile/linkedin-credentials` - Save LinkedIn credentials
- `POST /api/v1/jobs/search` - Search for jobs
- `GET /api/v1/jobs/saved` - Get saved jobs
- `POST /api/v1/jobs/{job_id}/save` - Save a job

## Future Enhancements

### Federated AI Features (Planned)

We plan to implement federated learning capabilities that will:

- Learn from user interactions to improve job matching
- Preserve user privacy by training models locally
- Aggregate insights without sharing raw user data
- Provide personalized recommendations based on similar user profiles
- Predict salary ranges and career progression paths

### Other Planned Features

- Mobile app (React Native)
- Email notifications for new matching jobs
- Advanced filtering and sorting options
- Job application tracking
- Company reviews and insights
- Salary comparison tools
- Resume builder and optimizer

## Contributing

We welcome contributions! Here's how you can help:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

### Development Guidelines

- Follow PEP 8 for Python code
- Use ESLint and Prettier for TypeScript/React code
- Write tests for new features
- Update documentation as needed

## Security

- LinkedIn credentials are encrypted using Fernet (symmetric encryption)
- JWT tokens for authentication with configurable expiration
- Password hashing using bcrypt
- CORS protection
- SQL injection prevention via SQLAlchemy ORM
- Rate limiting to prevent abuse

### Important Security Notes

- Always change `SECRET_KEY` in production
- Use HTTPS in production
- Regularly update dependencies
- Monitor logs for suspicious activity
- Consider implementing 2FA for user accounts

## Privacy

Komorebi takes your privacy seriously:

- Your LinkedIn credentials are encrypted and never shared
- Resume data is stored securely and not shared with third parties
- Job searches are performed using YOUR LinkedIn account (legitimate use)
- No data is sold or shared with advertisers
- You can delete your account and all data at any time

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Troubleshooting

### LinkedIn Login Issues

If LinkedIn login fails:
- Verify your credentials are correct
- Check if LinkedIn is asking for verification (email/SMS)
- LinkedIn may require CAPTCHA - this will need manual intervention
- Try logging in directly to LinkedIn first to resolve any account issues

### Database Connection Issues

```bash
# Check if PostgreSQL is running
docker-compose ps

# View database logs
docker-compose logs db

# Restart database
docker-compose restart db
```

### Frontend Not Loading

```bash
# Clear npm cache
npm cache clean --force

# Reinstall dependencies
rm -rf node_modules package-lock.json
npm install

# Rebuild
npm run build
```

## Support

For issues and questions, please use the GitHub Issues page.

## Acknowledgments

- LinkedIn for providing the job platform
- Open source community for amazing tools and libraries
- All contributors who help improve Komorebi

---

**Built with ❤️ for job seekers everywhere**

*Komorebi (木漏れ日) - Japanese word for sunlight filtering through trees*
