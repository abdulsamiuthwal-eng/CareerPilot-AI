import uuid
import logging
from datetime import datetime, timezone
from typing import (
    Any, Dict, Generic, List, Optional, Protocol, Tuple, Type, TypeVar,
    Union,
)

from sqlalchemy import select, func, delete, update, and_, or_, text, asc, desc
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql import Select, expression

from app.core.database import Base, async_session_factory

logger = logging.getLogger(__name__)

ModelType = TypeVar("ModelType", bound=Base)


class BaseRepository(Generic[ModelType]):
    def __init__(self, model: Type[ModelType], db: Optional[AsyncSession] = None):
        self.model = model
        self._db = db

    @property
    def db(self) -> AsyncSession:
        if not self._db:
            raise RuntimeError("Database session not set")
        return self._db

    def set_session(self, db: AsyncSession):
        self._db = db

    async def _paginate_query(
        self,
        stmt: Select,
        page: int = 1,
        page_size: int = 20,
    ) -> Tuple[List[ModelType], int, int, int]:
        count_stmt = select(func.count()).select_from(stmt.subquery())
        total_result = await self.db.execute(count_stmt)
        total = total_result.scalar() or 0

        offset = (page - 1) * page_size
        stmt = stmt.limit(page_size).offset(offset)
        result = await self.db.execute(stmt)
        items = list(result.scalars().all())

        total_pages = max(1, (total + page_size - 1) // page_size)
        return items, total, page, total_pages

    async def _build_filters(
        self,
        stmt: Select,
        filters: Optional[Dict[str, Any]] = None,
        search: Optional[str] = None,
        search_columns: Optional[List[str]] = None,
        date_from: Optional[datetime] = None,
        date_to: Optional[datetime] = None,
        date_column: str = "created_at",
    ) -> Select:
        if filters:
            for key, value in filters.items():
                if hasattr(self.model, key):
                    if isinstance(value, list):
                        stmt = stmt.where(getattr(self.model, key).in_(value))
                    else:
                        stmt = stmt.where(getattr(self.model, key) == value)

        if search and search_columns:
            search_clauses = []
            for col in search_columns:
                if hasattr(self.model, col):
                    search_clauses.append(
                        getattr(self.model, col).ilike(f"%{search}%")
                    )
            if search_clauses:
                stmt = stmt.where(or_(*search_clauses))

        if date_from and hasattr(self.model, date_column):
            stmt = stmt.where(getattr(self.model, date_column) >= date_from)

        if date_to and hasattr(self.model, date_column):
            stmt = stmt.where(getattr(self.model, date_column) <= date_to)

        return stmt

    async def create(self, **kwargs) -> ModelType:
        instance = self.model(**kwargs)
        self.db.add(instance)
        await self.db.flush()
        await self.db.refresh(instance)
        return instance

    async def bulk_create(self, items: List[Dict[str, Any]]) -> List[ModelType]:
        instances = [self.model(**item) for item in items]
        self.db.add_all(instances)
        await self.db.flush()
        for instance in instances:
            await self.db.refresh(instance)
        return instances

    async def get(self, id: uuid.UUID) -> Optional[ModelType]:
        stmt = select(self.model).where(
            self.model.id == id,
            self._not_deleted(),
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_ids(self, ids: List[uuid.UUID]) -> List[ModelType]:
        stmt = select(self.model).where(
            self.model.id.in_(ids),
            self._not_deleted(),
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def get_by(
        self,
        filters: Dict[str, Any],
        single: bool = True,
    ) -> Optional[Union[ModelType, List[ModelType]]]:
        stmt = select(self.model).where(
            and_(
                *[getattr(self.model, k) == v for k, v in filters.items()],
                self._not_deleted(),
            )
        )
        result = await self.db.execute(stmt)
        if single:
            return result.scalar_one_or_none()
        return list(result.scalars().all())

    async def list(
        self,
        page: int = 1,
        page_size: int = 20,
        filters: Optional[Dict[str, Any]] = None,
        search: Optional[str] = None,
        search_columns: Optional[List[str]] = None,
        order_by: Optional[str] = None,
        order_desc: bool = True,
        date_from: Optional[datetime] = None,
        date_to: Optional[datetime] = None,
        date_column: str = "created_at",
        include_deleted: bool = False,
    ) -> Tuple[List[ModelType], int, int, int]:
        stmt = select(self.model)

        if not include_deleted:
            stmt = stmt.where(self._not_deleted())

        stmt = await self._build_filters(
            stmt, filters, search, search_columns, date_from, date_to, date_column,
        )

        if order_by and hasattr(self.model, order_by):
            order_col = getattr(self.model, order_by)
            stmt = stmt.order_by(desc(order_col) if order_desc else asc(order_col))
        else:
            stmt = stmt.order_by(desc(self.model.created_at))

        return await self._paginate_query(stmt, page, page_size)

    async def list_all(
        self,
        filters: Optional[Dict[str, Any]] = None,
        order_by: Optional[str] = None,
        order_desc: bool = True,
        limit: int = 100,
    ) -> List[ModelType]:
        stmt = select(self.model).where(self._not_deleted())

        if filters:
            for key, value in filters.items():
                if hasattr(self.model, key):
                    stmt = stmt.where(getattr(self.model, key) == value)

        if order_by and hasattr(self.model, order_by):
            order_col = getattr(self.model, order_by)
            stmt = stmt.order_by(desc(order_col) if order_desc else asc(order_col))
        else:
            stmt = stmt.order_by(desc(self.model.created_at))

        stmt = stmt.limit(limit)
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def update(self, id: uuid.UUID, **kwargs) -> Optional[ModelType]:
        instance = await self.get(id)
        if not instance:
            return None
        for key, value in kwargs.items():
            if hasattr(instance, key) and value is not None:
                setattr(instance, key, value)
        await self.db.flush()
        await self.db.refresh(instance)
        return instance

    async def bulk_update(self, ids: List[uuid.UUID], **kwargs) -> int:
        stmt = (
            update(self.model)
            .where(self.model.id.in_(ids))
            .values(**kwargs)
        )
        result = await self.db.execute(stmt)
        await self.db.flush()
        return result.rowcount

    async def delete(self, id: uuid.UUID, soft: bool = True, deleted_by: Optional[uuid.UUID] = None) -> bool:
        instance = await self.get(id)
        if not instance:
            return False
        if soft and hasattr(instance, "is_deleted"):
            instance.is_deleted = True
            instance.deleted_at = datetime.now(timezone.utc)
            if deleted_by and hasattr(instance, "deleted_by"):
                instance.deleted_by = deleted_by
        else:
            await self.db.delete(instance)
        await self.db.flush()
        return True

    async def hard_delete(self, id: uuid.UUID) -> bool:
        return await self.delete(id, soft=False)

    async def restore(self, id: uuid.UUID) -> Optional[ModelType]:
        stmt = select(self.model).where(
            self.model.id == id,
            self.model.is_deleted == True,
        )
        result = await self.db.execute(stmt)
        instance = result.scalar_one_or_none()
        if instance:
            instance.is_deleted = False
            instance.deleted_at = None
            instance.deleted_by = None
            await self.db.flush()
            await self.db.refresh(instance)
        return instance

    async def count(
        self,
        filters: Optional[Dict[str, Any]] = None,
        include_deleted: bool = False,
    ) -> int:
        stmt = select(func.count(self.model.id))
        if not include_deleted:
            stmt = stmt.where(self._not_deleted())
        if filters:
            for key, value in filters.items():
                if hasattr(self.model, key):
                    stmt = stmt.where(getattr(self.model, key) == value)
        result = await self.db.execute(stmt)
        return result.scalar() or 0

    async def exists(self, filters: Dict[str, Any]) -> bool:
        stmt = select(self.model.id).where(
            and_(
                *[getattr(self.model, k) == v for k, v in filters.items()],
                self._not_deleted(),
            )
        ).limit(1)
        result = await self.db.execute(stmt)
        return result.first() is not None

    async def get_or_create(self, defaults: Optional[Dict] = None, **kwargs) -> Tuple[ModelType, bool]:
        instance = await self.get_by(kwargs)
        if instance:
            return instance, False
        instance = await self.create(**{**kwargs, **(defaults or {})})
        return instance, True

    async def update_or_create(self, defaults: Optional[Dict] = None, **kwargs) -> Tuple[ModelType, bool]:
        instance = await self.get_by(kwargs)
        if instance:
            for key, value in (defaults or {}).items():
                setattr(instance, key, value)
            await self.db.flush()
            await self.db.refresh(instance)
            return instance, False
        instance = await self.create(**{**kwargs, **(defaults or {})})
        return instance, True

    async def increment(self, id: uuid.UUID, field: str, amount: int = 1) -> Optional[ModelType]:
        instance = await self.get(id)
        if instance and hasattr(instance, field):
            current = getattr(instance, field, 0) or 0
            setattr(instance, field, current + amount)
            await self.db.flush()
            await self.db.refresh(instance)
        return instance

    async def aggregate(
        self,
        aggregate_func: str,
        column: str,
        filters: Optional[Dict] = None,
        group_by: Optional[str] = None,
    ) -> Any:
        func_map = {
            "count": func.count,
            "sum": func.sum,
            "avg": func.avg,
            "min": func.min,
            "max": func.max,
        }
        if aggregate_func not in func_map:
            raise ValueError(f"Unsupported aggregate: {aggregate_func}")
        if not hasattr(self.model, column):
            raise ValueError(f"Column {column} not found on {self.model.__name__}")

        agg_expr = func_map[aggregate_func](getattr(self.model, column))
        stmt = select(agg_expr).where(self._not_deleted())

        if filters:
            for key, value in filters.items():
                if hasattr(self.model, key):
                    stmt = stmt.where(getattr(self.model, key) == value)

        if group_by and hasattr(self.model, group_by):
            stmt = select(getattr(self.model, group_by), agg_expr).where(
                self._not_deleted()
            ).group_by(getattr(self.model, group_by))

        result = await self.db.execute(stmt)
        return result.scalar()

    async def raw_query(self, sql: str, params: Optional[Dict] = None) -> List[Any]:
        result = await self.db.execute(text(sql), params or {})
        return list(result.all())

    def _not_deleted(self):
        if hasattr(self.model, "is_deleted"):
            return self.model.is_deleted == False
        return expression.true()
