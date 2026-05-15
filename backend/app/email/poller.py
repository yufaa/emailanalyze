import asyncio
import logging

from app.config import settings
from app.db.models import ExtractedLead, ProcessedEmail
from app.db.session import async_session_factory
from app.email.base import EmailMessage
from app.email.factory import get_email_connector
from app.analysis.service import analyze_email
from app.engine.priority import compute_priority
from app.engine.routing import assign_region
from app.engine.duplicates import is_duplicate

logger = logging.getLogger(__name__)


async def process_single_message(msg: EmailMessage) -> None:
    analysis = await analyze_email(msg.subject, msg.body)
    priority = compute_priority(analysis)
    region = assign_region(analysis.get("voivodeship", ""))

    async with async_session_factory() as session:
        email_record = ProcessedEmail(
            source=msg.source,
            subject=msg.subject,
            body=msg.body,
            sender=msg.sender,
            received_at=msg.received_at,
        )
        session.add(email_record)
        await session.flush()

        dup = await is_duplicate(
            session,
            analysis.get("investor_name", ""),
            analysis.get("city", ""),
        )
        status = "duplicate" if dup else "new"

        lead = ExtractedLead(
            email_id=email_record.id,
            investor_name=analysis.get("investor_name"),
            city=analysis.get("city"),
            voivodeship=analysis.get("voivodeship"),
            assigned_region=region,
            investment_type=analysis.get("investment_type"),
            priority=priority,
            contact_name=analysis.get("contact_name"),
            contact_phone=analysis.get("contact_phone"),
            contact_email=analysis.get("contact_email"),
            confidence=analysis.get("confidence"),
            raw_json=analysis,
            status=status,
        )
        session.add(lead)
        await session.commit()

    connector = get_email_connector()
    await connector.mark_as_read(msg.id)
    logger.info("Processed email %s -> lead %s (status=%s)", msg.id, lead.id, status)


async def poll_once() -> None:
    connector = get_email_connector()
    messages = await connector.fetch_unread()
    logger.info("Fetched %d unread messages", len(messages))
    for msg in messages:
        try:
            await process_single_message(msg)
        except Exception:
            logger.exception("Failed to process email %s", msg.id)


async def poll_loop() -> None:
    while True:
        try:
            await poll_once()
        except Exception:
            logger.exception("Poll cycle failed")
        await asyncio.sleep(settings.polling_interval_seconds)
