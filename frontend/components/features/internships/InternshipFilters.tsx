"use client";

import { useRouter, useSearchParams } from "next/navigation";
import { useCallback } from "react";

const CATEGORIES = [
  { value: "", label: "All Categories" },
  { value: "engineering", label: "Engineering" },
  { value: "business", label: "Business" },
  { value: "it", label: "IT" },
  { value: "design", label: "Design" },
  { value: "research", label: "Research" },
  { value: "other", label: "Other" },
];

export function InternshipFilters() {
  const router = useRouter();
  const searchParams = useSearchParams();

  const updateParam = useCallback(
    (key: string, value: string) => {
      const params = new URLSearchParams(searchParams.toString());
      if (value) {
        params.set(key, value);
      } else {
        params.delete(key);
      }
      params.delete("page"); // reset to page 1
      router.push(`/internships?${params.toString()}`);
    },
    [router, searchParams]
  );

  return (
    <div className="flex flex-wrap gap-3">
      <select
        className="text-sm border rounded-md px-3 py-2 bg-white"
        value={searchParams.get("category") ?? ""}
        onChange={(e) => updateParam("category", e.target.value)}
      >
        {CATEGORIES.map((c) => (
          <option key={c.value} value={c.value}>
            {c.label}
          </option>
        ))}
      </select>

      <select
        className="text-sm border rounded-md px-3 py-2 bg-white"
        value={searchParams.get("is_unpaid") ?? ""}
        onChange={(e) => updateParam("is_unpaid", e.target.value)}
      >
        <option value="">Any Stipend</option>
        <option value="false">Paid only</option>
        <option value="true">Unpaid only</option>
      </select>
    </div>
  );
}
