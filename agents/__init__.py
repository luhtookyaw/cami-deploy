def __getattr__(name):
    if name == "CAMI":
        from .counselor import CAMI

        return CAMI
    if name == "Client":
        from .client import Client

        return Client
    if name == "Env":
        from .env import Env

        return Env
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


__all__ = ["CAMI", "Client", "Env"]
