import unittest

from reading_room.desk import Desk, Refused
from reading_room.main import run
from reading_room.settings import complete


def loan(item, **who):
    return {"item": item, "kind": "book", "day": "2026-10-01", **who}


class DeskTest(unittest.TestCase):
    def test_checkout_by_card(self):
        self.assertIn("m0007", Desk(complete({})).checkout(loan("B-101", card_no=7))[0])

    def test_limit(self):
        desk = Desk(complete({"max_loans": 2}))
        desk.checkout(loan("B-1", card_no=7))
        desk.checkout(loan("B-2", card_no=7))
        with self.assertRaises(Refused):
            desk.checkout(loan("B-3", card_no=7))

    def test_card_is_required(self):
        request = {"action": "checkout", **loan("B-1", member="m0007")}
        self.assertEqual(run({"require_card": True}, [request]), ["refused: show your card"])

    def test_late_fee(self):
        desk = Desk(complete({}))
        desk.checkout(loan("B-1", member="m0007"))
        self.assertEqual(desk.give_back({"member": "m0007", "item": "B-1", "day": "2026-10-20"}), 100)

    def test_weekend_grace(self):
        desk = Desk(complete({"grace": "weekend"}))
        desk.checkout(loan("B-1", member="m0007"))
        self.assertEqual(desk.give_back({"member": "m0007", "item": "B-1", "day": "2026-10-20"}), 60)


if __name__ == "__main__":
    unittest.main()
