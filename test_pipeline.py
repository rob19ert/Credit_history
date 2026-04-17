import sys
import os
import asyncio

# Добавляем путь к backend, чтобы импорты работали
sys.path.append(os.path.join(os.getcwd(), 'backend'))

from services.parser import parse_credit_data
from services.scorer import calculate_risk_score
from services.analyzer import calculate_detailed_analysis
from services.llm_advisor import generate_recommendations_stream

async def test_full_pipeline():
    print("--- ТЕСТ КРЕДИТНОГО АНАЛИЗАТОРА ---")
    
    # 1. Читаем тестовые данные (объединяем 3 отчета)
    report_files = [
        'reports/credistory_otchet.pdf.txt',
        'reports/nbki-report.pdf.txt',
        'reports/Skoring.pdf.txt'
    ]
    
    combined_text = ""
    for f in report_files:
        if os.path.exists(f):
            with open(f, 'r', encoding='utf-8') as file:
                combined_text += file.read() + "\n\n"
    
    if not combined_text:
        print("Ошибка: Тестовые файлы не найдены!")
        return

    print("Шаг 1: Парсинг...")
    parsed_data = parse_credit_data(combined_text)
    print(f"  Спарсено кредитов: {len(parsed_data['credit_details'])}")
    print(f"  Средний рейтинг: {parsed_data['credit_score']}")
    
    print("Шаг 2: Скоринг (ML)...")
    scoring_result = calculate_risk_score(parsed_data)
    print(f"  ML Решение: {scoring_result.get('decision')} ({scoring_result.get('default_probability_percent')}%)")

    print("Шаг 3: Детальный анализ (Бизнес-логика)...")
    analyzer_result = calculate_detailed_analysis(parsed_data)
    print(f"  Финальный шанс: {analyzer_result['chance']}")
    print(f"  Стоп-факторы: {analyzer_result['stop_factors']}")
    print(f"  Долговая нагрузка: {analyzer_result['total_load']} руб.")

    print("Шаг 4: Генерация дашборда (LLM)...")
    print("--- НАЧАЛО ВЫВОДА OLLAMA ---")
    async for chunk in generate_recommendations_stream(parsed_data, scoring_result, analyzer_result):
        print(chunk, end="", flush=True)
    print("\n--- КОНЕЦ ВЫВОДА ---")

if __name__ == "__main__":
    asyncio.run(test_full_pipeline())
