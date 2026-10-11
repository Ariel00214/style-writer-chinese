from alembic import context
from sqlalchemy import engine_from_config,pool
from backend.db.models import Base
config=context.config;target_metadata=Base.metadata
def run_migrations_offline():context.configure(url=config.get_main_option('sqlalchemy.url'),target_metadata=target_metadata,literal_binds=True);context.run_migrations()
def run_migrations_online():
    connectable=engine_from_config(config.get_section(config.config_ini_section),prefix='sqlalchemy.',poolclass=pool.NullPool)
    with connectable.connect() as c:context.configure(connection=c,target_metadata=target_metadata);context.run_migrations()
run_migrations_offline() if context.is_offline_mode() else run_migrations_online()

