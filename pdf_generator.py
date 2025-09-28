import os
import json
import csv
import pandas as pd
from pathlib import Path
import weasyprint
import subprocess
import platform

def get_data_files():
    """Получить список CSV и JSON файлов из директории /data"""
    data_dir = Path("data")
    if not data_dir.exists():
        data_dir.mkdir(exist_ok=True)
    
    files = []
    for ext in ['*.csv', '*.json']:
        files.extend(data_dir.glob(ext))
    return files

def get_templates():
    """Получить список HTML-шаблонов из директории /templates"""
    templates_dir = Path("templates")
    if not templates_dir.exists():
        templates_dir.mkdir(exist_ok=True)
    
    return list(templates_dir.glob("*.html"))

def read_data_file(file_path):
    """Читать данные из CSV или JSON файла"""
    if file_path.suffix.lower() == '.csv':
        return pd.read_csv(file_path).to_dict('records')
    elif file_path.suffix.lower() == '.json':
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            return data if isinstance(data, list) else [data]

def get_invoice_ids(data):
    """Получить список invoice_id из данных"""
    invoice_ids = []
    for record in data:
        if 'invoice_id' in record:
            invoice_ids.append(record['invoice_id'])
    return list(set(invoice_ids))

def find_invoice_data(data, invoice_id):
    """Найти данные по конкретному invoice_id"""
    for record in data:
        if record.get('invoice_id') == invoice_id:
            return record
    return None

def generate_html(template_path, data):
    """Генерировать HTML из шаблона и данных"""
    with open(template_path, 'r', encoding='utf-8') as f:
        template = f.read()
    
    # Простая замена переменных в формате {variable}
    for key, value in data.items():
        template = template.replace(f'{{{key}}}', str(value))
    
    return template

def generate_pdf(html_content, output_path):
    """Генерировать PDF из HTML"""
    # CSS для поддержки кириллицы
    css = weasyprint.CSS(string='''
        @font-face {
            font-family: 'DejaVu Sans';
            src: url('https://fonts.googleapis.com/css2?family=Roboto:wght@300;400;700&display=swap');
        }
        body {
            font-family: 'DejaVu Sans', 'Roboto', Arial, sans-serif;
        }
    ''')
    
    html_doc = weasyprint.HTML(string=html_content)
    html_doc.write_pdf(output_path, stylesheets=[css])

def open_pdf(file_path):
    """Открыть PDF в системной программе"""
    system = platform.system()
    if system == "Windows":
        os.startfile(file_path)
    elif system == "Darwin":  # macOS
        subprocess.run(["open", file_path])
    else:  # Linux
        subprocess.run(["xdg-open", file_path])

def main():
    print("=== PDF Generator ===\n")
    
    # Создать необходимые директории
    Path("data").mkdir(exist_ok=True)
    Path("templates").mkdir(exist_ok=True)
    Path("output").mkdir(exist_ok=True)
    
    # Получить файлы данных
    data_files = get_data_files()
    if not data_files:
        print("Нет файлов данных в директории /data")
        return
    
    print("Доступные файлы с данными:")
    for i, file in enumerate(data_files, 1):
        print(f"{i}. {file.name}")
    
    # Выбор файла данных
    while True:
        try:
            choice = int(input(f"\nВыберите файл данных (1-{len(data_files)}): "))
            if 1 <= choice <= len(data_files):
                selected_data_file = data_files[choice - 1]
                break
        except ValueError:
            pass
        print("Неверный выбор!")
    
    # Получить шаблоны
    templates = get_templates()
    if not templates:
        print("Нет HTML-шаблонов в директории /templates")
        return
    
    print("\nДоступные шаблоны:")
    for i, template in enumerate(templates, 1):
        print(f"{i}. {template.name}")
    
    # Выбор шаблона
    while True:
        try:
            choice = int(input(f"\nВыберите шаблон (1-{len(templates)}): "))
            if 1 <= choice <= len(templates):
                selected_template = templates[choice - 1]
                break
        except ValueError:
            pass
        print("Неверный выбор!")
    
    # Читать данные
    try:
        data = read_data_file(selected_data_file)
    except Exception as e:
        print(f"Ошибка чтения файла: {e}")
        return
    
    # Получить invoice_id
    invoice_ids = get_invoice_ids(data)
    if not invoice_ids:
        print("Не найдено invoice_id в данных")
        return
    
    print("\nДоступные чеки (invoice_id):")
    for i, invoice_id in enumerate(invoice_ids, 1):
        print(f"{i}. {invoice_id}")
    
    # Выбор invoice_id
    while True:
        try:
            choice = int(input(f"\nВыберите чек (1-{len(invoice_ids)}): "))
            if 1 <= choice <= len(invoice_ids):
                selected_invoice_id = invoice_ids[choice - 1]
                break
        except ValueError:
            pass
        print("Неверный выбор!")
    
    # Найти данные для выбранного invoice_id
    invoice_data = find_invoice_data(data, selected_invoice_id)
    if not invoice_data:
        print("Данные для выбранного invoice_id не найдены")
        return
    
    # Генерировать HTML
    try:
        html_content = generate_html(selected_template, invoice_data)
    except Exception as e:
        print(f"Ошибка генерации HTML: {e}")
        return
    
    # Генерировать PDF
    output_path = Path("output") / f"invoice_{selected_invoice_id}.pdf"
    try:
        generate_pdf(html_content, output_path)
        print(f"\nPDF сохранен: {output_path}")
        
        # Открыть PDF
        open_pdf(output_path)
        print("PDF открыт в системной программе")
        
    except Exception as e:
        print(f"Ошибка генерации PDF: {e}")

if __name__ == "__main__":
    main()