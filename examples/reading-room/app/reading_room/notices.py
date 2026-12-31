HANDLERS = {}


def handler(name):
    def register(function):
        HANDLERS[name] = function
        return function
    return register


@handler("mail")
def by_mail(member, text):
    return f"mail to {member}: {text}"


@handler("post")
def by_post(member, text):
    return f"card posted to {member}: {text}"


def send(names, member, text):
    return [HANDLERS[name](member, text) for name in names]
