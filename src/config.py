"""Configuration management for KetoCal Assets."""

import os
from pathlib import Path
from typing import Optional

from pydantic import BaseSettings, Field


class Config(BaseSettings):
    """Application configuration using Pydantic BaseSettings."""
    
    # Firebase Configuration
    firebase_credentials_path: str = Field(
        default="firebase-credentials.json",
        env="FIREBASE_CREDENTIALS_PATH"
    )
    firebase_storage_bucket: str = Field(
        default="ketocal-app.appspot.com",
        env="FIREBASE_STORAGE_BUCKET"
    )
    firebase_project_id: str = Field(
        default="ketocal-app",
        env="FIREBASE_PROJECT_ID"
    )
    
    # Asset Configuration
    assets_base_path: Path = Field(
        default=Path("./assets"),
        env="ASSETS_BASE_PATH"
    )
    assets_upload_path: str = Field(
        default="ketocal-assets",
        env="ASSETS_UPLOAD_PATH"
    )
    
    # Image Processing Settings
    image_quality: int = Field(default=85, env="IMAGE_QUALITY")
    image_max_width: int = Field(default=1920, env="IMAGE_MAX_WIDTH")
    image_max_height: int = Field(default=1080, env="IMAGE_MAX_HEIGHT")
    webp_quality: int = Field(default=80, env="WEBP_QUALITY")
    
    # Recipe Configuration
    default_recipe_language: str = Field(default="he", env="DEFAULT_RECIPE_LANGUAGE")
    default_text_direction: str = Field(default="rtl", env="DEFAULT_TEXT_DIRECTION")
    
    # Development Settings
    debug: bool = Field(default=False, env="DEBUG")
    log_level: str = Field(default="INFO", env="LOG_LEVEL")
    
    class Config:
        """Pydantic configuration."""
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
    
    @property
    def assets_images_path(self) -> Path:
        """Get images directory path."""
        return self.assets_base_path / "images"
    
    @property
    def assets_videos_path(self) -> Path:
        """Get videos directory path."""
        return self.assets_base_path / "videos"
    
    @property
    def assets_recipes_path(self) -> Path:
        """Get recipes directory path."""
        return self.assets_base_path / "recipes"
    
    @property
    def assets_data_path(self) -> Path:
        """Get data directory path."""
        return self.assets_base_path / "data"
    
    @property
    def assets_icons_path(self) -> Path:
        """Get icons directory path."""
        return self.assets_base_path / "icons"
    
    def ensure_directories(self) -> None:
        """Ensure all asset directories exist."""
        directories = [
            self.assets_base_path,
            self.assets_images_path,
            self.assets_videos_path,
            self.assets_recipes_path,
            self.assets_data_path,
            self.assets_icons_path,
        ]
        
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)
    
    def validate_firebase_credentials(self) -> bool:
        """Validate that Firebase credentials file exists."""
        credentials_path = Path(self.firebase_credentials_path)
        return credentials_path.exists() and credentials_path.is_file()


# Global configuration instance
config = Config()


def get_config() -> Config:
    """Get the global configuration instance."""
    return config


def reload_config() -> Config:
    """Reload configuration from environment variables."""
    global config
    config = Config()
    return config