import pytest
from httpx import AsyncClient


async def _register_and_login(client: AsyncClient, email: str, role: str, **kwargs) -> str:  # type: ignore[no-untyped-def]
    payload = {"email": email, "password": "secret123", "role": role, **kwargs}
    await client.post("/api/v1/auth/register", json=payload)
    resp = await client.post("/api/v1/auth/login", json={"email": email, "password": "secret123"})
    return resp.json()["access_token"]  # type: ignore[no-any-return]


async def _create_published_internship(client: AsyncClient, emp_token: str) -> dict:  # type: ignore[type-arg]
    create_resp = await client.post(
        "/api/v1/internships",
        json={
            "title": "Data Analyst Intern",
            "description": "Analyze data and build dashboards for our business teams.",
            "category": "business",
            "is_unpaid": False,
            "stipend_min": 5000,
        },
        headers={"Authorization": f"Bearer {emp_token}"},
    )
    internship_id = create_resp.json()["id"]
    # Publish it
    await client.patch(
        f"/api/v1/internships/{internship_id}",
        json={"status": "published"},
        headers={"Authorization": f"Bearer {emp_token}"},
    )
    return create_resp.json()  # type: ignore[no-any-return]


@pytest.mark.asyncio
async def test_apply_to_internship(client: AsyncClient) -> None:
    emp_token = await _register_and_login(
        client, "emp_app1@test.com", "employer", company_name="AppCorp"
    )
    stu_token = await _register_and_login(client, "stu_app1@test.com", "student")

    internship = await _create_published_internship(client, emp_token)

    resp = await client.post(
        "/api/v1/applications",
        json={"internship_id": internship["id"], "cover_letter": "I am very interested."},
        headers={"Authorization": f"Bearer {stu_token}"},
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["status"] == "submitted"


@pytest.mark.asyncio
async def test_cannot_apply_twice(client: AsyncClient) -> None:
    emp_token = await _register_and_login(
        client, "emp_app2@test.com", "employer", company_name="TwiceCorp"
    )
    stu_token = await _register_and_login(client, "stu_app2@test.com", "student")

    internship = await _create_published_internship(client, emp_token)

    await client.post(
        "/api/v1/applications",
        json={"internship_id": internship["id"]},
        headers={"Authorization": f"Bearer {stu_token}"},
    )
    resp = await client.post(
        "/api/v1/applications",
        json={"internship_id": internship["id"]},
        headers={"Authorization": f"Bearer {stu_token}"},
    )
    assert resp.status_code == 409
    assert resp.json()["detail"]["code"] == "ALREADY_APPLIED"


@pytest.mark.asyncio
async def test_get_my_applications(client: AsyncClient) -> None:
    emp_token = await _register_and_login(
        client, "emp_mine@test.com", "employer", company_name="MineCorp"
    )
    stu_token = await _register_and_login(client, "stu_mine@test.com", "student")

    internship = await _create_published_internship(client, emp_token)
    await client.post(
        "/api/v1/applications",
        json={"internship_id": internship["id"]},
        headers={"Authorization": f"Bearer {stu_token}"},
    )

    resp = await client.get(
        "/api/v1/applications/mine",
        headers={"Authorization": f"Bearer {stu_token}"},
    )
    assert resp.status_code == 200
    assert len(resp.json()) >= 1
