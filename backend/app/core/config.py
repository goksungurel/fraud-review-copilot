from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    google_api_key: str = ""
    gemini_model: str = "gemini-2.0-flash"

    data_dir: str = "data"
    model_path: str = "ml/model.pkl"

    max_report_revisions: int = 2  # citation_guard -> report_writer donguyu icin ust sinir

    # Bos birakilirsa (ornegin lokal hizli test/eval kosusu) MemorySaver'a
    # duser; doluysa agent state'i ve case/audit kayitlari Postgres'te kalici olur.
    database_url: str = ""


settings = Settings()
