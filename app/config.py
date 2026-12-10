from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# Đường dẫn tuyệt đối tới .env ở thư mục gốc dự án,
# để chạy từ đâu (systemd, Docker, terminal) cũng tìm đúng file.
ENV_FILE = Path(__file__).resolve().parent.parent / ".env"


class Settings(BaseSettings):
    # Biến môi trường thật của OS/container luôn ưu tiên hơn file .env
    model_config = SettingsConfigDict(
        env_file=ENV_FILE, env_file_encoding="utf-8", extra="ignore"
    )

    postgres_host: str = "localhost"
    postgres_port: int = 5432
    postgres_db: str
    postgres_user: str
    postgres_password: str

    app_host: str = "0.0.0.0"
    app_port: int = 8000


settings = Settings()