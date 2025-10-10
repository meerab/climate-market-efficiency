"""
Configuration management for the Climate→Market Risk Research System.

This module handles loading and managing configuration settings from YAML files,
environment variables, and command-line arguments.
"""

import os
from pathlib import Path
from typing import Any, Dict, Optional

import yaml
from pydantic import BaseModel, Field, validator

# Default configuration file path
CONFIG_FILE = Path(__file__).parent.parent.parent / "config" / "settings.yaml"


class DataConfig(BaseModel):
    """Configuration for data collection parameters."""

    start_date: str = "2020-01-01"
    end_date: str = "2024-12-31"
    timezone: str = "UTC"
    data_dir: str = "data"
    api_limits: Dict[str, int] = Field(default_factory=dict)

    @property
    def raw_dir(self) -> str:
        """Get raw data directory path."""
        return f"{self.data_dir}/raw"

    @property
    def processed_dir(self) -> str:
        """Get processed data directory path."""
        return f"{self.data_dir}/processed"

    @property
    def outputs_dir(self) -> str:
        """Get outputs directory path."""
        return f"{self.data_dir}/outputs"

    @validator("start_date", "end_date")
    def validate_dates(cls, v):
        """Validate date format."""
        try:
            from datetime import datetime

            datetime.strptime(v, "%Y-%m-%d")
            return v
        except ValueError:
            raise ValueError(f"Invalid date format: {v}. Expected YYYY-MM-DD")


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
    symbols: list = Field(default_factory=lambda: ["SPY", "XLE", "QQQ", "IWM"])
    market_index: str = "SPY"
    estimation_window: int = 250
    event_window: tuple = (-5, 5)

    @validator("estimation_window")
    def validate_estimation_window(cls, v):
        """Validate estimation window is positive."""
        if v <= 0:
            raise ValueError("Estimation window must be positive")
        return v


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

    @validator("significance_level")
    def validate_significance_level(cls, v):
        """Validate significance level is between 0 and 1."""
        if not 0 < v < 1:
            raise ValueError("Significance level must be between 0 and 1")
        return v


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
    log_dir: str = "logs"
    max_file_size: str = "10MB"
    backup_count: int = 5

    @property
    def log_file(self) -> str:
        """Get log file path."""
        return self.file


class OutputConfig(BaseModel):
    """Configuration for output settings."""

    save_intermediate: bool = True
    figure_format: list = ["png", "pdf"]
    table_format: str = "csv"
    output_dir: str = "outputs"
    report_format: str = "html"
    include_charts: bool = True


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

    @property
    def market(self) -> MarketConfig:
        """Alias for markets for backward compatibility."""
        return self.markets

    @property
    def output(self) -> OutputConfig:
        """Alias for outputs for backward compatibility."""
        return self.outputs

    class Config:
        """Pydantic configuration."""

        # Allow field aliases
        allow_population_by_field_name = True
        # Allow extra fields
        extra = "ignore"

    # Compatibility helpers for tests expecting Pydantic v2 API
    def model_dump(self, *args, **kwargs):  # type: ignore[override]
        try:
            return super().model_dump(*args, **kwargs)  # type: ignore[attr-defined]
        except AttributeError:
            return self.dict(*args, **kwargs)

    def model_dump_json(self, *args, **kwargs):  # type: ignore[override]
        try:
            return super().model_dump_json(*args, **kwargs)  # type: ignore[attr-defined]
        except AttributeError:
            return self.json(*args, **kwargs)

    def model_copy(self, *args, **kwargs):  # type: ignore[override]
        try:
            return super().model_copy(*args, **kwargs)  # type: ignore[attr-defined]
        except AttributeError:
            return self.copy(*args, **kwargs)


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
        config_path = CONFIG_FILE

    config_path = Path(config_path)

    # Start with default configuration
    config_data = {}

    # Load from file if it exists
    if config_path.exists():
        try:
            with open(config_path, "r") as f:
                config_data = yaml.safe_load(f) or {}
        except yaml.YAMLError:
            # If YAML is invalid, use defaults
            config_data = {}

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

    # Date ranges - support multiple formats
    if os.getenv("START_DATE"):
        config_data.setdefault("data", {})["start_date"] = os.getenv("START_DATE")
    if os.getenv("DATA_START_DATE"):
        config_data.setdefault("data", {})["start_date"] = os.getenv("DATA_START_DATE")

    if os.getenv("END_DATE"):
        config_data.setdefault("data", {})["end_date"] = os.getenv("END_DATE")
    if os.getenv("DATA_END_DATE"):
        config_data.setdefault("data", {})["end_date"] = os.getenv("DATA_END_DATE")

    # Market configuration
    if os.getenv("MARKET_SYMBOLS"):
        symbols = os.getenv("MARKET_SYMBOLS").split(",")
        config_data.setdefault("markets", {})["symbols"] = symbols
    if os.getenv("MARKET_MARKET_INDEX"):
        config_data.setdefault("markets", {})["market_index"] = os.getenv(
            "MARKET_MARKET_INDEX"
        )

    # Analysis configuration
    if os.getenv("ANALYSIS_SIGNIFICANCE_LEVEL"):
        config_data.setdefault("analysis", {})["significance_level"] = float(
            os.getenv("ANALYSIS_SIGNIFICANCE_LEVEL")
        )
    if os.getenv("ANALYSIS_MIN_EVENTS"):
        config_data.setdefault("analysis", {})["min_events"] = int(
            os.getenv("ANALYSIS_MIN_EVENTS")
        )

    # Logging configuration
    if os.getenv("LOGGING_LEVEL"):
        config_data.setdefault("logging", {})["level"] = os.getenv("LOGGING_LEVEL")

    # Output configuration
    if os.getenv("OUTPUT_REPORT_FORMAT"):
        config_data.setdefault("outputs", {})["report_format"] = os.getenv(
            "OUTPUT_REPORT_FORMAT"
        )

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
    # Always reload to pick up environment variable changes
    # Check if CONFIG_FILE is set in the module
    config_path = getattr(get_settings, "_config_path", None)
    if config_path is None:
        # Try to get from module-level CONFIG_FILE
        import sys

        current_module = sys.modules[__name__]
        config_path = getattr(current_module, "CONFIG_FILE", CONFIG_FILE)

    return load_config(config_path)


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
