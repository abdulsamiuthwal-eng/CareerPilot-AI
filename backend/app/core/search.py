from typing import List, Optional, Tuple

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql import Select

FTS_CONFIG = "english"


def to_tsvector(column: str, weight: str = "D") -> str:
    weights = {"A": 1.0, "B": 0.4, "C": 0.2, "D": 0.1}
    return f"setweight(to_tsvector('{FTS_CONFIG}', coalesce({column}, '')), '{weight}')"


def plainto_tsquery(query: str) -> str:
    return f"plainto_tsquery('{FTS_CONFIG}', :fts_query)"


def build_fts_query(
    search_terms: List[str],
    columns: List[Tuple[str, str]],
    query: Optional[str] = None,
) -> Tuple[str, dict]:
    if not query or not query.strip():
        return "", {}

    tsvector_parts = [to_tsvector(col, weight) for col, weight in columns]
    tsvector_expr = " || ".join(tsvector_parts)
    tsquery_expr = plainto_tsquery(query)

    fts_condition = f"{tsvector_expr} @@ {tsquery_expr}"

    rank_column = f"ts_rank({tsvector_expr}, {tsquery_expr}) AS rank"
    headline_columns = ", ".join([
        f"ts_headline('{FTS_CONFIG}', {col}, {tsquery_expr}, 'MaxWords=50, MinWords=20, StartSel=<mark>, StopSel=</mark>, HighlightAll=false') AS {col}_highlighted"
        for col, _ in columns[:2]
    ])

    return fts_condition, {"fts_query": query}


def add_fts_to_query(
    stmt: Select,
    query: Optional[str],
    columns: List[Tuple[str, str]],
) -> Tuple[Select, dict]:
    condition, params = build_fts_query([], columns, query)
    if condition:
        stmt = stmt.where(text(condition))
    return stmt, params


async def search_entities(
    db: AsyncSession,
    model,
    query: str,
    columns: List[Tuple[str, str]],
    limit: int = 20,
    offset: int = 0,
    additional_filters: Optional[List] = None,
) -> Tuple[List, int, dict]:
    from sqlalchemy import func as sa_func
    from sqlalchemy import select

    fts_condition, params = build_fts_query([], columns, query)

    base_stmt = select(model)
    count_stmt = select(sa_func.count(model.id))

    if fts_condition:
        base_stmt = base_stmt.where(text(fts_condition))
        count_stmt = count_stmt.where(text(fts_condition))

    if additional_filters:
        for filt in additional_filters:
            base_stmt = base_stmt.where(filt)
            count_stmt = count_stmt.where(filt)

    count_result = await db.execute(count_stmt)
    total = count_result.scalar() or 0

    if fts_condition:
        rank_expr = " || ".join([to_tsvector(col, weight) for col, weight in columns])
        base_stmt = base_stmt.order_by(text(f"ts_rank({rank_expr}, plainto_tsquery('{FTS_CONFIG}', :fts_query)) DESC"))

    base_stmt = base_stmt.limit(limit).offset(offset)

    result = await db.execute(base_stmt)
    items = result.scalars().all()

    meta = {
        "total": total,
        "query": query,
        "limit": limit,
        "offset": offset,
    }

    return list(items), total, meta


async def create_fts_indexes(db: AsyncSession):
    indexes = [
        """
        CREATE INDEX IF NOT EXISTS idx_resumes_fts
        ON resumes USING GIN (
            setweight(to_tsvector('english', coalesce(title, '')), 'A') ||
            setweight(to_tsvector('english', coalesce(raw_text, '')), 'B')
        )
        """,
        """
        CREATE INDEX IF NOT EXISTS idx_job_descriptions_fts
        ON job_descriptions USING GIN (
            setweight(to_tsvector('english', coalesce(role, '')), 'A') ||
            setweight(to_tsvector('english', coalesce(raw_text, '')), 'B')
        )
        """,
        """
        CREATE INDEX IF NOT EXISTS idx_skills_fts
        ON resume_skills USING GIN (to_tsvector('english', coalesce(name, '')))
        """,
        """
        CREATE INDEX IF NOT EXISTS idx_companies_fts
        ON resume_experiences USING GIN (to_tsvector('english', coalesce(company, '')))
        """,
        """
        CREATE INDEX IF NOT EXISTS idx_certificates_fts
        ON user_certificates USING GIN (
            setweight(to_tsvector('english', coalesce(name, '')), 'A') ||
            setweight(to_tsvector('english', coalesce(issuer, '')), 'B')
        )
        """,
        """
        CREATE INDEX IF NOT EXISTS idx_learning_roadmaps_fts
        ON learning_roadmaps USING GIN (
            setweight(to_tsvector('english', coalesce(title, '')), 'A') ||
            setweight(to_tsvector('english', coalesce(target_role, '')), 'B')
        )
        """,
    ]
    for idx_sql in indexes:
        try:
            await db.execute(text(idx_sql))
        except Exception as e:
            print(f"Index creation warning: {e}")
    await db.commit()
