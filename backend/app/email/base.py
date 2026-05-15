from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime


@dataclass
class EmailMessage:
    id: str
    source: str
    subject: str
    body: str
    sender: str
    received_at: datetime
    attachments: list[bytes]


class EmailConnector(ABC):

    @abstractmethod
    async def fetch_unread(self) -> list[EmailMessage]:
        ...

    @abstractmethod
    async def mark_as_read(self, email_id: str) -> None:
        ...
