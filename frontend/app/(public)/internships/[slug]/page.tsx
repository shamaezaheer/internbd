import { getInternship } from "@/lib/api";
import { formatDeadline, formatStipend } from "@/lib/utils";
import Link from "next/link";
import { notFound } from "next/navigation";
import type { Metadata } from "next";

interface Props {
  params: { slug: string };
}

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  try {
    const internship = await getInternship(params.slug);
    return {
      title: `${internship.title} at ${internship.employer.company_name}`,
      description: internship.description.slice(0, 160),
    };
  } catch {
    return { title: "Internship Not Found" };
  }
}

export default async function InternshipDetailPage({ params }: Props) {
  let internship;
  try {
    internship = await getInternship(params.slug);
  } catch {
    notFound();
  }

  const stipend = formatStipend(
    internship.is_unpaid,
    internship.stipend_min,
    internship.stipend_max,
    internship.stipend_label
  );

  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
      <Link href="/internships" className="text-sm text-blue-600 hover:underline mb-6 inline-block">
        &larr; Back to internships
      </Link>

      <div className="bg-white border rounded-lg p-8">
        {/* Header */}
        <div className="flex items-start justify-between gap-4 mb-6">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">{internship.title}</h1>
            <p className="text-gray-600 mt-1">{internship.employer.company_name}</p>
          </div>
          {internship.employer.is_verified && (
            <span className="shrink-0 text-xs bg-green-100 text-green-800 px-3 py-1 rounded-full font-medium">
              Verified Employer
            </span>
          )}
        </div>

        {/* Meta */}
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 mb-8 p-4 bg-gray-50 rounded-lg">
          <div>
            <p className="text-xs text-gray-500 uppercase tracking-wide">Stipend</p>
            <p className="font-medium text-sm mt-1">{stipend}</p>
          </div>
          <div>
            <p className="text-xs text-gray-500 uppercase tracking-wide">Duration</p>
            <p className="font-medium text-sm mt-1">{internship.duration_label ?? "Not specified"}</p>
          </div>
          <div>
            <p className="text-xs text-gray-500 uppercase tracking-wide">Location</p>
            <p className="font-medium text-sm mt-1">{internship.location_label ?? "Not specified"}</p>
          </div>
          <div>
            <p className="text-xs text-gray-500 uppercase tracking-wide">Deadline</p>
            <p className="font-medium text-sm mt-1">{formatDeadline(internship.deadline)}</p>
          </div>
        </div>

        {/* Tags */}
        <div className="flex flex-wrap gap-2 mb-8">
          <span className="text-xs bg-blue-100 text-blue-800 px-2 py-1 rounded-full capitalize">
            {internship.category}
          </span>
          {internship.discipline_tags?.map((tag) => (
            <span key={tag} className="text-xs bg-gray-100 text-gray-700 px-2 py-1 rounded-full">
              {tag}
            </span>
          ))}
        </div>

        {/* Description */}
        <section className="mb-6">
          <h2 className="text-lg font-semibold text-gray-900 mb-3">About the Role</h2>
          <p className="text-gray-700 leading-relaxed whitespace-pre-line">{internship.description}</p>
        </section>

        {internship.responsibilities && (
          <section className="mb-6">
            <h2 className="text-lg font-semibold text-gray-900 mb-3">Responsibilities</h2>
            <p className="text-gray-700 leading-relaxed whitespace-pre-line">
              {internship.responsibilities}
            </p>
          </section>
        )}

        {internship.requirements && (
          <section className="mb-8">
            <h2 className="text-lg font-semibold text-gray-900 mb-3">Requirements</h2>
            <p className="text-gray-700 leading-relaxed whitespace-pre-line">
              {internship.requirements}
            </p>
          </section>
        )}

        {/* Apply CTA */}
        <div className="border-t pt-6">
          <Link
            href={`/login?redirect=/internships/${internship.slug}`}
            className="bg-blue-600 text-white px-8 py-3 rounded-md font-semibold hover:bg-blue-700 transition-colors inline-block"
          >
            Apply Now
          </Link>
          <p className="text-xs text-gray-500 mt-2">You need to be logged in to apply.</p>
        </div>
      </div>
    </div>
  );
}
