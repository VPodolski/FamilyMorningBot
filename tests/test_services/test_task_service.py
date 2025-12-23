import pytest
from datetime import datetime, timedelta
from unittest.mock import AsyncMock, MagicMock
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.task_service import TaskService
from app.models.task import Task


class TestTaskService:
    @pytest.mark.asyncio
    async def test_get_today_tasks(self):
        """Тест получения задач на сегодня"""
        # Подготовка моков
        session = AsyncMock(spec=AsyncSession)
        service = TaskService()
        
        # Создаем тестовые задачи
        today = datetime.now().date()
        current_datetime = datetime.now()
        tomorrow = current_datetime + timedelta(days=1)
        
        mock_tasks = [
            Task(
                id=1,
                chat_id="test_chat",
                title="Задача на сегодня",
                description="Описание задачи",
                dt_start=current_datetime,
                dt_end=None,
                all_day=False
            ),
            Task(
                id=2,
                chat_id="test_chat",
                title="Задача на завтра",
                description="Описание задачи",
                dt_start=tomorrow,
                dt_end=None,
                all_day=False
            )
        ]
        
        # Мокаем возвращаемое значение метода get_today_tasks
        service.task_repo.get_today_tasks = AsyncMock(return_value=[mock_tasks[0]])  # Только задача на сегодня
        
        # Вызов тестируемого метода
        result = await service.get_today_tasks(session, "test_chat", current_datetime)
        
        # Проверка результата
        assert len(result) == 1
        assert result[0].title == "Задача на сегодня"
        assert result[0].id == 1

    @pytest.mark.asyncio
    async def test_get_today_tasks_empty_result(self):
        """Тест получения задач на сегодня, когда нет задач"""
        # Подготовка моков
        session = AsyncMock(spec=AsyncSession)
        service = TaskService()
        
        # Мокаем возвращаемое значение метода get_today_tasks
        service.task_repo.get_today_tasks = AsyncMock(return_value=[])
        
        # Вызов тестируемого метода
        result = await service.get_today_tasks(session, "test_chat", datetime.now())
        
        # Проверка результата
        assert len(result) == 0

    @pytest.mark.asyncio
    async def test_get_today_tasks_multiple_tasks(self):
        """Тест получения нескольких задач на сегодня"""
        # Подготовка моков
        session = AsyncMock(spec=AsyncSession)
        service = TaskService()
        
        # Создаем несколько задач на сегодня
        current_datetime = datetime.now()
        today_date = current_datetime.date()
        
        mock_tasks = [
            Task(
                id=1,
                chat_id="test_chat",
                title="Первая задача",
                description="Описание первой задачи",
                dt_start=current_datetime.replace(hour=10, minute=0),
                dt_end=None,
                all_day=False
            ),
            Task(
                id=2,
                chat_id="test_chat",
                title="Вторая задача",
                description="Описание второй задачи",
                dt_start=current_datetime.replace(hour=15, minute=30),
                dt_end=None,
                all_day=False
            ),
            Task(
                id=3,
                chat_id="test_chat",
                title="Задача на завтра",
                description="Описание задачи",
                dt_start=current_datetime.replace(day=today_date.day + 1),
                dt_end=None,
                all_day=False
            )
        ]
        
        # Мокаем возвращаемое значение метода get_today_tasks
        service.task_repo.get_today_tasks = AsyncMock(return_value=mock_tasks[:2])  # Только задачи на сегодня
        
        # Вызов тестируемого метода
        result = await service.get_today_tasks(session, "test_chat", current_datetime)
        
        # Проверка результата
        assert len(result) == 2
        assert result[0].id == 1
        assert result[1].id == 2
        assert all(task.dt_start.date() == today_date for task in result)