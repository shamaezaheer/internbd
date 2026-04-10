import type { ApplicationStatus } from "@/lib/types";
import { cn } from "@/lib/utils";

const STATUS_STYLES: Record<ApplicationStatus, string> = {
  submitted: "bg-gray-100 text-gray-700",
  viewed: "bg-blue-100 text-blue-700",
  shortlisted: "bg-yellow-100 text-yellow-800",
  rejected: "bg-red-100 text-red-700",
  accepted: "bg-green-100 text-green-800",
};

const STATUS_LABELS: Record<ApplicationStatus, string> = {
  submitted: "Submitted",
  viewed: "Viewed",
  shortlisted: "Shortlisted",
  rejected: "Rejected",
  accepted: "Accepted",
};

export function ApplicationStatusBadge({ status }: { status: ApplicationStatus }) {
  return (
    <span className={cn("text-xs px-2 py-1 rounded-full font-medium", STATUS_STYLES[status])}>
      {STATUS_LABELS[status]}
    </span>
  );
}
