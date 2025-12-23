import pytest
from datetime import datetime, date
from unittest.mock import AsyncMock, MagicMock
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.menu_service import MenuService
from app.models.menu_item import MenuItem


class TestMenuService:
    @pytest.mark.asyncio
    async def test_get_menu_items_by_date(self):
        """Тест получения элементов меню по дате"""
        # Подготовка моков
        session = AsyncMock(spec=AsyncSession)
        service = MenuService()
        
        # Создаем тестовые элементы меню
        test_date = datetime(2023, 12, 25)
        mock_menu_items = [
            MenuItem(
                id=1,
                chat_id="test_chat",
                dish_id=1,
                date=test_date.date()
            ),
            MenuItem(
                id=2,
                chat_id="test_chat",
                dish_id=2,
                date=test_date.date()
            )
        ]
        
        # Мокаем возвращаемое значение метода get_by_date
        service.menu_repo.get_by_date = AsyncMock(return_value=mock_menu_items)
        
        # Вызов тестируемого метода
        result = await service.get_menu_items_by_date(session, "test_chat", test_date)
        
        # Проверка результата
        assert len(result) == 2
        assert result[0].dish_id == 1
        assert result[1].dish_id == 2
        assert result[0].date == test_date.date()

    @pytest.mark.asyncio
    async def test_get_menu_items_by_date_empty_result(self):
        """Тест получения элементов меню по дате, когда нет результатов"""
        # Подготовка моков
        session = AsyncMock(spec=AsyncSession)
        service = MenuService()
        
        # Мокаем возвращаемое значение метода get_by_date
        service.menu_repo.get_by_date = AsyncMock(return_value=[])
        
        # Вызов тестируемого метода
        result = await service.get_menu_items_by_date(session, "test_chat", datetime(2023, 12, 25))
        
        # Проверка результата
        assert len(result) == 0

    @pytest.mark.asyncio
    async def test_get_menu_items_by_date_different_dates(self):
        """Тест получения элементов меню по дате, когда есть элементы с разными датами"""
        # Подготовка моков
        session = AsyncMock(spec=AsyncSession)
        service = MenuService()
        
        # Создаем тестовые элементы меню с разными датами
        target_date = datetime(2023, 12, 25)
        other_date = datetime(2023, 12, 26)
        mock_menu_items = [
            MenuItem(
                id=1,
                chat_id="test_chat",
                dish_id=1,
                date=target_date.date() # Эта дата совпадает
            ),
            MenuItem(
                id=2,
                chat_id="test_chat",
                dish_id=2,
                date=other_date.date()  # Эта дата не совпадает
            )
        ]
        
        # Мокаем возвращаемое значение метода get_by_date
        service.menu_repo.get_by_date = AsyncMock(return_value=[mock_menu_items[0]])  # Только с целевой датой
        
        # Вызов тестируемого метода
        result = await service.get_menu_items_by_date(session, "test_chat", target_date)
        
        # Проверка результата
        assert len(result) == 1
        assert result[0].dish_id == 1
        assert result[0].date == target_date.date()