import pytest
from datetime import datetime
from app.utils.date_parser import parse_date


class TestDateParser:
    def test_parse_date_full_format(self):
        """Тест парсинга полной даты (ДД.ММ.ГГГГ)"""
        result = parse_date("25.12.2023")
        expected = datetime(2023, 12, 25)
        assert result == expected

    def test_parse_date_short_format(self):
        """Тест парсинга короткой даты (Д.ММ)"""
        result = parse_date("25.12")
        expected = datetime(datetime.now().year, 12, 25)
        assert result == expected

    def test_parse_date_with_single_digit_day_month(self):
        """Тест парсинга даты с одиночными цифрами дня и месяца"""
        result = parse_date("5.3.2024")
        expected = datetime(2024, 3, 5)
        assert result == expected

    def test_parse_date_invalid_format(self):
        """Тест парсинга даты с неправильным форматом"""
        result = parse_date("2023-12-25")
        assert result is None

    def test_parse_date_invalid_date(self):
        """Тест парсинга неправильной даты (например, 32 день месяца)"""
        result = parse_date("32.12.2023")
        assert result is None

    def test_parse_date_february_leap_year(self):
        """Тест парсинга 29 февраля в високосный год"""
        result = parse_date("29.02.2024")
        expected = datetime(2024, 2, 29)
        assert result == expected

    def test_parse_date_february_non_leap_year(self):
        """Тест парсинга 29 февраля в невисокосный год"""
        result = parse_date("29.02.2023")
        assert result is None