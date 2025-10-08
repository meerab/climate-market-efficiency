"""
Configuration management for the Climate→Market Risk Research System.

This module handles loading and managing configuration settings from YAML files,
environment variables, and command-line arguments.
"""

import os
from pathlib import Path
from typing import Any, Dict, Optional

import yaml
from pydantic import BaseModel, Field


class DataConfig(BaseModel):
    """Configuration for data collection parameters."""

    start_date: str = "2020-01-01"
    end_date: str = "2024-12-31"
    timezone: str = "UTC"
    data_dir: str = "data"
    api_limits: Dict[str, int] = Field(default_factory=dict)


class ClimateConfig(BaseModel):
    """Configuration for climate data sources."""

    noaa: Dict[str, Any] = Field(default_factory=dict)
    nasa: Dict[str, Any] = Field(default_factory=dict)
    gdelt: Dict[str, Any] = Field(default_factory=dict)


class MarketConfig(BaseModel):
    """Configuration for market data sources."""

    sectors: Dict[str, str] = Field(default_factory=dict)
    volatility: Dict[str, Any] = Field(default_factory=dict)
    fred_series: list = Field(default_factory=list)


class CSIConfig(BaseModel):
    """Configuration for Climate Stress Index construction."""

    components: Dict[str, Any] = Field(default_factory=dict)
    regional_variants: list = Field(default_factory=list)


class AnalysisConfig(BaseModel):
    """Configuration for analysis parameters."""

    significance_level: float = 0.05
    min_events: int = 10
    outlier_threshold: float = 2.0
    robustness_checks: bool = True
    granger: Dict[str, Any] = Field(default_factory=dict)
    event_study: Dict[str, Any] = Field(default_factory=dict)
    hmm: Dict[str, Any] = Field(default_factory=dict)
    random_forest: Dict[str, Any] = Field(default_factory=dict)


class VisualizationConfig(BaseModel):
    """Configuration for visualization settings."""

    style: str = "seaborn-v0_8"
    figure_size: list = [12, 8]
    dpi: int = 300
    font_family: str = "serif"
    font_size: int = 10
    color_palette: str = "colorblind"
    figures: Dict[str, Dict[str, int]] = Field(default_factory=dict)


class LoggingConfig(BaseModel):
    """Configuration for logging settings."""

    level: str = "INFO"
    format: str = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
    file: str = "logs/pipeline.log"


class OutputConfig(BaseModel):
    """Configuration for output settings."""

    save_intermediate: bool = True
    figure_format: list = ["png", "pdf"]
    table_format: str = "csv"


class Settings(BaseModel):
    """Main configuration model."""

    data: DataConfig = Field(default_factory=DataConfig)
    climate: ClimateConfig = Field(default_factory=ClimateConfig)
    markets: MarketConfig = Field(default_factory=MarketConfig)
    csi: CSIConfig = Field(default_factory=CSIConfig)
    analysis: AnalysisConfig = Field(default_factory=AnalysisConfig)
    visualization: VisualizationConfig = Field(default_factory=VisualizationConfig)
    logging: LoggingConfig = Field(default_factory=LoggingConfig)
    outputs: OutputConfig = Field(default_factory=OutputConfig)
    random_seed: int = 42


def load_config(config_path: Optional[str] = None) -> Settings:
    """
    Load configuration from YAML file and environment variables.

    Parameters
    ----------
    config_path : str, optional
        Path to configuration YAML file. If None, uses default path.

    Returns
    -------
    Settings
        Loaded configuration object.

    Raises
    ------
    FileNotFoundError
        If configuration file is not found.
    yaml.YAMLError
        If configuration file is invalid YAML.
    """
    if config_path is None:
        config_path = Path(__file__).parent.parent.parent / "config" / "settings.yaml"

    config_path = Path(config_path)

    if not config_path.exists():
        raise FileNotFoundError(f"Configuration file not found: {config_path}")

    with open(config_path, "r") as f:
        config_data = yaml.safe_load(f)

    # Override with environment variables
    config_data = _apply_env_overrides(config_data)

    return Settings(**config_data)


def _apply_env_overrides(config_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Apply environment variable overrides to configuration.

    Parameters
    ----------
    config_data : dict
        Configuration data from YAML file.

    Returns
    -------
    dict
        Configuration data with environment variable overrides applied.
    """
    # API keys
    if os.getenv("NOAA_API_KEY"):
        config_data.setdefault("climate", {}).setdefault("noaa", {})[
            "api_key"
        ] = os.getenv("NOAA_API_KEY")

    if os.getenv("FRED_API_KEY"):
        config_data.setdefault("markets", {}).setdefault("fred", {})[
            "api_key"
        ] = os.getenv("FRED_API_KEY")

    # Date ranges
    if os.getenv("START_DATE"):
        config_data.setdefault("data", {})["start_date"] = os.getenv("START_DATE")

    if os.getenv("END_DATE"):
        config_data.setdefault("data", {})["end_date"] = os.getenv("END_DATE")

    # Random seed
    if os.getenv("RANDOM_SEED"):
        config_data["random_seed"] = int(os.getenv("RANDOM_SEED"))

    return config_data


def get_settings() -> Settings:
    """
    Get the global settings instance.

    Returns
    -------
    Settings
        Global configuration settings.
    """
    if not hasattr(get_settings, "_instance"):
        get_settings._instance = load_config()
    return get_settings._instance


# Global settings instance
_settings: Optional[Settings] = None


def get_global_settings() -> Settings:
    """
    Get or create the global settings instance.

    Returns
    -------
    Settings
        Global configuration settings.
    """
    global _settings
    if _settings is None:
        _settings = load_config()
    return _settings
