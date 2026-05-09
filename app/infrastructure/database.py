"""
Database connection and session management.
"""
from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import declarative_base
from sqlalchemy.pool import NullPool

from .config import settings
from .logging import get_logger

logger = get_logger()

# Create async engine with SQLite-specific configuration
if "sqlite" in settings.database_url:
    engine = create_async_engine(
        settings.database_url,
        echo=settings.debug,
        poolclass=NullPool,
    )
else:
    engine = create_async_engine(
        settings.database_url,
        pool_size=settings.database_pool_size,
        max_overflow=settings.database_max_overflow,
        echo=settings.debug,
    )

# Create async session factory
AsyncSessionFactory = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)

# Import models for metadata
from app.models.base import Base


async def get_async_session() -> AsyncGenerator[AsyncSession, None]:
    """Get a database session for dependency injection."""
    async with AsyncSessionFactory() as session:
        try:
            yield session
        except Exception as e:
            logger.error("Database session error", error=str(e))
            await session.rollback()
            raise
        finally:
            await session.close()


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """Get a database session for dependency injection."""
    async with AsyncSessionFactory() as session:
        try:
            yield session
        except Exception as e:
            logger.error("Database session error", error=str(e))
            await session.rollback()
            raise
        finally:
            await session.close()


class TenantDBSession:
    """Database session manager with tenant isolation."""
    
    def __init__(self, tenant_id: str):
        self.tenant_id = tenant_id
        self.logger = logger.bind(tenant_id=tenant_id)
    
    async def get_session(self) -> AsyncGenerator[AsyncSession, None]:
        """Get a tenant-scoped database session."""
        async with AsyncSessionFactory() as session:
            try:
                # Set tenant context in session info
                session.info["tenant_id"] = self.tenant_id
                yield session
            except Exception as e:
                self.logger.error("Tenant database session error", error=str(e))
                await session.rollback()
                raise
            finally:
                await session.close()


async def init_db() -> None:
    """Initialize database tables."""
    try:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        logger.info("Database initialized successfully")
    except Exception as e:
        logger.error("Failed to initialize database", error=str(e))
        raise


async def close_db() -> None:
    """Close database connections."""
    try:
        await engine.dispose()
        logger.info("Database connections closed")
    except Exception as e:
        logger.error("Error closing database connections", error=str(e))
