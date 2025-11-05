import axios from 'axios';
import type {
  AuthResponse,
  LoginCredentials,
  RegisterData,
  UserProfile,
  LinkedInCredentials,
  JobSearchRequest,
  JobSearchResponse,
  Job,
} from '../types';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Auth API
export const authAPI = {
  register: (data: RegisterData) =>
    api.post<AuthResponse>('/auth/register', data),

  login: (credentials: LoginCredentials) =>
    api.post<AuthResponse>('/auth/login', credentials),
};

// Profile API
export const profileAPI = {
  getProfile: () => api.get<UserProfile>('/users/profile'),

  updateProfile: (data: Partial<UserProfile>) =>
    api.put<UserProfile>('/users/profile', data),

  uploadResume: (file: File) => {
    const formData = new FormData();
    formData.append('file', file);
    return api.post('/users/profile/resume', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
  },

  saveLinkedInCredentials: (credentials: LinkedInCredentials) =>
    api.post('/users/profile/linkedin-credentials', credentials),

  getLinkedInCredentialsStatus: () =>
    api.get('/users/profile/linkedin-credentials'),
};

// Jobs API
export const jobsAPI = {
  searchJobs: (searchRequest: JobSearchRequest) =>
    api.post<JobSearchResponse>('/jobs/search', searchRequest),

  saveJob: (job: Job) => api.post(`/jobs/${job.id}/save`, job),

  getSavedJobs: () => api.get<Job[]>('/jobs/saved'),

  deleteSavedJob: (jobId: number) => api.delete(`/jobs/saved/${jobId}`),
};

export default api;
