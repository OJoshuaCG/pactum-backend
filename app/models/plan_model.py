from sqlalchemy import func, select

from app.core.session import get_db
from app.models.subscription_plan import SubscriptionPlan


class PlanModel:
    def find_all(self, only_active: bool = True) -> list[SubscriptionPlan]:
        with get_db() as session:
            q = select(SubscriptionPlan)
            if only_active:
                q = q.where(SubscriptionPlan.is_active == True)  # noqa: E712
            q = q.order_by(SubscriptionPlan.price_monthly.asc())
            return list(session.scalars(q).all())

    def find_by_id(self, plan_id: int) -> SubscriptionPlan | None:
        with get_db() as session:
            return session.get(SubscriptionPlan, plan_id)

    def find_by_name(self, name: str) -> SubscriptionPlan | None:
        with get_db() as session:
            return session.scalar(
                select(SubscriptionPlan).where(SubscriptionPlan.name == name)
            )

    def create(self, data: dict) -> SubscriptionPlan:
        with get_db() as session:
            plan = SubscriptionPlan(**data)
            session.add(plan)
            session.flush()
            return plan

    def update(self, plan_id: int, data: dict) -> SubscriptionPlan | None:
        with get_db() as session:
            plan = session.get(SubscriptionPlan, plan_id)
            if not plan:
                return None
            for key, value in data.items():
                setattr(plan, key, value)
            session.flush()
            return plan

    def count(self) -> int:
        with get_db() as session:
            return session.scalar(
                select(func.count()).select_from(SubscriptionPlan)
            ) or 0
