import base64
from datetime import datetime

import httpx

from app.config import settings
from app.email.base import EmailConnector, EmailMessage


class M365Connector(EmailConnector):
    def __init__(self):
        self._access_token: str | None = None
        self._graph_url = "https://graph.microsoft.com/v1.0"

    async def _acquire_token(self) -> str:
        if self._access_token:
            return self._access_token
        from msal import ConfidentialClientApplication

        app = ConfidentialClientApplication(
            settings.m365_client_id,
            authority=f"https://login.microsoftonline.com/{settings.m365_tenant_id}",
            client_credential=settings.m365_client_secret,
        )
        result = app.acquire_token_for_client(scopes=["https://graph.microsoft.com/.default"])
        if "access_token" not in result:
            raise RuntimeError(f"Failed to acquire token: {result.get('error_description')}")
        self._access_token = result["access_token"]
        return self._access_token

    async def fetch_unread(self) -> list[EmailMessage]:
        token = await self._acquire_token()
        headers = {"Authorization": f"Bearer {token}"}
        url = f"{self._graph_url}/users/{settings.m365_user_email}/messages"
        params = {
            "$filter": "isRead eq false",
            "$top": settings.max_emails_per_poll,
            "$orderby": "receivedDateTime desc",
        }
        async with httpx.AsyncClient() as client:
            resp = await client.get(url, headers=headers, params=params)
            resp.raise_for_status()
            data = resp.json()

        messages = []
        for item in data.get("value", []):
            body_text = item.get("body", {}).get("content", "")
            if item.get("body", {}).get("contentType") == "html":
                import re
                body_text = re.sub(r"<[^>]+>", " ", body_text)

            attachments = await self._get_attachments(item["id"], headers)

            messages.append(EmailMessage(
                id=item["id"],
                source="m365",
                subject=item.get("subject", ""),
                body=body_text.strip(),
                sender=item.get("from", {}).get("emailAddress", {}).get("address", ""),
                received_at=datetime.fromisoformat(item["receivedDateTime"].replace("Z", "+00:00")),
                attachments=attachments,
            ))
        return messages

    async def _get_attachments(self, message_id: str, headers: dict) -> list[bytes]:
        url = f"{self._graph_url}/users/{settings.m365_user_email}/messages/{message_id}/attachments"
        async with httpx.AsyncClient() as client:
            resp = await client.get(url, headers=headers)
            if resp.status_code != 200:
                return []
            data = resp.json()

        result = []
        for att in data.get("value", []):
            if att.get("contentType") == "application/pdf":
                raw = base64.b64decode(att["contentBytes"])
                result.append(raw)
        return result

    async def mark_as_read(self, email_id: str) -> None:
        token = await self._acquire_token()
        headers = {"Authorization": f"Bearer {token}"}
        url = f"{self._graph_url}/users/{settings.m365_user_email}/messages/{email_id}"
        async with httpx.AsyncClient() as client:
            await client.patch(url, headers=headers, json={"isRead": True})
