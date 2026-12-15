from contextlib import contextmanager
from contextvars import ContextVar


current_actor = ContextVar("current_actor", default=None)


@contextmanager
def actor_context(user):
    token = current_actor.set(user)
    try:
        yield
    finally:
        current_actor.reset(token)


class CurrentUserMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        actor = request.user if request.user.is_authenticated else None
        token = current_actor.set(actor)
        try:
            return self.get_response(request)
        finally:
            current_actor.reset(token)
