import enum

from sqlalchemy import Enum


def pg_enum(enum_cls: type[enum.Enum], name: str) -> Enum:
    """Postgres ENUM bound to an str Enum's *values* (not member names)."""
    return Enum(enum_cls, name=name, values_callable=lambda obj: [e.value for e in obj])
