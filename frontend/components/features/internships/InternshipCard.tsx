import Link from "next/link";
import type { Internship } from "@/lib/types";
import { formatDeadline, formatStipend } from "@/lib/utils";

interface InternshipCardProps {
  internship: Internship;
}

export function InternshipCard({ internship }: InternshipCardProps) {
  const stipend = formatStipend(
    internship.is_unpaid,
    internship.stipend_min,
    internship.stipend_max,
    internship.stipend_label
  );

  return (
    <Link href={`/internships/${internship.slug}`}>
      <article className="border rounded-lg p-5 bg-white hover:shadow-md transition-shadow cursor-pointer">
        <div className="flex items-start justify-between gap-4">
          <div className="flex-1 min-w-0">
            <h3 className="font-semibold text-gray-900 truncate">{internship.title}</h3>
            <p className="text-sm text-gray-600 mt-1">{internship.employer.company_name}</p>
          </div>
          {internship.employer.is_verified && (
            <span className="shrink-0 text-xs bg-green-100 text-green-800 px-2 py-1 rounded-full">
              Verified
            </span>
          )}
        </div>

        <div className="mt-3 flex flex-wrap gap-2">
          <span className="text-xs bg-blue-100 text-blue-800 px-2 py-1 rounded-full capitalize">
            {internship.category}
          </span>
          {internship.location_label && (
            <span className="text-xs bg-gray-100 text-gray-700 px-2 py-1 rounded-full">
              {internship.location_label}
            </span>
          )}
          {internship.duration_label && (
            <span className="text-xs bg-gray-100 text-gray-700 px-2 py-1 rounded-full">
              {internship.duration_label}
            </span>
          )}
        </div>

        <div className="mt-3 flex items-center justify-between text-sm text-gray-500">
          <span>{stipend}</span>
          <span>Deadline: {formatDeadline(internship.deadline)}</span>
        </div>
      </article>
    </Link>
  );
}
