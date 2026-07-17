from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import hash_password, verify_password
from app.models.user import User


async def get_user_by_email(session: AsyncSession, email: str) -> User | None:
    result = await session.execute(select(User).where(User.email == email))
    return result.scalar_one_or_none()


async def create_user(session: AsyncSession, email: str, password: str) -> User:
    user = User(email=email.strip().lower(), password_hash=hash_password(password))
    session.add(user)
    await session.commit()
    await session.refresh(user)
    return user


async def authenticate(session: AsyncSession, email: str, password: str) -> User | None:
    user = await get_user_by_email(session, email.strip().lower())
    if user is None or not verify_password(password, user.password_hash):
        return None
    return user


async def bootstrap_user(session: AsyncSession, email: str, password: str) -> None:
    """Create the seed account on first startup if it doesn't already exist."""
    existing = await get_user_by_email(session, email.strip().lower())
    if existing is None:
        await create_user(session, email, password)
