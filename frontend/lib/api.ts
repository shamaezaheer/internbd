/**
 * Typed API client wrapping Axios.
 * Server components call these directly; client components use TanStack Query.
 */
import axios, { AxiosError, type AxiosInstance } from "axios";
import type {
  Application,
  EmployerProfile,
  Internship,
  InternshipListResponse,
  StudentProfile,
  TokenResponse,
  User,
} from "./types";

const BASE_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

function createClient(token?: string): AxiosInstance {
  const client = axios.create({
    baseURL: `${BASE_URL}/api/v1`,
    headers: {
      "Content-Type": "application/json",
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
    },
  });
  return client;
}

// ── Auth ───────────────────────────────────────────────────────────────────

export async function register(
  email: string,
  password: string,
  role: "student" | "employer",
  opts?: { company_name?: string; university_id?: number }
): Promise<User> {
  const { data } = await createClient().post<User>("/auth/register", {
    email,
    password,
    role,
    ...opts,
  });
  return data;
}

export async function login(email: string, password: string): Promise<TokenResponse> {
  const { data } = await createClient().post<TokenResponse>("/auth/login", { email, password });
  return data;
}

export async function refreshToken(refresh_token: string): Promise<TokenResponse> {
  const { data } = await createClient().post<TokenResponse>("/auth/refresh", { refresh_token });
  return data;
}

export async function getMe(token: string): Promise<User> {
  const { data } = await createClient(token).get<User>("/auth/me");
  return data;
}

// ── Internships ────────────────────────────────────────────────────────────

export async function listInternships(
  params: {
    q?: string;
    category?: string;
    district_id?: number;
    is_unpaid?: boolean;
    page?: number;
    page_size?: number;
  } = {}
): Promise<InternshipListResponse> {
  const { data } = await createClient().get<InternshipListResponse>("/internships", { params });
  return data;
}

export async function getInternship(slug: string): Promise<Internship> {
  const { data } = await createClient().get<Internship>(`/internships/${slug}`);
  return data;
}

export async function createInternship(
  token: string,
  payload: Partial<Internship>
): Promise<Internship> {
  const { data } = await createClient(token).post<Internship>("/internships", payload);
  return data;
}

export async function updateInternship(
  token: string,
  id: number,
  payload: Partial<Internship>
): Promise<Internship> {
  const { data } = await createClient(token).patch<Internship>(`/internships/${id}`, payload);
  return data;
}

// ── Applications ───────────────────────────────────────────────────────────

export async function applyToInternship(
  token: string,
  internship_id: number,
  cover_letter?: string
): Promise<Application> {
  const { data } = await createClient(token).post<Application>("/applications", {
    internship_id,
    cover_letter,
  });
  return data;
}

export async function getMyApplications(token: string): Promise<Application[]> {
  const { data } = await createClient(token).get<Application[]>("/applications/mine");
  return data;
}

export async function getInternshipApplicants(
  token: string,
  internship_id: number
): Promise<Application[]> {
  const { data } = await createClient(token).get<Application[]>(
    `/applications/internship/${internship_id}`
  );
  return data;
}

export async function updateApplicationStatus(
  token: string,
  application_id: number,
  status: string
): Promise<Application> {
  const { data } = await createClient(token).patch<Application>(
    `/applications/${application_id}/status`,
    { status }
  );
  return data;
}

// ── Student ────────────────────────────────────────────────────────────────

export async function getMyStudentProfile(token: string): Promise<StudentProfile> {
  const { data } = await createClient(token).get<StudentProfile>("/students/me");
  return data;
}

export async function updateMyStudentProfile(
  token: string,
  payload: Partial<StudentProfile>
): Promise<StudentProfile> {
  const { data } = await createClient(token).patch<StudentProfile>("/students/me", payload);
  return data;
}

// ── Employer ───────────────────────────────────────────────────────────────

export async function getMyEmployerProfile(token: string): Promise<EmployerProfile> {
  const { data } = await createClient(token).get<EmployerProfile>("/employers/me");
  return data;
}

export async function updateMyEmployerProfile(
  token: string,
  payload: Partial<EmployerProfile>
): Promise<EmployerProfile> {
  const { data } = await createClient(token).patch<EmployerProfile>("/employers/me", payload);
  return data;
}

// ── Helpers ────────────────────────────────────────────────────────────────

export function extractApiError(err: unknown): string {
  if (err instanceof AxiosError && err.response?.data?.detail) {
    const detail = err.response.data.detail;
    if (typeof detail === "object" && "message" in detail) return detail.message as string;
    return String(detail);
  }
  return "An unexpected error occurred";
}
