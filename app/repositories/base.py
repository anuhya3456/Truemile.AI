"""
Base repository pattern for data access.
"""
from abc import ABC, abstractmethod
from typing import Any, Dict, Generic, List, Optional, Type, TypeVar, Union
from uuid import UUID

from sqlalchemy import select, update, delete, and_, or_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from pydantic import BaseModel

from app.infrastructure.logging import get_logger
from app.models.base import BaseModel as DBBaseModel

ModelType = TypeVar("ModelType", bound=DBBaseModel)
CreateSchemaType = TypeVar("CreateSchemaType", bound=BaseModel)
UpdateSchemaType = TypeVar("UpdateSchemaType", bound=BaseModel)

logger = get_logger()


class BaseRepository(Generic[ModelType, CreateSchemaType, UpdateSchemaType], ABC):
    """Base repository with CRUD operations."""
    
    def __init__(self, model: Type[ModelType], tenant_id: str):
        self.model = model
        self.tenant_id = tenant_id
        self.logger = logger.bind(tenant_id=tenant_id)
    
    async def get(self, db: AsyncSession, id: Union[str, UUID]) -> Optional[ModelType]:
        """Get a single record by ID."""
        try:
            stmt = select(self.model).where(
                and_(
                    self.model.id == id,
                    self.model.tenant_id == self.tenant_id
                )
            )
            result = await db.execute(stmt)
            return result.scalar_one_or_none()
        except Exception as e:
            self.logger.error("Failed to get record", id=str(id), error=str(e))
            raise
    
    async def get_multi(
        self, 
        db: AsyncSession, 
        skip: int = 0, 
        limit: int = 100,
        **filters
    ) -> List[ModelType]:
        """Get multiple records with pagination and filters."""
        try:
            stmt = select(self.model).where(self.model.tenant_id == self.tenant_id)
            
            # Apply filters
            for key, value in filters.items():
                if hasattr(self.model, key) and value is not None:
                    stmt = stmt.where(getattr(self.model, key) == value)
            
            stmt = stmt.offset(skip).limit(limit)
            result = await db.execute(stmt)
            return result.scalars().all()
        except Exception as e:
            self.logger.error("Failed to get multiple records", error=str(e))
            raise
    
    async def create(
        self, 
        db: AsyncSession, 
        *, 
        obj_in: CreateSchemaType
    ) -> ModelType:
        """Create a new record."""
        try:
            obj_data = obj_in.dict()
            obj_data["tenant_id"] = self.tenant_id
            
            db_obj = self.model(**obj_data)
            db.add(db_obj)
            await db.commit()
            await db.refresh(db_obj)
            
            self.logger.info(
                "Record created successfully",
                model=self.model.__name__,
                id=str(db_obj.id),
            )
            
            return db_obj
        except Exception as e:
            await db.rollback()
            self.logger.error("Failed to create record", error=str(e))
            raise
    
    async def update(
        self,
        db: AsyncSession,
        *,
        db_obj: ModelType,
        obj_in: Union[UpdateSchemaType, Dict[str, Any]]
    ) -> ModelType:
        """Update an existing record."""
        try:
            if isinstance(obj_in, dict):
                update_data = obj_in
            else:
                update_data = obj_in.dict(exclude_unset=True)
            
            for field, value in update_data.items():
                if hasattr(db_obj, field):
                    setattr(db_obj, field, value)
            
            db.add(db_obj)
            await db.commit()
            await db.refresh(db_obj)
            
            self.logger.info(
                "Record updated successfully",
                model=self.model.__name__,
                id=str(db_obj.id),
            )
            
            return db_obj
        except Exception as e:
            await db.rollback()
            self.logger.error("Failed to update record", error=str(e))
            raise
    
    async def delete(self, db: AsyncSession, *, id: Union[str, UUID]) -> ModelType:
        """Delete a record by ID."""
        try:
            obj = await self.get(db, id=id)
            if obj is None:
                raise ValueError(f"Record not found: {id}")
            
            await db.delete(obj)
            await db.commit()
            
            self.logger.info(
                "Record deleted successfully",
                model=self.model.__name__,
                id=str(id),
            )
            
            return obj
        except Exception as e:
            await db.rollback()
            self.logger.error("Failed to delete record", error=str(e))
            raise
    
    async def exists(self, db: AsyncSession, *, id: Union[str, UUID]) -> bool:
        """Check if a record exists by ID."""
        try:
            stmt = select(self.model.id).where(
                and_(
                    self.model.id == id,
                    self.model.tenant_id == self.tenant_id
                )
            )
            result = await db.execute(stmt)
            return result.scalar_one_or_none() is not None
        except Exception as e:
            self.logger.error("Failed to check record existence", error=str(e))
            return False
    
    async def count(self, db: AsyncSession, **filters) -> int:
        """Count records with optional filters."""
        try:
            stmt = select(self.model).where(self.model.tenant_id == self.tenant_id)
            
            # Apply filters
            for key, value in filters.items():
                if hasattr(self.model, key) and value is not None:
                    stmt = stmt.where(getattr(self.model, key) == value)
            
            result = await db.execute(stmt)
            return len(result.scalars().all())
        except Exception as e:
            self.logger.error("Failed to count records", error=str(e))
            return 0
    
    async def get_by_field(
        self, 
        db: AsyncSession, 
        field: str, 
        value: Any
    ) -> Optional[ModelType]:
        """Get a single record by field value."""
        try:
            if not hasattr(self.model, field):
                raise ValueError(f"Field {field} not found on model {self.model.__name__}")
            
            stmt = select(self.model).where(
                and_(
                    getattr(self.model, field) == value,
                    self.model.tenant_id == self.tenant_id
                )
            )
            result = await db.execute(stmt)
            return result.scalar_one_or_none()
        except Exception as e:
            self.logger.error(
                "Failed to get record by field",
                field=field,
                value=str(value),
                error=str(e),
            )
            raise
    
    async def get_multi_by_field(
        self,
        db: AsyncSession,
        field: str,
        value: Any,
        skip: int = 0,
        limit: int = 100
    ) -> List[ModelType]:
        """Get multiple records by field value."""
        try:
            if not hasattr(self.model, field):
                raise ValueError(f"Field {field} not found on model {self.model.__name__}")
            
            stmt = select(self.model).where(
                and_(
                    getattr(self.model, field) == value,
                    self.model.tenant_id == self.tenant_id
                )
            ).offset(skip).limit(limit)
            
            result = await db.execute(stmt)
            return result.scalars().all()
        except Exception as e:
            self.logger.error(
                "Failed to get multiple records by field",
                field=field,
                value=str(value),
                error=str(e),
            )
            raise


class TenantScopedRepository(BaseRepository[ModelType, CreateSchemaType, UpdateSchemaType]):
    """Repository with automatic tenant scoping."""
    
    def __init__(self, model: Type[ModelType], tenant_id: str):
        super().__init__(model, tenant_id)
    
    def get_tenant_filter(self):
        """Get tenant filter for queries."""
        return self.model.tenant_id == self.tenant_id
