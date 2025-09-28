# PDF Generator для чеков

## Установка

1. Создайте виртуальное окружение:
```bash
python -m venv venv
```

2. Активируйте его:
- Windows: `venv\Scripts\activate`
- macOS/Linux: `source venv/bin/activate`

3. Установите зависимости:
```bash
pip install -r requirements.txt
```

## Запуск

```bash
python pdf_generator.py
```

## Структура проекта

- `data/` - CSV и JSON файлы с данными
- `templates/` - HTML-шаблоны для PDF
- `output/` - Сгенерированные PDF файлы

## Формат данных

### CSV
Должен содержать колонку `invoice_id` и другие поля для подстановки в шаблон.

### JSON
Массив объектов с полем `invoice_id` и другими данными.

## HTML-шаблоны

Используйте синтаксис `{field_name}` для подстановки данных из файлов.