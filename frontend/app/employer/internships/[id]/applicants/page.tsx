"use client";

import { useEffect, useState } from "react";
import { useRouter, useParams } from "next/navigation";
import { getInternshipApplicants, updateApplicationStatus } from "@/lib/api";
import { getAccessToken } from "@/lib/auth";
import { ApplicationStatusBadge } from "@/components/features/applications/ApplicationStatusBadge";
import type { Application, ApplicationStatus } from "@/lib/types";

const NEXT_STATUSES: Partial<Record<ApplicationStatus, ApplicationStatus[]>> = {
  submitted: ["viewed", "shortlisted", "rejected"],
  viewed: ["shortlisted", "rejected"],
  shortlisted: ["accepted", "rejected"],
};

export default function ApplicantsPage() {
  const router = useRouter();
  const params = useParams();
  const internshipId = Number(params.id);

  const [applications, setApplications] = useState<Application[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const token = getAccessToken();
    if (!token) {
      router.push("/login");
      return;
    }
    getInternshipApplicants(token, internshipId)
      .then(setApplications)
      .catch(() => router.push("/employer/dashboard"))
      .finally(() => setLoading(false));
  }, [router, internshipId]);

  async function handleStatusChange(applicationId: number, newStatus: ApplicationStatus) {
    const token = getAccessToken();
    if (!token) return;
    const updated = await updateApplicationStatus(token, applicationId, newStatus);
    setApplications((prev) =>
      prev.map((a) => (a.id === updated.id ? { ...a, status: updated.status } : a))
    );
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-64">
        <p className="text-gray-500">Loading...</p>
      </div>
    );
  }

  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
      <button
        onClick={() => router.back()}
        className="text-sm text-blue-600 hover:underline mb-6 inline-block"
      >
        &larr; Back to Dashboard
      </button>
      <h1 className="text-2xl font-bold text-gray-900 mb-6">Applicants</h1>

      {applications.length === 0 ? (
        <p className="text-gray-500">No applications yet.</p>
      ) : (
        <div className="space-y-3">
          {applications.map((app) => (
            <div key={app.id} className="border rounded-lg p-4 bg-white">
              <div className="flex items-start justify-between gap-4">
                <div>
                  <p className="font-medium text-gray-900">
                    Student #{app.student_id}
                  </p>
                  {app.cover_letter && (
                    <p className="text-sm text-gray-600 mt-1 line-clamp-2">{app.cover_letter}</p>
                  )}
                </div>
                <div className="flex items-center gap-3 shrink-0">
                  <ApplicationStatusBadge status={app.status} />
                  {NEXT_STATUSES[app.status] && (
                    <select
                      className="text-xs border rounded px-2 py-1"
                      onChange={(e) =>
                        handleStatusChange(app.id, e.target.value as ApplicationStatus)
                      }
                      defaultValue=""
                    >
                      <option value="" disabled>
                        Update
                      </option>
                      {NEXT_STATUSES[app.status]?.map((s) => (
                        <option key={s} value={s} className="capitalize">
                          {s}
                        </option>
                      ))}
                    </select>
                  )}
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
