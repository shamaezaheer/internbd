"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { getMyApplications, getMe } from "@/lib/api";
import { getAccessToken } from "@/lib/auth";
import { ApplicationStatusBadge } from "@/components/features/applications/ApplicationStatusBadge";
import type { Application, User } from "@/lib/types";

export default function StudentDashboardPage() {
  const router = useRouter();
  const [user, setUser] = useState<User | null>(null);
  const [applications, setApplications] = useState<Application[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const token = getAccessToken();
    if (!token) {
      router.push("/login");
      return;
    }
    Promise.all([getMe(token), getMyApplications(token)])
      .then(([u, apps]) => {
        setUser(u);
        setApplications(apps);
      })
      .catch(() => router.push("/login"))
      .finally(() => setLoading(false));
  }, [router]);

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-64">
        <p className="text-gray-500">Loading...</p>
      </div>
    );
  }

  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-gray-900">Student Dashboard</h1>
        <p className="text-gray-500 text-sm mt-1">{user?.email}</p>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 mb-10">
        <div className="border rounded-lg p-5 bg-white">
          <p className="text-2xl font-bold text-blue-600">{applications.length}</p>
          <p className="text-sm text-gray-600 mt-1">Applications</p>
        </div>
        <div className="border rounded-lg p-5 bg-white">
          <p className="text-2xl font-bold text-yellow-600">
            {applications.filter((a) => a.status === "shortlisted").length}
          </p>
          <p className="text-sm text-gray-600 mt-1">Shortlisted</p>
        </div>
        <div className="border rounded-lg p-5 bg-white">
          <p className="text-2xl font-bold text-green-600">
            {applications.filter((a) => a.status === "accepted").length}
          </p>
          <p className="text-sm text-gray-600 mt-1">Accepted</p>
        </div>
      </div>

      <div className="flex items-center justify-between mb-4">
        <h2 className="text-lg font-semibold text-gray-900">My Applications</h2>
        <Link href="/internships" className="text-sm text-blue-600 hover:underline">
          Browse more
        </Link>
      </div>

      {applications.length === 0 ? (
        <div className="border rounded-lg p-8 text-center text-gray-500">
          <p>You haven&apos;t applied to any internships yet.</p>
          <Link
            href="/internships"
            className="mt-4 inline-block text-sm text-blue-600 hover:underline"
          >
            Browse internships
          </Link>
        </div>
      ) : (
        <div className="space-y-3">
          {applications.map((app) => (
            <div key={app.id} className="border rounded-lg p-4 bg-white flex items-center justify-between">
              <div>
                <p className="font-medium text-gray-900">
                  {app.internship?.title ?? `Internship #${app.internship_id}`}
                </p>
                <p className="text-sm text-gray-500 mt-1">
                  {app.internship?.employer.company_name}
                </p>
              </div>
              <ApplicationStatusBadge status={app.status} />
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
