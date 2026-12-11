from pathlib import Path

from dotenv import load_dotenv
from pydantic_settings import BaseSettings

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
LOGS_DIR = BASE_DIR / "logs"
SUKO_DIR = BASE_DIR / "suko"


class PentahoRepoSettings(BaseSettings):
    """Настройки pentaho репозитория."""

    user: str = "user"
    password: str = "password"
    host: str = "postgres"
    port: str = "5432"
    name: str = ""

    @property
    def conn_info(self) -> dict:
        return {
            "host": self.host,
            "port": self.port,
            "user": self.user,
            "password": self.password,
            "database": self.name,
        }

    class Config:
        env_prefix = "PENTAHO_REPO__"


class BlifeSettings(BaseSettings):
    """Настройки blife."""

    token: str = ""
    user_id: int = 0
    group_id: int = 0
    folder_id: int = 0
    a2_responsible_id: int = 0
    holding_responsible_id: int = 0

    @property
    def url(self) -> dict:
        return f"https://blife.baiterek.gov.kz/rest/{self.user_id}/{self.token}/"

    class Config:
        env_prefix = "BLIFE__"


class DbSettings(BaseSettings):
    """Настройки базы данных."""

    user: str = "user"
    password: str = "password"
    host: str = "postgres"
    port: str = "5432"
    name: str = ""

    @property
    def conn_info(self) -> dict:
        return {
            "host": self.host,
            "port": self.port,
            "user": self.user,
            "password": self.password,
            "database": self.name,
        }

    class Config:
        env_prefix = "DB__"


class Settings(BaseSettings):
    """Общие настройки приложения."""

    pentaho_repo: PentahoRepoSettings = PentahoRepoSettings()
    blife: BlifeSettings = BlifeSettings()
    db: DbSettings = DbSettings()


settings = Settings()
