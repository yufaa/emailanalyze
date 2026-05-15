import asyncio
import base64
import email
import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

from app.config import settings
from app.email.base import EmailConnector, EmailMessage


class GmailConnector(EmailConnector):
    SCOPES = ["https://www.googleapis.com/auth/gmail.readonly",
              "https://www.googleapis.com/auth/gmail.modify"]

    def __init__(self):
        self._service = None

    def _get_token_path(self) -> Path:
        path = settings.gmail_credentials_path or "credentials.json"
        return Path(path).parent / "token.json"

    def _get_credentials_path(self) -> str:
        return settings.gmail_credentials_path or "credentials.json"

    def _get_service_sync(self):
        if self._service:
            return self._service
        creds_path = self._get_credentials_path()
        token_path = self._get_token_path()

        if not os.path.exists(creds_path):
            raise FileNotFoundError(
                f"credentials.json not found at '{creds_path}'. "
                f"Download it from Google Cloud Console and place it in the backend/ folder."
            )

        creds = None
        if token_path.exists():
            creds = Credentials.from_authorized_user_file(str(token_path), self.SCOPES)

        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                flow = InstalledAppFlow.from_client_secrets_file(creds_path, self.SCOPES)
                creds = flow.run_local_server(port=0, open_browser=True)
            token_path.parent.mkdir(parents=True, exist_ok=True)
            token_path.write_text(creds.to_json())

        self._service = build("gmail", "v1", credentials=creds)
        return self._service

    async def fetch_unread(self) -> list[EmailMessage]:
        service = await asyncio.to_thread(self._get_service_sync)
        max_results = settings.max_emails_per_poll
        results = await asyncio.to_thread(
            lambda: service.users().messages().list(
                userId="me", q="is:unread", maxResults=max_results
            ).execute()
        )

        messages = []
        for msg in results.get("messages", []):
            full = await asyncio.to_thread(
                lambda: service.users().messages().get(userId="me", id=msg["id"], format="raw").execute()
            )
            raw_bytes = base64.urlsafe_b64decode(full["raw"].encode("ASCII"))
            mime_msg = email.message_from_bytes(raw_bytes)

            subject = mime_msg.get("Subject", "")
            sender = mime_msg.get("From", "")
            received_str = mime_msg.get("Date", "")
            received_at = self._parse_date(received_str)
            body_text = self._get_body(mime_msg)

            attachments = []
            for part in mime_msg.walk():
                if part.get_content_type() == "application/pdf" and part.get_payload(decode=True):
                    attachments.append(part.get_payload(decode=True))

            messages.append(EmailMessage(
                id=msg["id"],
                source="gmail",
                subject=subject,
                body=body_text,
                sender=sender,
                received_at=received_at,
                attachments=attachments,
            ))
        return messages

    async def mark_as_read(self, email_id: str) -> None:
        service = await asyncio.to_thread(self._get_service_sync)
        await asyncio.to_thread(
            lambda: service.users().messages().modify(
                userId="me", id=email_id, body={"removeLabelIds": ["UNREAD"]}
            ).execute()
        )

    def _get_body(self, mime_msg) -> str:
        for part in mime_msg.walk():
            if part.get_content_type() == "text/plain":
                payload = part.get_payload(decode=True)
                if payload:
                    return payload.decode("utf-8", errors="ignore")
            elif part.get_content_type() == "text/html":
                payload = part.get_payload(decode=True)
                if payload:
                    text = payload.decode("utf-8", errors="ignore")
                    return re.sub(r"<[^>]+>", " ", text)
        return ""

    def _parse_date(self, date_str: str) -> datetime:
        try:
            from email.utils import parsedate_to_datetime
            return parsedate_to_datetime(date_str)
        except Exception:
            return datetime.now(timezone.utc)
