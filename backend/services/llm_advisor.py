import httpx
import json

OLLAMA_URL = "http://localhost:11434/api/generate"
OLLAMA_MODEL = "llama3" 

async def generate_recommendations_stream(parsed_data: dict, scoring_result: dict, analyzer_result: dict = None):
    """
    Асинхронный генератор для потоковой передачи ответа от Ollama.
    Использует данные анализа для формирования дашборда по шаблону из TEXT.md.
    """
    
    # Подготовка данных для промпта
    stop_factors_text = "\n".join([f"- {sf}" for sf in (analyzer_result.get('stop_factors') or [])]) if analyzer_result else "Нет"
    if not stop_factors_text: stop_factors_text = "Нет"
    
    # Списки кредитов
    active_credits_table = ""
    for c in (analyzer_result.get("active_credits_info", []) if analyzer_result else []):
        active_credits_table += f"| {c['bank']} | {c['type']} | {c['start_date']} | {c['end_date']} | {c['payment']} руб. | {c['calculated_load']} руб. |\n"

    closed_credits_list = ""
    for c in (analyzer_result.get("closed_credits", []) if analyzer_result else []):
        closed_credits_list += f"* {c['bank']} — {c['amount']} руб. — {c['status']}\n"
    if not closed_credits_list: closed_credits_list = "Нет закрытых кредитов"

    inquiries_count = analyzer_result.get('recent_inquiries_count', 0) if analyzer_result else 0
    inquiry_penalty = inquiries_count * -5
    months_silent = analyzer_result.get('months_silent', 0) if analyzer_result else 0
    silence_bonus = (months_silent // 6) * 20

    overdue_details = analyzer_result.get('overdue_details', {}) if analyzer_result else {}
    ov_dynamics = ", ".join(overdue_details.get('dynamics', [])) if overdue_details.get('dynamics') else "Просрочек не обнаружено"

    prompt = f"""
Ты — старший риск-аналитик. Твоя задача — написать КРАТКУЮ ВЫЖИМКУ (РЕЗЮМЕ) по клиенту на основе предоставленных данных.
Не рисуй таблицы и заголовки, напиши только 3-4 предложения глубокого анализа.
ОТВЕЧАЙ СТРОГО НА РУССКОМ ЯЗЫКЕ!

### ДАННЫЕ ДЛЯ АНАЛИЗА:
- Итоговый балл: {analyzer_result.get('final_score', '...')}
- Шанс одобрения: {analyzer_result.get('chance', '...')}
- Текущая нагрузка: {analyzer_result.get('total_load', '...')} руб.
- Стоп-факторы: {", ".join(analyzer_result.get('stop_factors', [])) if analyzer_result.get('stop_factors') else 'Нет'}
- Просрочки: {ov_dynamics}
- МФО: {'Обнаружены' if parsed_data.get('mfo_found') else 'Нет'}

### ТРЕБОВАНИЕ:
Напиши 3-4 предложения на русском языке. Дай рекомендацию, можно ли кредитовать клиента, укажи его главные плюсы и критические минусы.
"""


    payload = {
        "model": OLLAMA_MODEL,
        "prompt": prompt,
        "stream": True
    }

    try:
        async with httpx.AsyncClient() as client:
            async with client.stream("POST", OLLAMA_URL, json=payload, timeout=None) as response:
                async for line in response.aiter_lines():
                    if line:
                        try:
                            chunk = json.loads(line)
                            if "response" in chunk:
                                yield chunk["response"]
                            if chunk.get("done"):
                                break
                        except json.JSONDecodeError:
                            continue
    except Exception as e:
        yield f"Ошибка связи с ИИ: {str(e)}"
