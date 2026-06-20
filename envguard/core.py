import os
from typing import Any, get_type_hints

_MISSING = object()


class EnvGuardError(Exception):
    pass


class EnvGuard:
    """
    Subclass this and declare your env vars as type-annotated class attributes.

    Required var:   DATABASE_URL: str
    Optional var:   PORT: int = 8080
    """

    def __init__(self):
        hints = get_type_hints(self.__class__)
        missing = []
        invalid = []

        for name, type_ in hints.items():
            if name.startswith("_"):
                continue

            raw = os.environ.get(name)
            has_default = name in self.__class__.__dict__
            default = self.__class__.__dict__.get(name, _MISSING)

            if raw is None:
                if not has_default:
                    missing.append((name, type_))
                else:
                    setattr(self, name, default)
                continue

            try:
                setattr(self, name, _coerce(raw, type_))
            except (ValueError, TypeError):
                invalid.append((name, type_.__name__, raw))

        errors = []
        if missing:
            errors.append("Missing required environment variables:")
            for name, type_ in missing:
                errors.append(f"  - {name} ({type_.__name__}): not set")
        if invalid:
            if errors:
                errors.append("")
            errors.append("Invalid environment variable values:")
            for name, type_name, raw in invalid:
                errors.append(f"  - {name}: expected {type_name}, got '{raw}'")

        if errors:
            raise EnvGuardError("\n" + "\n".join(errors))


def _coerce(value: str, type_: type) -> Any:
    if type_ is bool:
        if value.lower() in ("true", "1", "yes", "on"):
            return True
        if value.lower() in ("false", "0", "no", "off"):
            return False
        raise ValueError(f"Cannot convert to bool: {value!r}")
    if type_ is list:
        return [v.strip() for v in value.split(",") if v.strip()]
    return type_(value)


def guard(**schema) -> Any:
    """
    One-liner usage without subclassing:

        env = guard(DATABASE_URL=str, PORT=int, DEBUG=bool)
        print(env.DATABASE_URL)
    """

    class _Env(EnvGuard):
        pass

    _Env.__annotations__ = schema
    return _Env()
