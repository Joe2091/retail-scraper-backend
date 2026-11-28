from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import URL, make_url


class Settings(BaseSettings):
    database_url: str
    database_url_unpooled: str | None = None

    model_config = SettingsConfigDict(
        env_file=(".env", ".env.local"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @staticmethod
    def _sqlalchemy_url(value: str) -> URL:
        url = make_url(value)
        if url.drivername in ("postgres", "postgresql"):
            return url.set(drivername="postgresql+psycopg")
        return url

    @property
    def sqlalchemy_url(self) -> URL:
        return self._sqlalchemy_url(self.database_url)

    @property
    def migration_url(self) -> URL:
        return self._sqlalchemy_url(self.database_url_unpooled or self.database_url)


settings = Settings()