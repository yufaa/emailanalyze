from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.analysis.service import analyze_email
from app.db.models import ExtractedLead, ProcessedEmail
from app.db.session import get_db
from app.email.factory import get_email_connector
from app.email.poller import poll_once
from app.engine.priority import compute_priority
from app.engine.routing import assign_region

router = APIRouter()


class AnalyzeRequest(BaseModel):
    subject: str
    body: str


@router.get("/leads")
async def list_leads(session: AsyncSession = Depends(get_db)):
    stmt = select(ExtractedLead).order_by(ExtractedLead.created_at.desc()).limit(100)
    result = await session.execute(stmt)
    leads = result.scalars().all()
    return [
        {
            "id": str(l.id),
            "email_id": str(l.email_id),
            "investor_name": l.investor_name,
            "city": l.city,
            "voivodeship": l.voivodeship,
            "assigned_region": l.assigned_region,
            "investment_type": l.investment_type,
            "priority": l.priority,
            "contact_name": l.contact_name,
            "contact_phone": l.contact_phone,
            "contact_email": l.contact_email,
            "confidence": l.confidence,
            "status": l.status,
            "created_at": l.created_at.isoformat() if l.created_at else None,
        }
        for l in leads
    ]


@router.post("/test-analyze")
async def test_analyze(req: AnalyzeRequest):
    analysis = await analyze_email(req.subject, req.body)
    priority = compute_priority(analysis)
    region = assign_region(analysis.get("voivodeship", ""))
    return {
        "analysis": analysis,
        "priority": priority,
        "assigned_region": region,
    }


@router.post("/poll")
async def trigger_poll():
    await poll_once()
    return {"status": "poll completed"}


@router.get("/emails")
async def list_emails(session: AsyncSession = Depends(get_db)):
    stmt = select(ProcessedEmail).order_by(ProcessedEmail.processed_at.desc()).limit(100)
    result = await session.execute(stmt)
    emails = result.scalars().all()
    return [
        {
            "id": str(e.id),
            "source": e.source,
            "subject": e.subject,
            "sender": e.sender,
            "received_at": e.received_at.isoformat() if e.received_at else None,
            "processed_at": e.processed_at.isoformat() if e.processed_at else None,
            "status": e.status,
        }
        for e in emails
    ]
