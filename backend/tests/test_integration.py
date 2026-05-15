from datetime import datetime, timezone

import pytest
import pytest_asyncio

from app.db.models import Base, ExtractedLead, ProcessedEmail
from app.db.session import async_session_factory, engine
from app.engine.duplicates import is_duplicate
from app.engine.priority import compute_priority
from app.engine.routing import assign_region


@pytest_asyncio.fixture(autouse=True)
async def setup_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.mark.asyncio
async def test_full_pipeline():
    analysis = {
        "investment_type": "przemysłowa",
        "city": "Katowice",
        "voivodeship": "śląskie",
        "investor_name": "Nowak Inwestycje Sp. z o.o.",
        "contact_name": "Piotr Nowak",
        "contact_phone": "+48 111 222 333",
        "contact_email": "piotr@nowak.pl",
        "confidence": 0.92,
    }

    priority = compute_priority(analysis)
    region = assign_region(analysis.get("voivodeship", ""))

    assert priority == "HIGH"
    assert region == "Południowy"

    async with async_session_factory() as session:
        email = ProcessedEmail(
            source="test",
            subject="Test budowa hali",
            body="Treść testowa",
            sender="test@example.com",
            received_at=datetime.now(timezone.utc),
        )
        session.add(email)
        await session.flush()

        dup = await is_duplicate(session, analysis["investor_name"], analysis["city"])
        assert dup is False

        lead = ExtractedLead(
            email_id=email.id,
            investor_name=analysis["investor_name"],
            city=analysis["city"],
            voivodeship=analysis["voivodeship"],
            assigned_region=region,
            investment_type=analysis["investment_type"],
            priority=priority,
            contact_name=analysis["contact_name"],
            contact_phone=analysis["contact_phone"],
            contact_email=analysis["contact_email"],
            confidence=analysis["confidence"],
            raw_json=analysis,
            status="new",
        )
        session.add(lead)
        await session.commit()

        assert lead.id is not None

        dup2 = await is_duplicate(session, analysis["investor_name"], analysis["city"])
        assert dup2 is True


@pytest.mark.asyncio
async def test_duplicate_detection():
    async with async_session_factory() as session:
        email = ProcessedEmail(
            source="test",
            subject="Duplikat",
            body="test",
            sender="x@y.com",
            received_at=datetime.now(timezone.utc),
        )
        session.add(email)
        await session.flush()

        session.add(ExtractedLead(
            email_id=email.id,
            investor_name="Firma Alpha",
            city="Warszawa",
            status="new",
        ))
        await session.commit()

    async with async_session_factory() as session:
        assert await is_duplicate(session, "Firma Alpha", "Warszawa") is True
        assert await is_duplicate(session, "Firma Beta", "Warszawa") is False
        assert await is_duplicate(session, "", "") is False
