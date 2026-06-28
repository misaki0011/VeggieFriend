from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    google_api_key: str = ""
    gemini_model: str = "gemini-2.0-flash"
    data_dir: Path = Path("./data")

    @property
    def state_file(self) -> Path:
        return self.data_dir / "state.json"


settings = Settings()
