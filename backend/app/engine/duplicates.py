from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import ExtractedLead


async def is_duplicate(session: AsyncSession, investor_name: str, city: str) -> bool:
    if not investor_name or not city:
        return False

    cutoff = datetime.now(timezone.utc) - timedelta(days=90)
    stmt = select(ExtractedLead).where(
        ExtractedLead.investor_name.ilike(investor_name),
        ExtractedLead.city.ilike(city),
        ExtractedLead.created_at >= cutoff,
    ).limit(1)

    result = await session.execute(stmt)
    return result.scalar_one_or_none() is not None
