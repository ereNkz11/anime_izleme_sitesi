from __future__ import annotations

from logging.config import fileConfig
from pathlib import Path
import sys

from alembic import context
from sqlalchemy import engine_from_config, pool

# Alembic çalışırken uygulama paketinin import edilebilmesi için backend kökü path'e eklenir.
BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from app.core.config import settings
from app.db.base import Base

# Bu nesne, alembic.ini dosyasındaki değerlere erişmek için kullanılır.
config = context.config

# Alembic bağlantı adresi uygulamanın merkezi ayar sınıfından alınır.
config.set_main_option("sqlalchemy.url", settings.DATABASE_URL)

# Log yapılandırması alembic.ini üzerinden yüklenir.
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Otomatik migration üretimi için tüm model metadata bilgisi burada verilir.
target_metadata = Base.metadata


# Bağlantısız modda migration komutlarını üretir.
def run_migrations_offline() -> None:
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
        compare_server_default=True,
    )

    with context.begin_transaction():
        context.run_migrations()


# Gerçek veritabanı bağlantısı ile migration komutlarını çalıştırır.
def run_migrations_online() -> None:
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
            compare_server_default=True,
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
