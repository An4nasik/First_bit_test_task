class MermaidGeneratorError(Exception):
    """Base exception for mermaid generator."""


class AIGenerationError(MermaidGeneratorError):
    """Failed to generate mermaid code via AI."""


class RenderError(MermaidGeneratorError):
    """Failed to render mermaid diagram."""


class ConfigurationError(MermaidGeneratorError):
    """Invalid configuration."""
