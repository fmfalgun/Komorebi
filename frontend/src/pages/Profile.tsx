import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useForm } from 'react-hook-form';
import { profileAPI } from '../services/api';
import type { UserProfile } from '../types';

export default function Profile() {
  const navigate = useNavigate();
  const [profile, setProfile] = useState<UserProfile | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');

  const { register, handleSubmit, setValue } = useForm<Partial<UserProfile>>();

  useEffect(() => {
    loadProfile();
  }, []);

  const loadProfile = async () => {
    try {
      const response = await profileAPI.getProfile();
      const data = response.data;
      setProfile(data);

      // Set form values
      setValue('linkedin_profile_url', data.linkedin_profile_url || '');
      setValue('preferred_locations', data.preferred_locations || []);
      setValue('preferred_companies', data.preferred_companies || []);
    } catch (err) {
      setError('Failed to load profile');
    }
  };

  const onSubmit = async (data: Partial<UserProfile>) => {
    setLoading(true);
    setError('');
    setSuccess('');

    // Parse locations and companies from comma-separated strings
    const formData = {
      ...data,
      preferred_locations: (data.preferred_locations as any)
        ?.split(',')
        .map((s: string) => s.trim())
        .filter((s: string) => s) || [],
      preferred_companies: (data.preferred_companies as any)
        ?.split(',')
        .map((s: string) => s.trim())
        .filter((s: string) => s) || [],
    };

    try {
      await profileAPI.updateProfile(formData);
      setSuccess('Profile updated successfully!');
      loadProfile();
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to update profile');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="dashboard">
      <nav className="navbar">
        <div className="nav-brand">Komorebi</div>
        <div className="nav-links">
          <button onClick={() => navigate('/dashboard')}>Dashboard</button>
          <button onClick={() => navigate('/saved-jobs')}>Saved Jobs</button>
        </div>
      </nav>

      <div className="container">
        <div className="profile-page">
          <h1>Your Profile</h1>

          {profile?.parsed_skills && profile.parsed_skills.length > 0 && (
            <div className="profile-section">
              <h2>Your Skills</h2>
              <div className="skills-tags">
                {profile.parsed_skills.map((skill, i) => (
                  <span key={i} className="skill-tag">
                    {skill}
                  </span>
                ))}
              </div>
            </div>
          )}

          <form onSubmit={handleSubmit(onSubmit)} className="profile-form">
            <div className="form-group">
              <label>LinkedIn Profile URL</label>
              <input
                type="url"
                {...register('linkedin_profile_url')}
                placeholder="https://linkedin.com/in/your-profile"
              />
            </div>

            <div className="form-group">
              <label>Preferred Locations (comma-separated)</label>
              <input
                type="text"
                {...register('preferred_locations')}
                placeholder="San Francisco, New York, Remote"
              />
              <small>
                Separate multiple locations with commas (e.g., "San Francisco,
                Remote")
              </small>
            </div>

            <div className="form-group">
              <label>Preferred Companies (optional, comma-separated)</label>
              <input
                type="text"
                {...register('preferred_companies')}
                placeholder="Google, Microsoft, Amazon"
              />
              <small>
                Leave empty to search all companies, or specify your preferred
                ones
              </small>
            </div>

            {error && <div className="error-message">{error}</div>}
            {success && <div className="success-message">{success}</div>}

            <button type="submit" className="btn-primary" disabled={loading}>
              {loading ? 'Saving...' : 'Save Profile'}
            </button>
          </form>

          <div className="profile-section">
            <h2>Upload New Resume</h2>
            <button
              onClick={() => navigate('/profile-setup')}
              className="btn-secondary"
            >
              Upload Resume
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
