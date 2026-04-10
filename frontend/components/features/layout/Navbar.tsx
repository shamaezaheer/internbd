"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { clearTokens, getAccessToken } from "@/lib/auth";
import { useEffect, useState } from "react";

export function Navbar() {
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const router = useRouter();

  useEffect(() => {
    setIsLoggedIn(!!getAccessToken());
  }, []);

  function handleLogout() {
    clearTokens();
    router.push("/");
  }

  return (
    <nav className="border-b bg-white">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between items-center h-16">
          <Link href="/" className="font-bold text-xl text-blue-600">
            InternBD
          </Link>

          <div className="flex items-center gap-6">
            <Link
              href="/internships"
              className="text-sm text-gray-600 hover:text-gray-900 transition-colors"
            >
              Browse Internships
            </Link>

            {isLoggedIn ? (
              <>
                <Link
                  href="/student/dashboard"
                  className="text-sm text-gray-600 hover:text-gray-900"
                >
                  Dashboard
                </Link>
                <button
                  onClick={handleLogout}
                  className="text-sm text-gray-600 hover:text-gray-900"
                >
                  Logout
                </button>
              </>
            ) : (
              <>
                <Link
                  href="/login"
                  className="text-sm text-gray-600 hover:text-gray-900"
                >
                  Login
                </Link>
                <Link
                  href="/register"
                  className="text-sm bg-blue-600 text-white px-4 py-2 rounded-md hover:bg-blue-700 transition-colors"
                >
                  Sign Up
                </Link>
              </>
            )}
          </div>
        </div>
      </div>
    </nav>
  );
}
