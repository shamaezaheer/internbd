# API Conventions

## Base URL

- Development: `http://localhost:8000/api/v1/`
- Production: `https://api.internbd.com/api/v1/`

## Authentication

All authenticated endpoints require:
```
Authorization: Bearer <access_token>
```

Get tokens via `POST /api/v1/auth/login` or `POST /api/v1/auth/refresh`.

## Error responses

All errors return structured JSON:

```json
{
  "detail": {
    "code": "INTERNSHIP_NOT_FOUND",
    "message": "Internship not found"
  }
}
```

Common error codes:

| Code | HTTP | Description |
|------|------|-------------|
| `EMAIL_TAKEN` | 409 | Email already registered |
| `INVALID_CREDENTIALS` | 401 | Wrong email/password |
| `INVALID_TOKEN` | 401 | Expired or malformed JWT |
| `FORBIDDEN` | 403 | Authenticated but insufficient role |
| `INTERNSHIP_NOT_FOUND` | 404 | |
| `ALREADY_APPLIED` | 409 | Duplicate application |
| `FILE_TOO_LARGE` | 413 | CV upload exceeds limit |

## Pagination

List endpoints accept:
- `page` (default: 1)
- `page_size` (default: 20, max: 100)

Response shape:
```json
{
  "items": [...],
  "total": 142,
  "page": 1,
  "page_size": 20,
  "pages": 8
}
```

## Versioning

All routes are under `/api/v1/`. Breaking changes go in `/api/v2/` — v1 stays stable.

## Interactive docs

Available at `/api/docs` (Swagger UI) and `/api/redoc` in all environments.
