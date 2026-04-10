import { Suspense } from "react";
import { listInternships } from "@/lib/api";
import { InternshipCard } from "@/components/features/internships/InternshipCard";
import { InternshipFilters } from "@/components/features/internships/InternshipFilters";
import Link from "next/link";

interface SearchParams {
  q?: string;
  category?: string;
  district_id?: string;
  is_unpaid?: string;
  page?: string;
}

export default async function InternshipsPage({
  searchParams,
}: {
  searchParams: SearchParams;
}) {
  const page = Number(searchParams.page) || 1;
  const { items, total, pages } = await listInternships({
    q: searchParams.q,
    category: searchParams.category,
    district_id: searchParams.district_id ? Number(searchParams.district_id) : undefined,
    is_unpaid: searchParams.is_unpaid ? searchParams.is_unpaid === "true" : undefined,
    page,
    page_size: 20,
  });

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-2">Internships in Bangladesh</h1>
        <p className="text-gray-500">{total} internship{total !== 1 ? "s" : ""} found</p>
      </div>

      {/* Search bar */}
      <form method="get" className="flex gap-3 mb-6">
        <input
          name="q"
          defaultValue={searchParams.q}
          placeholder="Search by title, skill, company..."
          className="flex-1 border rounded-md px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
        />
        <button
          type="submit"
          className="bg-blue-600 text-white px-4 py-2 rounded-md text-sm hover:bg-blue-700"
        >
          Search
        </button>
      </form>

      <Suspense>
        <InternshipFilters />
      </Suspense>

      <div className="mt-6 grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
        {items.length === 0 ? (
          <p className="col-span-full text-gray-500 py-12 text-center">
            No internships match your filters.
          </p>
        ) : (
          items.map((internship) => (
            <InternshipCard key={internship.id} internship={internship} />
          ))
        )}
      </div>

      {/* Pagination */}
      {pages > 1 && (
        <div className="mt-8 flex justify-center gap-2">
          {Array.from({ length: pages }, (_, i) => i + 1).map((p) => {
            const params = new URLSearchParams(searchParams as Record<string, string>);
            params.set("page", String(p));
            return (
              <Link
                key={p}
                href={`/internships?${params.toString()}`}
                className={`px-3 py-1 rounded text-sm border ${
                  p === page
                    ? "bg-blue-600 text-white border-blue-600"
                    : "bg-white text-gray-600 hover:bg-gray-50"
                }`}
              >
                {p}
              </Link>
            );
          })}
        </div>
      )}
    </div>
  );
}
