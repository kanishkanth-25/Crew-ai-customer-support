"""PostgreSQL persistence for tickets, using SQLAlchemy 2.x."""

import uuid
from datetime import datetime, timezone

from sqlalchemy import DateTime, JSON, String, Text, create_engine, desc, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

from app.config import DATABASE_URL
from app.review import apply_review


class Base(DeclarativeBase):
    pass


class TicketRecord(Base):
    __tablename__ = "tickets"

    ticket_id: Mapped[str] = mapped_column(String(36), primary_key=True)
    customer_id: Mapped[str] = mapped_column(String(128), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="new")
    result: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )


class UserRecord(Base):
    __tablename__ = "users"

    user_id: Mapped[str] = mapped_column(String(36), primary_key=True)
    email: Mapped[str] = mapped_column(String(320), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(512), nullable=False)
    role: Mapped[str] = mapped_column(String(32), nullable=False, default="customer")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


_engine = create_engine(DATABASE_URL, pool_pre_ping=True) if DATABASE_URL else None


def _session() -> Session:
    if _engine is None:
        raise RuntimeError(
            "DATABASE_URL is missing. Set it in backend/.env to connect to PostgreSQL."
        )
    return Session(_engine)


def _serialize(ticket: TicketRecord) -> dict:
    return {
        "ticket_id": ticket.ticket_id,
        "customer_id": ticket.customer_id,
        "message": ticket.message,
        "status": ticket.status,
        "result": ticket.result,
        "created_at": ticket.created_at.isoformat(),
        "updated_at": ticket.updated_at.isoformat(),
    }


def _serialize_user(user: UserRecord) -> dict:
    return {
        "user_id": user.user_id,
        "email": user.email,
        "role": user.role,
        "created_at": user.created_at.isoformat(),
    }


def _serialize_user_for_login(user: UserRecord) -> dict:
    return {**_serialize_user(user), "password_hash": user.password_hash}


def init_db() -> None:
    """Create the initial table if it does not exist yet."""
    if _engine is None:
        raise RuntimeError(
            "DATABASE_URL is missing. Set it in backend/.env to connect to PostgreSQL."
        )
    try:
        Base.metadata.create_all(_engine)
    except SQLAlchemyError as exc:
        raise RuntimeError("Could not connect to PostgreSQL or create the tickets table") from exc


def create_ticket(customer_id: str, message: str) -> dict:
    now = datetime.now(timezone.utc)
    ticket = TicketRecord(
        ticket_id=str(uuid.uuid4()),
        customer_id=customer_id,
        message=message,
        status="new",
        created_at=now,
        updated_at=now,
    )
    with _session() as session:
        session.add(ticket)
        session.commit()
        session.refresh(ticket)
        return _serialize(ticket)


def create_user(email: str, password_hash: str, role: str = "customer") -> dict:
    if role not in {"customer", "agent", "admin"}:
        raise ValueError("Invalid user role")
    now = datetime.now(timezone.utc)
    user = UserRecord(
        user_id=str(uuid.uuid4()), email=email, password_hash=password_hash,
        role=role, created_at=now,
    )
    with _session() as session:
        try:
            session.add(user)
            session.commit()
            session.refresh(user)
        except SQLAlchemyError as exc:
            session.rollback()
            raise ValueError("Email is already registered") from exc
        return _serialize_user(user)


def get_user_by_email(email: str) -> dict | None:
    with _session() as session:
        user = session.scalar(select(UserRecord).where(UserRecord.email == email))
        return _serialize_user_for_login(user) if user else None


def get_user(user_id: str) -> dict | None:
    with _session() as session:
        user = session.get(UserRecord, user_id)
        return _serialize_user(user) if user else None


def list_tickets(
    limit: int = 50, offset: int = 0, status: str | None = None,
    customer_id: str | None = None,
) -> list[dict]:
    with _session() as session:
        query = select(TicketRecord).order_by(
            desc(TicketRecord.created_at), desc(TicketRecord.ticket_id)
        )
        if status is not None:
            query = query.where(TicketRecord.status == status)
        if customer_id is not None:
            query = query.where(TicketRecord.customer_id == customer_id)
        tickets = session.scalars(query.offset(offset).limit(limit)).all()
        return [_serialize(ticket) for ticket in tickets]


def get_ticket(ticket_id: str) -> dict | None:
    with _session() as session:
        ticket = session.get(TicketRecord, ticket_id)
        return _serialize(ticket) if ticket else None


def save_ticket_result(ticket_id: str, result: dict) -> None:
    with _session() as session:
        ticket = session.get(TicketRecord, ticket_id)
        if ticket is None:
            raise KeyError(f"Ticket {ticket_id} does not exist")
        ticket.status = "needs_human" if result.get("human_escalation") else "draft_ready"
        ticket.result = result
        ticket.updated_at = datetime.now(timezone.utc)
        session.commit()


def mark_ticket_processing(ticket_id: str) -> None:
    with _session() as session:
        ticket = session.get(TicketRecord, ticket_id)
        if ticket is None:
            raise KeyError(f"Ticket {ticket_id} does not exist")
        ticket.status = "processing"
        ticket.updated_at = datetime.now(timezone.utc)
        session.commit()


def review_ticket(
    ticket_id: str,
    reviewer_id: str,
    action: str,
    edited_reply: str | None = None,
    comment: str = "",
) -> dict | None:
    """Record a human review and return the updated ticket."""
    with _session() as session:
        ticket = session.get(TicketRecord, ticket_id)
        if ticket is None:
            return None
        if not ticket.result:
            raise ValueError("This ticket has no generated draft to review")
        result, new_status = apply_review(
            ticket.result,
            current_status=ticket.status,
            reviewer_id=reviewer_id,
            action=action,
            edited_reply=edited_reply,
            comment=comment,
        )
        ticket.result = result
        ticket.status = new_status
        ticket.updated_at = datetime.now(timezone.utc)
        session.commit()
        session.refresh(ticket)
        return _serialize(ticket)
