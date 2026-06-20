import os
import pytest
from envguard import EnvGuard, EnvGuardError, guard


def set_env(**kwargs):
    for k, v in kwargs.items():
        os.environ[k] = str(v)


def clear_env(*keys):
    for k in keys:
        os.environ.pop(k, None)


# --- EnvGuard subclass style ---

class TestRequired:
    def test_loads_required_str(self):
        set_env(APP_NAME="myapp")

        class Env(EnvGuard):
            APP_NAME: str

        env = Env()
        assert env.APP_NAME == "myapp"
        clear_env("APP_NAME")

    def test_loads_required_int(self):
        set_env(PORT="9000")

        class Env(EnvGuard):
            PORT: int

        env = Env()
        assert env.PORT == 9000
        clear_env("PORT")

    def test_loads_required_float(self):
        set_env(RATE="3.14")

        class Env(EnvGuard):
            RATE: float

        env = Env()
        assert env.RATE == 3.14
        clear_env("RATE")

    def test_raises_on_missing_required(self):
        clear_env("DATABASE_URL")

        class Env(EnvGuard):
            DATABASE_URL: str

        with pytest.raises(EnvGuardError) as exc:
            Env()
        assert "DATABASE_URL" in str(exc.value)
        assert "Missing" in str(exc.value)

    def test_raises_on_multiple_missing(self):
        clear_env("DB_URL", "API_KEY")

        class Env(EnvGuard):
            DB_URL: str
            API_KEY: str

        with pytest.raises(EnvGuardError) as exc:
            Env()
        assert "DB_URL" in str(exc.value)
        assert "API_KEY" in str(exc.value)


class TestOptional:
    def test_uses_default_when_not_set(self):
        clear_env("PORT")

        class Env(EnvGuard):
            PORT: int = 8080

        env = Env()
        assert env.PORT == 8080

    def test_overrides_default_when_set(self):
        set_env(PORT="9000")

        class Env(EnvGuard):
            PORT: int = 8080

        env = Env()
        assert env.PORT == 9000
        clear_env("PORT")

    def test_optional_str_default(self):
        clear_env("LOG_LEVEL")

        class Env(EnvGuard):
            LOG_LEVEL: str = "INFO"

        env = Env()
        assert env.LOG_LEVEL == "INFO"


class TestBoolCoercion:
    @pytest.mark.parametrize("value", ["true", "True", "TRUE", "1", "yes", "on"])
    def test_truthy_values(self, value):
        set_env(DEBUG=value)

        class Env(EnvGuard):
            DEBUG: bool

        assert Env().DEBUG is True
        clear_env("DEBUG")

    @pytest.mark.parametrize("value", ["false", "False", "FALSE", "0", "no", "off"])
    def test_falsy_values(self, value):
        set_env(DEBUG=value)

        class Env(EnvGuard):
            DEBUG: bool

        assert Env().DEBUG is False
        clear_env("DEBUG")

    def test_invalid_bool_raises(self):
        set_env(DEBUG="maybe")

        class Env(EnvGuard):
            DEBUG: bool

        with pytest.raises(EnvGuardError) as exc:
            Env()
        assert "DEBUG" in str(exc.value)
        clear_env("DEBUG")


class TestListCoercion:
    def test_comma_separated_list(self):
        set_env(ALLOWED_HOSTS="localhost,example.com,api.example.com")

        class Env(EnvGuard):
            ALLOWED_HOSTS: list

        env = Env()
        assert env.ALLOWED_HOSTS == ["localhost", "example.com", "api.example.com"]
        clear_env("ALLOWED_HOSTS")

    def test_list_strips_whitespace(self):
        set_env(HOSTS=" a , b , c ")

        class Env(EnvGuard):
            HOSTS: list

        env = Env()
        assert env.HOSTS == ["a", "b", "c"]
        clear_env("HOSTS")


class TestInvalidType:
    def test_invalid_int_raises(self):
        set_env(PORT="not-a-number")

        class Env(EnvGuard):
            PORT: int

        with pytest.raises(EnvGuardError) as exc:
            Env()
        assert "PORT" in str(exc.value)
        assert "int" in str(exc.value)
        clear_env("PORT")

    def test_reports_all_invalid_at_once(self):
        set_env(PORT="bad", WORKERS="also-bad")

        class Env(EnvGuard):
            PORT: int
            WORKERS: int

        with pytest.raises(EnvGuardError) as exc:
            Env()
        assert "PORT" in str(exc.value)
        assert "WORKERS" in str(exc.value)
        clear_env("PORT", "WORKERS")


# --- guard() one-liner style ---

class TestGuard:
    def test_guard_basic(self):
        set_env(HOST="localhost")
        env = guard(HOST=str)
        assert env.HOST == "localhost"
        clear_env("HOST")

    def test_guard_raises_on_missing(self):
        clear_env("SECRET_KEY")
        with pytest.raises(EnvGuardError):
            guard(SECRET_KEY=str)

    def test_guard_int(self):
        set_env(TIMEOUT="30")
        env = guard(TIMEOUT=int)
        assert env.TIMEOUT == 30
        clear_env("TIMEOUT")
