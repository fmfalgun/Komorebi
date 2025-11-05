import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { jobsAPI } from '../services/api';
import type { Job } from '../types';

export default function SavedJobs() {
  const navigate = useNavigate();
  const [jobs, setJobs] = useState<Job[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadSavedJobs();
  }, []);

  const loadSavedJobs = async () => {
    try {
      const response = await jobsAPI.getSavedJobs();
      setJobs(response.data);
    } catch (err) {
      console.error('Failed to load saved jobs', err);
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async (jobId: number) => {
    if (!confirm('Are you sure you want to remove this job?')) {
      return;
    }

    try {
      await jobsAPI.deleteSavedJob(jobId);
      setJobs(jobs.filter((job) => job.id !== jobId));
    } catch (err) {
      alert('Failed to delete job');
    }
  };

  return (
    <div className="dashboard">
      <nav className="navbar">
        <div className="nav-brand">Komorebi</div>
        <div className="nav-links">
          <button onClick={() => navigate('/dashboard')}>Dashboard</button>
          <button onClick={() => navigate('/profile')}>Profile</button>
        </div>
      </nav>

      <div className="container">
        <h1>Saved Jobs</h1>

        {loading ? (
          <p>Loading...</p>
        ) : jobs.length > 0 ? (
          <div className="jobs-grid">
            {jobs.map((job) => (
              <div key={job.id} className="job-card">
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
                    onClick={() => handleDelete(job.id)}
                    className="btn-danger"
                  >
                    Remove
                  </button>
                </div>
              </div>
            ))}
          </div>
        ) : (
          <div className="empty-state">
            <p>You haven't saved any jobs yet.</p>
            <button
              onClick={() => navigate('/dashboard')}
              className="btn-primary"
            >
              Search Jobs
            </button>
          </div>
        )}
      </div>
    </div>
  );
}
