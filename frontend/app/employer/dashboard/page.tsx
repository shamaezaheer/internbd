"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { getMe, listInternships } from "@/lib/api";
import { getAccessToken } from "@/lib/auth";
import type { Internship, User } from "@/lib/types";

export default function EmployerDashboardPage() {
  const router = useRouter();
  const [user, setUser] = useState<User | null>(null);
  const [internships, setInternships] = useState<Internship[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const token = getAccessToken();
    if (!token) {
      router.push("/login");
      return;
    }
    getMe(token)
      .then((u) => {
        setUser(u);
        // List internships — in a real app this would be employer-scoped
        return listInternships({ page_size: 50 });
      })
      .then((result) => setInternships(result.items))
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
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Employer Dashboard</h1>
          <p className="text-gray-500 text-sm mt-1">{user?.email}</p>
        </div>
        <Link
          href="/employer/internships/new"
          className="bg-blue-600 text-white px-4 py-2 rounded-md text-sm font-medium hover:bg-blue-700"
        >
          Post Internship
        </Link>
      </div>

      <h2 className="text-lg font-semibold text-gray-900 mb-4">Your Internships</h2>

      {internships.length === 0 ? (
        <div className="border rounded-lg p-8 text-center text-gray-500">
          <p>No internships posted yet.</p>
          <Link
            href="/employer/internships/new"
            className="mt-4 inline-block text-sm text-blue-600 hover:underline"
          >
            Post your first internship
          </Link>
        </div>
      ) : (
        <div className="space-y-3">
          {internships.map((internship) => (
            <div
              key={internship.id}
              className="border rounded-lg p-4 bg-white flex items-center justify-between"
            >
              <div>
                <p className="font-medium text-gray-900">{internship.title}</p>
                <p className="text-sm text-gray-500 mt-1 capitalize">{internship.status}</p>
              </div>
              <Link
                href={`/employer/internships/${internship.id}/applicants`}
                className="text-sm text-blue-600 hover:underline"
              >
                View Applicants
              </Link>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
