import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useForm } from 'react-hook-form';
import { profileAPI } from '../services/api';
import type { LinkedInCredentials } from '../types';

export default function ProfileSetup() {
  const navigate = useNavigate();
  const [step, setStep] = useState(1);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const [resumeFile, setResumeFile] = useState<File | null>(null);
  const [parsedData, setParsedData] = useState<any>(null);

  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<LinkedInCredentials>();

  const handleResumeUpload = async () => {
    if (!resumeFile) {
      setError('Please select a resume file');
      return;
    }

    setLoading(true);
    setError('');

    try {
      const response = await profileAPI.uploadResume(resumeFile);
      setParsedData(response.data.parsed_data);
      setStep(2);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to upload resume');
    } finally {
      setLoading(false);
    }
  };

  const handleLinkedInCredentials = async (data: LinkedInCredentials) => {
    setLoading(true);
    setError('');

    try {
      await profileAPI.saveLinkedInCredentials(data);
      setStep(3);
    } catch (err: any) {
      setError(
        err.response?.data?.detail || 'Failed to save LinkedIn credentials'
      );
    } finally {
      setLoading(false);
    }
  };

  const handleSkip = () => {
    navigate('/dashboard');
  };

  return (
    <div className="container">
      <div className="profile-setup-card">
        <h1>Set Up Your Profile</h1>
        <div className="progress-steps">
          <div className={`step ${step >= 1 ? 'active' : ''}`}>1. Resume</div>
          <div className={`step ${step >= 2 ? 'active' : ''}`}>
            2. LinkedIn
          </div>
          <div className={`step ${step >= 3 ? 'active' : ''}`}>3. Done</div>
        </div>

        {step === 1 && (
          <div className="step-content">
            <h2>Upload Your Resume</h2>
            <p>
              Upload your resume (PDF) to automatically extract your skills and
              experience
            </p>

            <div className="form-group">
              <input
                type="file"
                accept=".pdf"
                onChange={(e) =>
                  setResumeFile(e.target.files?.[0] || null)
                }
              />
            </div>

            {error && <div className="error-message">{error}</div>}

            <div className="button-group">
              <button
                onClick={handleResumeUpload}
                className="btn-primary"
                disabled={loading || !resumeFile}
              >
                {loading ? 'Uploading...' : 'Upload Resume'}
              </button>
              <button onClick={handleSkip} className="btn-secondary">
                Skip for now
              </button>
            </div>
          </div>
        )}

        {step === 2 && (
          <div className="step-content">
            <h2>Connect LinkedIn Account</h2>
            <p>
              Your LinkedIn credentials are encrypted and used only to search
              for jobs on your behalf
            </p>

            {parsedData && (
              <div className="parsed-resume">
                <h3>Extracted Information</h3>
                <p>
                  <strong>Skills:</strong>{' '}
                  {parsedData.skills?.join(', ') || 'None found'}
                </p>
                <p>
                  <strong>Education:</strong>{' '}
                  {parsedData.education?.degrees?.join(', ') || 'None found'}
                </p>
              </div>
            )}

            <form onSubmit={handleSubmit(handleLinkedInCredentials)}>
              <div className="form-group">
                <label>LinkedIn Email</label>
                <input
                  type="email"
                  {...register('linkedin_email', {
                    required: 'LinkedIn email is required',
                  })}
                  placeholder="your.linkedin@email.com"
                />
                {errors.linkedin_email && (
                  <span className="error">{errors.linkedin_email.message}</span>
                )}
              </div>

              <div className="form-group">
                <label>LinkedIn Password</label>
                <input
                  type="password"
                  {...register('linkedin_password', {
                    required: 'LinkedIn password is required',
                  })}
                  placeholder="••••••••"
                />
                {errors.linkedin_password && (
                  <span className="error">
                    {errors.linkedin_password.message}
                  </span>
                )}
              </div>

              {error && <div className="error-message">{error}</div>}

              <div className="button-group">
                <button type="submit" className="btn-primary" disabled={loading}>
                  {loading ? 'Saving...' : 'Save Credentials'}
                </button>
                <button
                  type="button"
                  onClick={handleSkip}
                  className="btn-secondary"
                >
                  Skip for now
                </button>
              </div>
            </form>
          </div>
        )}

        {step === 3 && (
          <div className="step-content success">
            <h2>Profile Setup Complete!</h2>
            <p>You're all set to start searching for jobs.</p>

            <button onClick={handleSkip} className="btn-primary">
              Go to Dashboard
            </button>
          </div>
        )}
      </div>
    </div>
  );
}
