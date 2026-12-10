from app.config import Settings

def test_settings_parse_cors_and_positive_values():
    settings = Settings(_env_file=None, jwt_secret="test-secret-at-least-thirty-two-characters-long", cors_origins="http://localhost:5173, http://localhost:8080", jwt_minutes=15)
    assert settings.cors_origins == ["http://localhost:5173", "http://localhost:8080"]
    assert settings.jwt_minutes == 15

def test_settings_normalize_standard_postgres_url():
    settings = Settings(_env_file=None, jwt_secret="test-secret-at-least-thirty-two-characters-long", database_url="postgresql://user:password@db.example:5432/slotwise")
    assert settings.database_url == "postgresql+psycopg://user:password@db.example:5432/slotwise"
