# Data Model

## Entity Relationship Summary

```
User (1) ──── (0..1) StudentProfile
User (1) ──── (0..1) Employer
Employer (1) ── (*) Internship
StudentProfile (1) ── (*) Application
Internship (1) ── (*) Application
StudentProfile (1) ── (*) SavedInternship
Internship (1) ── (*) SavedInternship
```

## Key tables

### `users`
Base account. Role determines which profile type exists.

| Column | Type | Notes |
|--------|------|-------|
| id | int PK | |
| email | varchar(255) unique | |
| hashed_password | varchar(255) nullable | null for OAuth-only accounts |
| role | enum(student, employer, admin) | |
| is_active | bool | soft disable without deleting |
| google_id | varchar(255) nullable unique | Google OAuth |
| created_at / updated_at | timestamptz | |

### `internships`
Core listing entity.

| Column | Type | Notes |
|--------|------|-------|
| slug | varchar(300) unique | URL-safe, auto-generated from title+id |
| status | enum(draft, published, closed, expired) | |
| search_vector | tsvector | auto-updated via trigger |
| stipend_min/max | numeric(10,0) | BDT, null if unpaid |
| discipline_tags | text[] | e.g. ["Python", "Data Analysis"] |

### `applications`
Unique constraint on (student_id, internship_id) prevents duplicate applications.

## Indexes

| Index | Purpose |
|-------|---------|
| `ix_internships_status_deadline_category` | Main listing query filter |
| `ix_internships_search_vector` (GIN) | Full-text search |
| `ix_applications_student_status` | Student dashboard query |
| `ix_applications_internship_status` | Employer applicant view |

## Search vector update trigger

The `internships_search_vector_trigger` keeps `search_vector` updated on insert/update.
Weights: title (A) > description (B) > discipline_tags (C).

## BD-specific notes

- All timestamps stored as UTC; displayed in `Asia/Dhaka` (UTC+6) on the frontend.
- Phone numbers stored in E.164 format (`+8801XXXXXXXXX`).
- Currency is BDT. `stipend_min`/`stipend_max` are integer BDT/month.
- Districts and divisions seeded from `app/db/seed.py`.
