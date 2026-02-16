"""Configuration management using Pydantic settings."""
from pydantic import Field
from pydantic_settings import BaseSettings
from typing import Optional
import os


class Settings(BaseSettings):
    """Application settings loaded from environment or config."""
    
    # OpenAI Configuration
    openai_api_key: str = Field(
        ...,
        description="OpenAI API key for image generation and chat"
    )
    openai_model: str = Field(
        default="gpt-4o",
        description="OpenAI model for text generation"
    )
    image_model: str = Field(
        default="gpt-image-1.5",
        description="Model for image generation"
    )
    
    # Image Generation Settings
    default_image_size: str = Field(
        default="1024x1024",
        description="Default image size for generation"
    )
    default_image_quality: str = Field(
        default="hd",
        description="Image quality (standard or hd)"
    )
    default_num_proposals: int = Field(
        default=3,
        ge=2,
        le=4,
        description="Default number of proposals to generate"
    )
    
    # Storage Settings
    output_dir: str = Field(
        default="output",
        description="Directory for output files"
    )
    images_dir: str = Field(
        default="output/images",
        description="Directory for generated images"
    )
    sessions_dir: str = Field(
        default="output/sessions",
        description="Directory for session data"
    )
    
    # Workflow Settings
    max_iterations: int = Field(
        default=5,
        description="Maximum iterations before requiring manual intervention"
    )
    auto_save_sessions: bool = Field(
        default=True,
        description="Automatically save session data"
    )
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"


def get_settings() -> Settings:
    """
    Get application settings.
    First tries environment variables, then falls back to defaults.
    """
    # Check for API key in environment
    api_key = os.getenv("OPENAI_API_KEY")
    
    if api_key:
        return Settings(openai_api_key=api_key)
    
    # If no env var, you can load from a config file or raise an error
    raise ValueError(
        "OPENAI_API_KEY not found. Please set it in environment or .env file"
    )


def load_settings_from_config(config_path: str) -> Settings:
    """Load settings from a JSON config file."""
    import json
    
    with open(config_path, 'r', encoding='utf-8') as f:
        config = json.load(f)
    
    # Extract OpenAI API key from the analysis section
    api_key = config.get("analysis", {}).get("openai_api_key")
    model = config.get("analysis", {}).get("model", "gpt-4o")
    
    if not api_key:
        raise ValueError("openai_api_key not found in config file")
    
    return Settings(
        openai_api_key=api_key,
        openai_model=model
    )
