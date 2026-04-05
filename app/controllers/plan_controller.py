from app.exceptions import AppHttpException
from app.models.plan_model import PlanModel
from app.models.subscription_plan import SubscriptionPlan


class PlanController:
    def __init__(self):
        self.model = PlanModel()

    def list_plans(self, only_active: bool = True) -> list[SubscriptionPlan]:
        return self.model.find_all(only_active=only_active)

    def get_plan(self, plan_id: int) -> SubscriptionPlan:
        plan = self.model.find_by_id(plan_id)
        if not plan:
            raise AppHttpException("Plan no encontrado", 404, {"plan_id": plan_id})
        return plan

    def create_plan(self, data: dict) -> SubscriptionPlan:
        if self.model.find_by_name(data["name"]):
            raise AppHttpException("Ya existe un plan con ese nombre", 409, {"name": data["name"]})
        return self.model.create(data)

    def update_plan(self, plan_id: int, data: dict) -> SubscriptionPlan:
        self.get_plan(plan_id)
        return self.model.update(plan_id, data)
