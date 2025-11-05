export interface User {
  id: number;
  email: string;
  full_name?: string;
  is_active: boolean;
  created_at: string;
}

export interface UserProfile {
  id: number;
  user_id: number;
  linkedin_profile_url?: string;
  parsed_skills?: string[];
  parsed_education?: any;
  parsed_experience?: any[];
  preferred_locations?: string[];
  preferred_companies?: string[];
  company_types?: string[];
  resume_path?: string;
}

export interface Job {
  id: number;
  job_title: string;
  company_name: string;
  location?: string;
  job_url: string;
  description?: string;
  posted_date?: string;
  job_type?: string;
  salary_range?: string;
  match_reasons?: string[];
}

export interface JobSearchRequest {
  keywords?: string;
  location?: string;
  use_profile_preferences?: boolean;
}

export interface JobSearchResponse {
  total_results: number;
  jobs: Job[];
}

export interface LoginCredentials {
  email: string;
  password: string;
}

export interface RegisterData {
  email: string;
  password: string;
  full_name?: string;
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
}

export interface LinkedInCredentials {
  linkedin_email: string;
  linkedin_password: string;
}
