import pytest
from pydantic import ValidationError

from mermaid_generator.config import Settings, clear_settings_cache
from mermaid_generator.ai_client import _clean_code, clear_client_cache
from mermaid_generator.config_writer import VALID_THEMES


class TestCleanCode:
    def test_clean_code_with_markdown_block(self):
        text = "```mermaid\nflowchart LR\n    A-->B\n```"
        assert _clean_code(text) == "flowchart LR\n    A-->B"

    def test_clean_code_without_markdown(self):
        text = "flowchart LR\n    A-->B"
        assert _clean_code(text) == "flowchart LR\n    A-->B"

    def test_clean_code_with_generic_block(self):
        text = "```\ngraph TD\n    A-->B\n```"
        assert _clean_code(text) == "graph TD\n    A-->B"

    def test_clean_code_strips_whitespace(self):
        text = "  \n flowchart LR\n    A-->B  \n"
        assert _clean_code(text) == "flowchart LR\n    A-->B"


class TestSettings:
    @pytest.fixture(autouse=True)
    def clear_cache(self):
        clear_settings_cache()
        yield
        clear_settings_cache()

    def test_settings_requires_api_key(self, monkeypatch):
        monkeypatch.delenv("OPENAI_API_KEY", raising=False)
        monkeypatch.delenv("OPENAI_BASE_URL", raising=False)
        monkeypatch.delenv("OPENAI_MODEL", raising=False)
        with pytest.raises(ValidationError):
            Settings(_env_file=None)

    def test_settings_loads_from_env(self, monkeypatch):
        monkeypatch.setenv("OPENAI_API_KEY", "test-key")
        monkeypatch.setenv("OPENAI_BASE_URL", "https://test.com")
        monkeypatch.setenv("OPENAI_MODEL", "test-model")

        settings = Settings(_env_file=None)
        assert settings.openai_api_key.get_secret_value() == "test-key"
        assert settings.openai_base_url == "https://test.com"
        assert settings.openai_model == "test-model"

    def test_mermaid_timeout_must_be_positive(self, monkeypatch):
        monkeypatch.setenv("OPENAI_API_KEY", "test-key")
        monkeypatch.setenv("OPENAI_BASE_URL", "https://test.com")
        monkeypatch.setenv("OPENAI_MODEL", "test-model")
        monkeypatch.setenv("MERMAID_TIMEOUT", "0")

        with pytest.raises(ValidationError):
            Settings(_env_file=None)


class TestValidThemes:
    def test_valid_themes_defined(self):
        assert "default" in VALID_THEMES
        assert "dark" in VALID_THEMES
        assert "forest" in VALID_THEMES
        assert "neutral" in VALID_THEMES
        assert "base" in VALID_THEMES

    def test_invalid_theme_not_in_set(self):
        assert "invalid" not in VALID_THEMES
        assert "" not in VALID_THEMES


class TestClientCache:
    def test_clear_client_cache_works(self):
        # Просто проверяем что функция не падает
        clear_client_cache()
