from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DB_NAME: str
    DB_HOST: str
    DB_PORT: str
    DB_LOGIN: str
    DB_PASSWORD: str
    PASSWORD_SALT: str = Field(min_length=22, max_length=22)
    SECRET_KEY: str
    ALGORITHM: str
    ACCESS_TOKEN_EXPIRE_SECONDS: int
    JWT_ACCESS_COOKIE_NAME: str

    @property
    def DATABASE_URL_psycopg(self):  # noqa: N802
        return f"postgresql+psycopg2://{self.DB_LOGIN}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()  # type: ignore
