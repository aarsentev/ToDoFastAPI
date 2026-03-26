from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import asc, desc, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.users import current_active_user
from app.database import get_async_session
from app.models.task import Task
from app.models.user import User
from app.schemas.task import TaskCreate, TaskRead, TaskUpdate

router = APIRouter(prefix="/tasks", tags=["Tasks"])

SORT_COLUMNS = {
    "title": Task.title,
    "status": Task.status,
    "created_at": Task.created_at,
    "priority": Task.priority,
}


@router.get("/search", response_model=list[TaskRead])
async def search_tasks(
    q: str = Query(..., min_length=1, description="Поисковый запрос"),
    session: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(current_active_user),
):
    """Поиск по заголовку или описанию задачи."""
    query = (
        select(Task)
        .where(Task.owner_id == current_user.id)
        .where(or_(Task.title.icontains(q), Task.description.icontains(q)))
    )
    result = await session.execute(query)
    return result.scalars().all()


@router.get("/top", response_model=list[TaskRead])
async def get_top_tasks(
    n: int = Query(default=5, ge=1, description="Количество задач"),
    session: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(current_active_user),
):
    """Топ-N задач по приоритету (от наиболее приоритетных)."""
    query = (
        select(Task)
        .where(Task.owner_id == current_user.id)
        .order_by(desc(Task.priority))
        .limit(n)
    )
    result = await session.execute(query)
    return result.scalars().all()


@router.get("/", response_model=list[TaskRead])
async def get_tasks(
    sort_by: Literal["title", "status", "created_at", "priority"] = Query(
        default="created_at", description="Поле сортировки"
    ),
    order: Literal["asc", "desc"] = Query(default="asc", description="Направление"),
    session: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(current_active_user),
):
    """Список задач пользователя с сортировкой."""
    column = SORT_COLUMNS[sort_by]
    direction = asc(column) if order == "asc" else desc(column)
    query = select(Task).where(Task.owner_id == current_user.id).order_by(direction)
    result = await session.execute(query)
    return result.scalars().all()


@router.post("/", response_model=TaskRead, status_code=status.HTTP_201_CREATED)
async def create_task(
    task_data: TaskCreate,
    session: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(current_active_user),
):
    """Добавить новую задачу"""
    task = Task(**task_data.model_dump(), owner_id=current_user.id)
    session.add(task)
    await session.commit()
    await session.refresh(task)
    return task


async def get_own_task(
    task_id: int,
    session: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(current_active_user),
) -> Task:
    result = await session.execute(
        select(Task).where(Task.id == task_id, Task.owner_id == current_user.id)
    )
    task = result.scalar_one_or_none()
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return task


@router.get("/{task_id}", response_model=TaskRead)
async def get_task(task: Task = Depends(get_own_task)):
    """Получить задачу по ID"""
    return task


@router.patch("/{task_id}", response_model=TaskRead)
async def update_task(
    task_data: TaskUpdate,
    task: Task = Depends(get_own_task),
    session: AsyncSession = Depends(get_async_session),
):
    """Обновить задачу"""
    for field, value in task_data.model_dump(exclude_unset=True).items():
        setattr(task, field, value)
    await session.commit()
    await session.refresh(task)
    return task


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(
    task: Task = Depends(get_own_task),
    session: AsyncSession = Depends(get_async_session),
):
    """Удалить задачу"""
    await session.delete(task)
    await session.commit()
