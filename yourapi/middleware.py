
from abc import ABC, abstractmethod
from .core import Response
from .request import Request

class BaseMiddleware(ABC):
    """
    Optional bonus: class-based middleware interface.
    """
    def __init__(self, app):
        self.app = app  # next layer

    def __call__(self, request: Request, call_next):
        return self.dispatch(request, call_next)

    @abstractmethod
    def dispatch(self, request: Request, call_next) -> Response:
        raise NotImplementedError
