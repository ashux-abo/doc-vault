from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    database_url: str = "sqlite:///./vault.db"
    secret_key: str
    algorithm: str ="HS256"
    access_token_minute: int = 60
    aws_endpoint_url: str | None = None
    aws_region: str = "us-east-1"
    aws_access_key_id: str
    aws_secret_access_key: str
    s3_bucket_name: str
    presigned_url_expiry_seconds: int = 300
    model_config = SettingsConfigDict(env_file=".env")

settings = Settings()