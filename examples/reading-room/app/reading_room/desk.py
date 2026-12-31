from datetime import date, timedelta

from . import fees, notices
from .grace import days_late


class Refused(Exception):
    pass


class Desk:
    def __init__(self, settings):
        self.settings = settings
        self.loans = {}
        fees.use_2025_rates()
        fees.use_rates(settings["rates"])

    def checkout(self, request):
        if "member" in request:
            member = request["member"]
        elif "card_no" in request:
            member = "m" + str(request["card_no"]).zfill(4)
        else:
            raise Refused("no member")
        held = self.loans.setdefault(member, {})
        if len(held) >= self.settings["max_loans"]:
            raise Refused("too many loans")
        day = date.fromisoformat(request["day"])
        due = day + timedelta(days=self.settings["loan_days"])
        held[request["item"]] = {"kind": request["kind"], "due": due}
        return notices.send(self.settings["notices"], member, f"{request['item']} is due on {due}")

    def give_back(self, request):
        loan = self.loans[request["member"]].pop(request["item"])
        late = days_late(loan["due"], date.fromisoformat(request["day"]), self.settings["grace"])
        return fees.late_fee(loan["kind"], late)
