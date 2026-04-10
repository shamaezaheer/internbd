import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs: ClassValue[]): string {
  return twMerge(clsx(inputs));
}

/** Format a BDT stipend range for display. */
export function formatStipend(
  isUnpaid: boolean,
  min: number | null,
  max: number | null,
  label: string | null
): string {
  if (isUnpaid) return "Unpaid";
  if (label) return label;
  if (min && max) return `Tk ${min.toLocaleString()}–${max.toLocaleString()}/month`;
  if (min) return `Tk ${min.toLocaleString()}+/month`;
  if (max) return `Up to Tk ${max.toLocaleString()}/month`;
  return "Stipend negotiable";
}

/** Format a deadline date for display in Asia/Dhaka timezone. */
export function formatDeadline(deadline: string | null): string {
  if (!deadline) return "Rolling";
  return new Date(deadline).toLocaleDateString("en-BD", {
    timeZone: "Asia/Dhaka",
    day: "numeric",
    month: "short",
    year: "numeric",
  });
}
