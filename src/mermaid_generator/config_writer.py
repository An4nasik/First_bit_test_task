import re
import sys
from contextlib import contextmanager
from pathlib import Path
from typing import IO

from .logging import get_logger

log = get_logger(__name__)

ALLOWED_KEYS = frozenset({"MERMAID_THEME", "MERMAID_BACKGROUND"})
VALID_THEMES = frozenset({"default", "forest", "dark", "neutral", "base"})
ENV_FILE = Path(".env")


@contextmanager
def _file_lock(f: IO):
    if sys.platform != "win32":
        import fcntl
        fcntl.flock(f.fileno(), fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(f.fileno(), fcntl.LOCK_UN)
    else:
        import msvcrt
        msvcrt.locking(f.fileno(), msvcrt.LK_LOCK, 1)
        try:
            yield
        finally:
            try:
                msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, 1)
            except OSError:
                pass


def update_env_value(key: str, value: str) -> bool:
    if key not in ALLOWED_KEYS:
        log.warning("attempted_write_disallowed_key", key=key)
        return False

    if key == "MERMAID_THEME" and value not in VALID_THEMES:
        log.warning("invalid_theme_value", value=value)
        return False

    if not ENV_FILE.exists():
        log.warning("env_file_not_found", path=str(ENV_FILE))
        return False

    try:
        with open(ENV_FILE, "r+", encoding="utf-8") as f:
            with _file_lock(f):
                content = f.read()
                pattern = rf"^{re.escape(key)}=.*$"

                if re.search(pattern, content, re.MULTILINE):
                    new_content = re.sub(pattern, f"{key}={value}", content, flags=re.MULTILINE)
                else:
                    new_content = content.rstrip() + f"\n{key}={value}\n"

                f.seek(0)
                f.write(new_content)
                f.truncate()
                log.info("env_value_updated", key=key, value=value)
        return True
    except OSError as e:
        log.error("env_write_failed", error=str(e))
        return False
