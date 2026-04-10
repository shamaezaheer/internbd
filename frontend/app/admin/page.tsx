"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { getMe } from "@/lib/api";
import { getAccessToken } from "@/lib/auth";
import type { User } from "@/lib/types";

export default function AdminPage() {
  const router = useRouter();
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const token = getAccessToken();
    if (!token) {
      router.push("/login");
      return;
    }
    getMe(token)
      .then((u) => {
        if (u.role !== "admin") {
          router.push("/");
          return;
        }
        setUser(u);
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
      <h1 className="text-2xl font-bold text-gray-900 mb-2">Admin Panel</h1>
      <p className="text-gray-500 text-sm mb-8">{user?.email}</p>

      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
        <div className="border rounded-lg p-6 bg-white">
          <h2 className="font-semibold text-gray-900 mb-2">Internship Moderation</h2>
          <p className="text-sm text-gray-500">
            Review and publish/reject submitted internship listings.
          </p>
          <button className="mt-4 text-sm text-blue-600 hover:underline">
            View queue
          </button>
        </div>
        <div className="border rounded-lg p-6 bg-white">
          <h2 className="font-semibold text-gray-900 mb-2">Employer Verification</h2>
          <p className="text-sm text-gray-500">
            Verify employer profiles and company legitimacy.
          </p>
          <button className="mt-4 text-sm text-blue-600 hover:underline">
            View employers
          </button>
        </div>
      </div>
    </div>
  );
}
