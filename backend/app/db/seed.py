"""Seed reference data: universities, districts, divisions, industries, disciplines."""

import asyncio

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import AsyncSessionLocal
from app.models.reference import Discipline, District, Division, Industry, University

DIVISIONS = [
    "Dhaka",
    "Chittagong",
    "Rajshahi",
    "Khulna",
    "Barisal",
    "Sylhet",
    "Rangpur",
    "Mymensingh",
]

# district → division mapping (abbreviated; full list is 64 districts)
DISTRICTS: list[tuple[str, str]] = [
    ("Dhaka", "Dhaka"),
    ("Gazipur", "Dhaka"),
    ("Narayanganj", "Dhaka"),
    ("Manikganj", "Dhaka"),
    ("Munshiganj", "Dhaka"),
    ("Narsingdi", "Dhaka"),
    ("Tangail", "Dhaka"),
    ("Chittagong", "Chittagong"),
    ("Cox's Bazar", "Chittagong"),
    ("Comilla", "Chittagong"),
    ("Rajshahi", "Rajshahi"),
    ("Bogura", "Rajshahi"),
    ("Khulna", "Khulna"),
    ("Jessore", "Khulna"),
    ("Barisal", "Barisal"),
    ("Patuakhali", "Barisal"),
    ("Sylhet", "Sylhet"),
    ("Moulvibazar", "Sylhet"),
    ("Rangpur", "Rangpur"),
    ("Dinajpur", "Rangpur"),
    ("Mymensingh", "Mymensingh"),
    ("Jamalpur", "Mymensingh"),
]

UNIVERSITIES: list[tuple[str, str]] = [
    # Public
    ("Bangladesh University of Engineering and Technology", "BUET"),
    ("University of Dhaka", "DU"),
    ("University of Chittagong", "CU"),
    ("Rajshahi University", "RU"),
    ("Jahangirnagar University", "JU"),
    ("Bangladesh Agricultural University", "BAU"),
    ("Khulna University of Engineering & Technology", "KUET"),
    ("Rajshahi University of Engineering & Technology", "RUET"),
    ("Chittagong University of Engineering & Technology", "CUET"),
    ("Islamic University of Technology", "IUT"),
    ("Shahjalal University of Science and Technology", "SUST"),
    ("Khulna University", "KU"),
    ("Military Institute of Science and Technology", "MIST"),
    # Private
    ("North South University", "NSU"),
    ("BRAC University", "BRACU"),
    ("Independent University Bangladesh", "IUB"),
    ("East West University", "EWU"),
    ("American International University-Bangladesh", "AIUB"),
    ("United International University", "UIU"),
    ("Daffodil International University", "DIU"),
    ("Southeast University", "SEU"),
    ("Ahsanullah University of Science and Technology", "AUST"),
    ("Bangladesh University of Business and Technology", "BUBT"),
    ("Green University of Bangladesh", "GUB"),
    ("University of Liberal Arts Bangladesh", "ULAB"),
]

INDUSTRIES = [
    "Banking & Financial Services",
    "Telecommunications",
    "Fast-Moving Consumer Goods (FMCG)",
    "Information Technology",
    "Garments & Textile",
    "Construction & Real Estate",
    "Manufacturing",
    "Consultancy",
    "NGO & Development",
    "Healthcare & Pharmaceuticals",
    "Energy & Utilities",
    "Logistics & Supply Chain",
    "Media & Advertising",
    "E-commerce & Retail",
    "Agribusiness",
    "Insurance",
    "Education",
    "Government & Public Sector",
]

DISCIPLINES = [
    # Engineering
    "Civil Engineering",
    "Mechanical Engineering",
    "Electrical & Electronic Engineering",
    "Computer Science & Engineering",
    "Industrial & Production Engineering",
    "Chemical Engineering",
    "Materials Engineering",
    "Architecture",
    # Business
    "Finance & Accounting",
    "Marketing",
    "Human Resources",
    "Operations & Supply Chain",
    "Management Consulting",
    "Business Development",
    # Other
    "Economics",
    "Data Science & Analytics",
    "Graphic Design",
    "Communications & PR",
    "Environmental Science",
    "Pharmacy",
    "Law",
]


async def seed(session: AsyncSession) -> None:
    # Divisions
    div_map: dict[str, Division] = {}
    for name in DIVISIONS:
        existing = await session.scalar(select(Division).where(Division.name_en == name))
        if existing is None:
            div = Division(name_en=name)
            session.add(div)
            await session.flush()
            div_map[name] = div
        else:
            div_map[name] = existing

    # Districts
    for dist_name, div_name in DISTRICTS:
        existing = await session.scalar(select(District).where(District.name_en == dist_name))
        if existing is None:
            session.add(District(name_en=dist_name, division=div_map[div_name]))

    # Universities
    for full_name, short_name in UNIVERSITIES:
        existing = await session.scalar(
            select(University).where(University.short_name == short_name)
        )
        if existing is None:
            session.add(University(name=full_name, short_name=short_name))

    # Industries
    for name in INDUSTRIES:
        existing = await session.scalar(select(Industry).where(Industry.name == name))
        if existing is None:
            session.add(Industry(name=name))

    # Disciplines
    for name in DISCIPLINES:
        existing = await session.scalar(select(Discipline).where(Discipline.name == name))
        if existing is None:
            session.add(Discipline(name=name))

    await session.commit()
    print("Seed complete.")


async def main() -> None:
    async with AsyncSessionLocal() as session:
        await seed(session)


if __name__ == "__main__":
    asyncio.run(main())
