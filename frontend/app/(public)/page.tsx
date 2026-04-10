import Link from "next/link";
import { listInternships } from "@/lib/api";
import { InternshipCard } from "@/components/features/internships/InternshipCard";

export default async function HomePage() {
  const { items: recentInternships } = await listInternships({ page_size: 6 });

  return (
    <div>
      {/* Hero */}
      <section className="bg-gradient-to-br from-blue-600 to-blue-800 text-white py-20 px-4">
        <div className="max-w-4xl mx-auto text-center">
          <h1 className="text-4xl sm:text-5xl font-bold mb-4">
            Find Your Internship in Bangladesh
          </h1>
          <p className="text-lg text-blue-100 mb-8 max-w-2xl mx-auto">
            Engineering, business, IT, and more. Connect with top companies and kickstart your
            career.
          </p>
          <div className="flex flex-col sm:flex-row gap-3 justify-center">
            <Link
              href="/internships"
              className="bg-white text-blue-700 px-6 py-3 rounded-md font-semibold hover:bg-blue-50 transition-colors"
            >
              Browse Internships
            </Link>
            <Link
              href="/register"
              className="border border-white text-white px-6 py-3 rounded-md font-semibold hover:bg-blue-700 transition-colors"
            >
              Post an Internship
            </Link>
          </div>
        </div>
      </section>

      {/* Recent listings */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16">
        <div className="flex items-center justify-between mb-8">
          <h2 className="text-2xl font-bold text-gray-900">Latest Internships</h2>
          <Link href="/internships" className="text-sm text-blue-600 hover:underline">
            View all
          </Link>
        </div>

        {recentInternships.length === 0 ? (
          <p className="text-gray-500">No internships posted yet. Check back soon!</p>
        ) : (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
            {recentInternships.map((internship) => (
              <InternshipCard key={internship.id} internship={internship} />
            ))}
          </div>
        )}
      </section>

      {/* Employer CTA */}
      <section className="bg-gray-50 border-t py-16 px-4">
        <div className="max-w-3xl mx-auto text-center">
          <h2 className="text-2xl font-bold text-gray-900 mb-3">Hiring Interns?</h2>
          <p className="text-gray-600 mb-6">
            Post your internship for free and reach thousands of motivated students from
            Bangladesh&apos;s top universities.
          </p>
          <Link
            href="/register"
            className="bg-blue-600 text-white px-6 py-3 rounded-md font-semibold hover:bg-blue-700 transition-colors"
          >
            Post an Internship
          </Link>
        </div>
      </section>
    </div>
  );
}
