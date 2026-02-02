"""Pytest fixtures for mermaid_generator tests."""

import pytest

from mermaid_generator.config import clear_settings_cache
from mermaid_generator.ai_client import clear_client_cache


@pytest.fixture(autouse=True)
def reset_caches():
    """Сбрасывает кэши между тестами."""
    yield
    clear_settings_cache()
    clear_client_cache()


@pytest.fixture
def mock_settings(monkeypatch):
    """Устанавливает тестовые переменные окружения."""
    monkeypatch.setenv("OPENAI_API_KEY", "test-api-key")
    monkeypatch.setenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
    monkeypatch.setenv("OPENAI_MODEL", "gpt-4")
    clear_settings_cache()
