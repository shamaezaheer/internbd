// Core domain types — kept in sync with backend Pydantic schemas.

export type UserRole = "student" | "employer" | "admin";

export interface User {
  id: number;
  email: string;
  role: UserRole;
  is_active: boolean;
}

export interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

export type InternshipCategory =
  | "engineering"
  | "business"
  | "it"
  | "design"
  | "research"
  | "other";

export type InternshipStatus = "draft" | "published" | "closed" | "expired";

export type ApplicationStatus =
  | "submitted"
  | "viewed"
  | "shortlisted"
  | "rejected"
  | "accepted";

export interface EmployerSummary {
  id: number;
  company_name: string;
  logo_path: string | null;
  is_verified: boolean;
}

export interface Internship {
  id: number;
  title: string;
  slug: string;
  description: string;
  requirements: string | null;
  responsibilities: string | null;
  employer: EmployerSummary;
  location_label: string | null;
  duration_label: string | null;
  is_unpaid: boolean;
  stipend_min: number | null;
  stipend_max: number | null;
  stipend_label: string | null;
  category: InternshipCategory;
  discipline_tags: string[] | null;
  status: InternshipStatus;
  deadline: string | null;
  openings: number | null;
  created_at: string;
  updated_at: string;
}

export interface InternshipListResponse {
  items: Internship[];
  total: number;
  page: number;
  page_size: number;
  pages: number;
}

export interface StudentProfile {
  id: number;
  user_id: number;
  university_id: number | null;
  major: string | null;
  graduation_year: number | null;
  gpa: number | null;
  cv_path: string | null;
  skills: string[] | null;
  portfolio_url: string | null;
  linkedin_url: string | null;
  bio: string | null;
  phone: string | null;
}

export interface EmployerProfile {
  id: number;
  user_id: number;
  company_name: string;
  logo_path: string | null;
  website: string | null;
  industry_id: number | null;
  company_size: string | null;
  description: string | null;
  contact_email: string | null;
  contact_phone: string | null;
  is_verified: boolean;
  district_id: number | null;
}

export interface Application {
  id: number;
  student_id: number;
  internship_id: number;
  status: ApplicationStatus;
  cover_letter: string | null;
  applied_at: string;
  updated_at: string;
  internship?: Internship;
}

export interface ApiError {
  code: string;
  message: string;
}
