import atexit
import signal
import subprocess
import tempfile
from pathlib import Path
from typing import Optional

from .config import get_settings
from .exceptions import RenderError
from .logging import get_logger

log = get_logger(__name__)

_temp_files: set[Path] = set()


def _cleanup_temp_files() -> None:
    for f in _temp_files:
        try:
            f.unlink(missing_ok=True)
        except Exception:
            pass
    _temp_files.clear()


atexit.register(_cleanup_temp_files)
signal.signal(signal.SIGTERM, lambda *_: _cleanup_temp_files())


def _run_mmdc(
    input_path: Path,
    output_path: Path,
    theme: Optional[str] = None,
    background: Optional[str] = None,
) -> subprocess.CompletedProcess:
    settings = get_settings()
    cmd = ["mmdc", "-i", str(input_path), "-o", str(output_path)]

    if theme:
        cmd.extend(["-t", theme])
    if background:
        cmd.extend(["-b", background])

    puppeteer_config = settings.puppeteer_config_path
    if puppeteer_config and puppeteer_config.exists():
        cmd.extend(["-p", str(puppeteer_config)])

    log.debug("running_mmdc", cmd=" ".join(cmd))

    return subprocess.run(cmd, capture_output=True, text=True, timeout=settings.mermaid_timeout)


def render_mermaid(code: str, output_path: Path, theme: Optional[str] = None) -> None:
    settings = get_settings()
    log.info("rendering_diagram", output=str(output_path), theme=theme or settings.mermaid_theme)

    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".mmd", delete=False, encoding="utf-8"
    ) as f:
        f.write(code)
        temp_input = Path(f.name)
        _temp_files.add(temp_input)

    try:
        result = _run_mmdc(
            temp_input,
            output_path,
            theme=theme or settings.mermaid_theme,
            background=settings.mermaid_background,
        )

        if result.returncode != 0:
            log.error("mmdc_failed", stderr=result.stderr)
            raise RenderError(f"mmdc failed: {result.stderr}")
        if not output_path.exists():
            raise RenderError("Output file was not created")

        log.info("diagram_rendered", output=str(output_path))
    finally:
        temp_input.unlink(missing_ok=True)
        _temp_files.discard(temp_input)


def validate_mermaid(code: str) -> tuple[bool, str]:
    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".mmd", delete=False, encoding="utf-8"
    ) as f:
        f.write(code)
        temp_input = Path(f.name)
        _temp_files.add(temp_input)

    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
        temp_output = Path(f.name)
        _temp_files.add(temp_output)

    try:
        result = _run_mmdc(temp_input, temp_output)
        return (True, "") if result.returncode == 0 else (False, result.stderr)
    except subprocess.TimeoutExpired:
        return False, "Render timeout"
    finally:
        temp_input.unlink(missing_ok=True)
        temp_output.unlink(missing_ok=True)
        _temp_files.discard(temp_input)
        _temp_files.discard(temp_output)
