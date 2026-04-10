import Link from "next/link";

export function Footer() {
  return (
    <footer className="border-t bg-gray-50 mt-auto">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="flex flex-col sm:flex-row justify-between items-center gap-4">
          <p className="text-sm text-gray-500">
            &copy; {new Date().getFullYear()} InternBD. All rights reserved.
          </p>
          <div className="flex gap-6 text-sm text-gray-500">
            <Link href="/internships" className="hover:text-gray-900">
              Internships
            </Link>
            <Link href="/register" className="hover:text-gray-900">
              For Students
            </Link>
            <Link href="/register" className="hover:text-gray-900">
              For Employers
            </Link>
          </div>
        </div>
      </div>
    </footer>
  );
}
