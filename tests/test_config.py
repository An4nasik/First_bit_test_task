"""Tests for config module."""

import pytest
from pydantic import ValidationError

from mermaid_generator.config import Settings


class TestSettings:
    """Тесты для класса Settings."""

    def test_valid_settings(self, mock_settings):
        """Проверяем, что валидные настройки загружаются корректно."""
        from mermaid_generator.config import get_settings

        settings = get_settings()
        assert settings.openai_model == "gpt-4"
        assert settings.mermaid_theme == "default"
        assert settings.mermaid_timeout == 60

    def test_invalid_timeout(self, monkeypatch, mock_settings):
        """Проверяем валидацию таймаута."""
        monkeypatch.setenv("MERMAID_TIMEOUT", "0")

        with pytest.raises(ValidationError):
            Settings()

    def test_invalid_theme(self, monkeypatch, mock_settings):
        """Проверяем валидацию темы."""
        monkeypatch.setenv("MERMAID_THEME", "invalid_theme")

        with pytest.raises(ValidationError):
            Settings()

    def test_valid_themes(self, monkeypatch, mock_settings):
        """Проверяем все валидные темы."""
        valid_themes = ["default", "forest", "dark", "neutral", "base"]

        for theme in valid_themes:
            monkeypatch.setenv("MERMAID_THEME", theme)
            from mermaid_generator.config import clear_settings_cache
            clear_settings_cache()

            settings = Settings()
            assert settings.mermaid_theme == theme
