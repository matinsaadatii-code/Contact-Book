from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


ENV_FILE = Path(__file__).resolve().parent.parent.parent / ".env"


class Settings(BaseSettings):
    db_username: str
    db_password: SecretStr
    db_ip: str
    db_port: int
    db_name: str
    phone_hmac_key: SecretStr

    model_config = SettingsConfigDict(
        env_file=ENV_FILE,
        env_file_encoding="utf-8",
        extra="ignore", 
    )

    @property
    def database_url(self) -> str:
        return (f'postgresql+psycopg2://{self.db_username}:{self.db_password.get_secret_value()}'
        f'@{self.db_ip}:{self.db_port}/{self.db_name}')


settings = Settings()