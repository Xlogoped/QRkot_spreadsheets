from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.crud.base import CRUDBase
from app.models import Donation, CharityProject


class CRUDDonation(CRUDBase):
    async def get_by_user(
        self, session: AsyncSession, user_id: int
    ) -> Donation:
        """
        Получает список всех пожертвований, сделанных конкретным пользователем.
        session (AsyncSession): Асинхронная сессия SQLAlchemy.
        user_id (int): Идентификатор пользователя.

        Return:
            list[Donation]: Список пожертвований, связанных с пользователем.
        """
        donations = await session.execute(
            select(Donation).where(Donation.user_id == user_id)
        )
        return donations.scalars().all()

# Экземпляр CRUDDonation для работы с моделью Donation и
# автоматическим распределением средств на CharityProject.


donation_crud = CRUDDonation(model=Donation, outer_model=CharityProject)
