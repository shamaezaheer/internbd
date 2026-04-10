from app.db.base import Base
from app.db.session import engine

# Import all models so Base.metadata is populated
import app.models  # noqa: F401


async def create_tables() -> None:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
