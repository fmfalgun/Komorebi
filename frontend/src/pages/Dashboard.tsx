import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useForm } from 'react-hook-form';
import { jobsAPI, profileAPI } from '../services/api';
import { useAuthStore } from '../stores/authStore';
import type { JobSearchRequest, Job, UserProfile } from '../types';

export default function Dashboard() {
  const navigate = useNavigate();
  const logout = useAuthStore((state) => state.logout);
  const [jobs, setJobs] = useState<Job[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [profile, setProfile] = useState<UserProfile | null>(null);
  const [hasLinkedInCreds, setHasLinkedInCreds] = useState(false);

  const { register, handleSubmit } = useForm<JobSearchRequest>();

  useEffect(() => {
    loadProfile();
    checkLinkedInCredentials();
  }, []);

  const loadProfile = async () => {
    try {
      const response = await profileAPI.getProfile();
      setProfile(response.data);
    } catch (err) {
      console.error('Failed to load profile', err);
    }
  };

  const checkLinkedInCredentials = async () => {
    try {
      await profileAPI.getLinkedInCredentialsStatus();
      setHasLinkedInCreds(true);
    } catch (err) {
      setHasLinkedInCreds(false);
    }
  };

  const onSearch = async (data: JobSearchRequest) => {
    if (!hasLinkedInCreds) {
      setError('Please add your LinkedIn credentials in profile settings first');
      return;
    }

    setLoading(true);
    setError('');

    try {
      const response = await jobsAPI.searchJobs({
        ...data,
        use_profile_preferences: true,
      });
      setJobs(response.data.jobs);
    } catch (err: any) {
      setError(
        err.response?.data?.detail ||
          'Failed to search jobs. Please try again.'
      );
    } finally {
      setLoading(false);
    }
  };

  const handleSaveJob = async (job: Job) => {
    try {
      await jobsAPI.saveJob(job);
      alert('Job saved successfully!');
    } catch (err) {
      alert('Failed to save job');
    }
  };

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  return (
    <div className="dashboard">
      <nav className="navbar">
        <div className="nav-brand">Komorebi</div>
        <div className="nav-links">
          <button onClick={() => navigate('/profile')}>Profile</button>
          <button onClick={() => navigate('/saved-jobs')}>Saved Jobs</button>
          <button onClick={handleLogout}>Logout</button>
        </div>
      </nav>

      <div className="container">
        {!hasLinkedInCreds && (
          <div className="warning-banner">
            Please add your LinkedIn credentials in{' '}
            <button onClick={() => navigate('/profile')}>profile settings</button>{' '}
            to start searching for jobs.
          </div>
        )}

        <div className="search-section">
          <h1>Find Your Dream Job</h1>
          <form onSubmit={handleSubmit(onSearch)} className="search-form">
            <div className="form-row">
              <input
                type="text"
                {...register('keywords')}
                placeholder="Job title, skills, or company"
                className="search-input"
              />
              <input
                type="text"
                {...register('location')}
                placeholder="Location"
                className="search-input"
              />
              <button
                type="submit"
                className="btn-primary"
                disabled={loading || !hasLinkedInCreds}
              >
                {loading ? 'Searching...' : 'Search Jobs'}
              </button>
            </div>
          </form>

          {profile?.preferred_locations && profile.preferred_locations.length > 0 && (
            <div className="profile-info">
              <p>
                <strong>Your preferred locations:</strong>{' '}
                {profile.preferred_locations.join(', ')}
              </p>
            </div>
          )}

          {error && <div className="error-message">{error}</div>}
        </div>

        <div className="jobs-section">
          {jobs.length > 0 ? (
            <>
              <h2>Found {jobs.length} matching jobs</h2>
              <div className="jobs-grid">
                {jobs.map((job, index) => (
                  <div key={index} className="job-card">
                    <h3>{job.job_title}</h3>
                    <p className="company">{job.company_name}</p>
                    {job.location && <p className="location">{job.location}</p>}

                    {job.match_reasons && job.match_reasons.length > 0 && (
                      <div className="match-reasons">
                        <strong>Why this matches:</strong>
                        <ul>
                          {job.match_reasons.map((reason, i) => (
                            <li key={i}>{reason}</li>
                          ))}
                        </ul>
                      </div>
                    )}

                    {job.description && (
                      <p className="description">
                        {job.description.substring(0, 150)}...
                      </p>
                    )}

                    <div className="job-actions">
                      <a
                        href={job.job_url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="btn-secondary"
                      >
                        View Job
                      </a>
                      <button
                        onClick={() => handleSaveJob(job)}
                        className="btn-primary"
                      >
                        Save Job
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            </>
          ) : (
            !loading && (
              <div className="empty-state">
                <p>
                  Start searching for jobs by entering keywords and location above
                </p>
              </div>
            )
          )}
        </div>
      </div>
    </div>
  );
}
