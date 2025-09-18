from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field


class LocalSettings(BaseSettings):
    model_config = SettingsConfigDict(extra="ignore")


class RedisConfig(LocalSettings):
    host: str = Field(default="localhost", alias="REDIS_HOST")
    port: int = Field(default="6379", alias="REDIS_PORT")
    user: str = Field(default="default", alias="REDIS_USER")
    password: str = Field(alias="REDIS_PASSWORD")

    @property
    def url(self) -> str:
        return f"redis://{self.user}:{self.password}@{self.host}:{self.port}"

class TelegramConfig(LocalSettings):
    token: str = Field(alias="TELEGRAM_BOT_TOKEN")
    admin_chat_id: int = Field(default=-1, alias="TELEGRAM_ADMIN_CHAT_ID")

# class RabbitConfig(LocalSettings):
#     host: str = Field(default="localhost", alias="RABBITMQ_HOST")
#     port: int = Field(default=5672, alias="RABBITMQ_PORT")
#     user: str = Field(default="guest", alias="RABBITMQ_USER")
#     password: str = Field(default="guest", alias="RABBITMQ_PASSWORD")
#     vhost: str = Field(default="/", alias="RABBITMQ_VHOST")
#
#     @property
#     def url(self) -> str:
#         return f"amqp://{self.user}:{self.password}@{self.host}:{self.port}{self.vhost}"


# class MinioConfig(LocalSettings):
#     bucket_name: str = Field(alias="MINIO_BUCKET_NAME", default="redditrot")
#     endpoint: str = Field(alias="MINIO_ENDPOINT", default="http://localhost:9000")
#     access_key: str = Field(alias="MINIO_USER")
#     secret_key: str = Field(alias="MINIO_PASSWORD")


class Env(LocalSettings):
    redis: RedisConfig = Field(default_factory=RedisConfig)
    telegram: TelegramConfig = Field(default_factory=TelegramConfig)
    # rabbit: RabbitConfig = Field(default_factory=RabbitConfig)
    # minio: MinioConfig = Field(default_factory=MinioConfig)

    @classmethod
    def load(cls) -> "Env":
        return cls()


env = Env.load()
