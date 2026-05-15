from app.config import settings
from app.email.base import EmailConnector
from app.email.gmail import GmailConnector
from app.email.m365 import M365Connector


def get_email_connector() -> EmailConnector:
    provider = settings.email_provider.lower()
    if provider == "m365":
        return M365Connector()
    elif provider == "gmail":
        return GmailConnector()
    raise ValueError(f"Unsupported email provider: {provider}")
