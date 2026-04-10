"use client";

import { useRouter } from "next/navigation";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { register as registerUser, login, extractApiError } from "@/lib/api";
import { saveTokens } from "@/lib/auth";
import { useState } from "react";

const schema = z
  .object({
    email: z.string().email("Invalid email"),
    password: z.string().min(8, "Password must be at least 8 characters"),
    role: z.enum(["student", "employer"]),
    company_name: z.string().optional(),
  })
  .refine(
    (data) => data.role !== "employer" || !!data.company_name?.trim(),
    { message: "Company name is required for employers", path: ["company_name"] }
  );

type FormData = z.infer<typeof schema>;

export function RegisterForm() {
  const router = useRouter();
  const [serverError, setServerError] = useState<string | null>(null);

  const {
    register,
    handleSubmit,
    watch,
    formState: { errors, isSubmitting },
  } = useForm<FormData>({
    resolver: zodResolver(schema),
    defaultValues: { role: "student" },
  });

  const role = watch("role");

  async function onSubmit(data: FormData) {
    setServerError(null);
    try {
      await registerUser(data.email, data.password, data.role, {
        company_name: data.company_name,
      });
      const tokens = await login(data.email, data.password);
      saveTokens(tokens);
      router.push(data.role === "employer" ? "/employer/dashboard" : "/student/dashboard");
    } catch (err) {
      setServerError(extractApiError(err));
    }
  }

  return (
    <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">I am a</label>
        <div className="flex gap-3">
          {(["student", "employer"] as const).map((r) => (
            <label
              key={r}
              className="flex items-center gap-2 cursor-pointer border rounded-md px-4 py-2 text-sm has-[:checked]:border-blue-600 has-[:checked]:bg-blue-50"
            >
              <input type="radio" value={r} {...register("role")} className="accent-blue-600" />
              {r.charAt(0).toUpperCase() + r.slice(1)}
            </label>
          ))}
        </div>
      </div>

      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">Email</label>
        <input
          {...register("email")}
          type="email"
          className="w-full border rounded-md px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
          placeholder="you@example.com"
        />
        {errors.email && <p className="text-xs text-red-600 mt-1">{errors.email.message}</p>}
      </div>

      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">Password</label>
        <input
          {...register("password")}
          type="password"
          className="w-full border rounded-md px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
        />
        {errors.password && (
          <p className="text-xs text-red-600 mt-1">{errors.password.message}</p>
        )}
      </div>

      {role === "employer" && (
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Company Name</label>
          <input
            {...register("company_name")}
            className="w-full border rounded-md px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
            placeholder="Your company name"
          />
          {errors.company_name && (
            <p className="text-xs text-red-600 mt-1">{errors.company_name.message}</p>
          )}
        </div>
      )}

      {serverError && (
        <p className="text-sm text-red-600 bg-red-50 border border-red-200 rounded-md px-3 py-2">
          {serverError}
        </p>
      )}

      <button
        type="submit"
        disabled={isSubmitting}
        className="w-full bg-blue-600 text-white py-2 rounded-md text-sm font-medium hover:bg-blue-700 disabled:opacity-50 transition-colors"
      >
        {isSubmitting ? "Creating account..." : "Create Account"}
      </button>
    </form>
  );
}
