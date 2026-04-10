import pytest
from httpx import AsyncClient


async def _register_and_login(client: AsyncClient, email: str, role: str, **kwargs) -> str:  # type: ignore[no-untyped-def]
    payload = {"email": email, "password": "secret123", "role": role, **kwargs}
    await client.post("/api/v1/auth/register", json=payload)
    resp = await client.post("/api/v1/auth/login", json={"email": email, "password": "secret123"})
    return resp.json()["access_token"]  # type: ignore[no-any-return]


@pytest.mark.asyncio
async def test_create_internship(client: AsyncClient) -> None:
    token = await _register_and_login(
        client, "emp1@test.com", "employer", company_name="Test Corp"
    )
    resp = await client.post(
        "/api/v1/internships",
        json={
            "title": "Software Engineering Intern",
            "description": "Work on our backend systems using Python and FastAPI.",
            "category": "engineering",
            "is_unpaid": False,
            "stipend_min": 8000,
            "stipend_max": 12000,
        },
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["title"] == "Software Engineering Intern"
    assert "slug" in data


@pytest.mark.asyncio
async def test_list_internships_empty(client: AsyncClient) -> None:
    resp = await client.get("/api/v1/internships")
    assert resp.status_code == 200
    data = resp.json()
    assert "items" in data
    assert "total" in data


@pytest.mark.asyncio
async def test_get_internship_by_slug(client: AsyncClient) -> None:
    token = await _register_and_login(
        client, "emp2@test.com", "employer", company_name="Corp Two"
    )
    create_resp = await client.post(
        "/api/v1/internships",
        json={
            "title": "Marketing Intern",
            "description": "Join our marketing team and learn digital marketing strategies.",
            "category": "business",
            "is_unpaid": True,
        },
        headers={"Authorization": f"Bearer {token}"},
    )
    slug = create_resp.json()["slug"]

    resp = await client.get(f"/api/v1/internships/{slug}")
    assert resp.status_code == 200
    assert resp.json()["slug"] == slug


@pytest.mark.asyncio
async def test_get_internship_not_found(client: AsyncClient) -> None:
    resp = await client.get("/api/v1/internships/no-such-slug")
    assert resp.status_code == 404
    assert resp.json()["detail"]["code"] == "INTERNSHIP_NOT_FOUND"


@pytest.mark.asyncio
async def test_student_cannot_create_internship(client: AsyncClient) -> None:
    token = await _register_and_login(client, "stu@test.com", "student")
    resp = await client.post(
        "/api/v1/internships",
        json={
            "title": "Fake Internship",
            "description": "Should not be allowed.",
            "category": "other",
            "is_unpaid": True,
        },
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 403


@pytest.mark.asyncio
async def test_update_internship(client: AsyncClient) -> None:
    token = await _register_and_login(
        client, "emp3@test.com", "employer", company_name="Corp Three"
    )
    create_resp = await client.post(
        "/api/v1/internships",
        json={
            "title": "Finance Intern",
            "description": "Work with our finance team on budget analysis and reporting tasks.",
            "category": "business",
            "is_unpaid": False,
        },
        headers={"Authorization": f"Bearer {token}"},
    )
    internship_id = create_resp.json()["id"]

    resp = await client.patch(
        f"/api/v1/internships/{internship_id}",
        json={"status": "published"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    assert resp.json()["status"] == "published"
