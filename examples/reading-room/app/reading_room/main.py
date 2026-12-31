import json
import sys
from pathlib import Path

from . import settings as config
from .desk import Desk, Refused

LIMIT = 6


def run(settings, requests):
    desk = Desk(config.complete(settings))
    lines = []
    for request in requests:
        action = request["action"]
        try:
            if action == "checkout":
                if settings.get("require_card") and not request.get("card_shown"):
                    raise Refused("show your card")
                lines += desk.checkout(request)
            elif action == "return":
                lines.append(f"{request['member']} pays {desk.give_back(request)} yen")
            elif action == "status":
                held = len(desk.loans.get(request["member"], {}))
                lines.append(f"{request['member']} may borrow {LIMIT - held} more")
        except Refused as reason:
            lines.append(f"refused: {reason}")
    return lines


if __name__ == "__main__":
    loaded = config.load(sys.argv[1])
    for line in run(loaded, json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))):
        print(line)
