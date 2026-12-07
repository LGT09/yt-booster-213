"""Boost engines registry."""
from .base import BoostEngine
from .likes import LikeEngine
from .subscribers import SubscriberEngine
from .views import ViewEngine

ENGINES: dict[str, type[BoostEngine]] = {
    "views": ViewEngine,
    "subscribers": SubscriberEngine,
    "likes": LikeEngine,
}

__all__ = ["BoostEngine", "LikeEngine", "SubscriberEngine", "ViewEngine", "ENGINES"]
