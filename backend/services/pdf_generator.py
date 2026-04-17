import os
import io
import matplotlib.pyplot as plt
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from reportlab.lib.utils import ImageReader
from reportlab.lib import colors
import textwrap

def create_summary_pdf(parsed_data: dict, scoring_result: dict, llm_advice: str, output_path: str, analyzer_result: dict = None):
    # Регистрируем шрифты
    font_path = r"C:\Windows\Fonts\arial.ttf"
    font_bold_path = r"C:\Windows\Fonts\arialbd.ttf"
    font_name = 'Helvetica'
    font_bold = 'Helvetica-Bold'
    
    if os.path.exists(font_path) and os.path.exists(font_bold_path):
        pdfmetrics.registerFont(TTFont('Arial', font_path))
        pdfmetrics.registerFont(TTFont('Arial-Bold', font_bold_path))
        font_name = 'Arial'
        font_bold = 'Arial-Bold'

    c = canvas.Canvas(output_path, pagesize=A4)
    width, height = A4
    y = height - 50

    # --- ЗАГОЛОВОК ---
    c.setFont(font_bold, 18)
    c.drawString(50, y, "ЕДИНЫЙ КРЕДИТНЫЙ ДАШБОРД ЗАЕМЩИКА")
    y -= 30

    # --- РЕЗУЛЬТАТ АНДЕРРАЙТИНГА ---
    decision = (analyzer_result.get('chance') if analyzer_result else scoring_result.get('decision')) or "Нет данных"
    final_score = (analyzer_result.get('final_score') if analyzer_result else parsed_data.get('credit_score')) or 0
    
    c.setStrokeColor(colors.lightgrey)
    c.roundRect(45, y-60, width-90, 70, 10, stroke=1, fill=0)
    
    c.setFont(font_bold, 16)
    if "недоступно" in decision.lower() or "ОТКАЗАТЬ" in decision:
        c.setFillColor(colors.red)
    elif "Средний" in decision or "Низкий" in decision:
        c.setFillColor(colors.orange)
    else:
        c.setFillColor(colors.green)
    
    c.drawString(60, y-25, f"ШАНС: {decision.upper()}")
    
    c.setFillColor(colors.black)
    c.setFont(font_name, 12)
    c.drawString(60, y-45, f"Финальный балл: {final_score} (Средний балл: {analyzer_result.get('avg_score', 0)})")
    y -= 80

    # --- СТОП-ФАКТОРЫ ---
    stop_factors = analyzer_result.get('stop_factors', []) if analyzer_result else []
    if stop_factors:
        c.setFont(font_bold, 12)
        c.setFillColor(colors.red)
        c.drawString(50, y, "КРИТИЧЕСКИЕ СТОП-ФАКТОРЫ:")
        y -= 15
        c.setFont(font_name, 10)
        for sf in stop_factors:
            c.drawString(60, y, f"• {sf}")
            y -= 12
        c.setFillColor(colors.black)
        y -= 10

    # --- ТАБЛИЦА КРЕДИТОВ ---
    c.setFont(font_bold, 14)
    c.drawString(50, y, "Активные кредиты и нагрузка")
    y -= 20
    
    # Заголовки таблицы
    c.setFont(font_bold, 9)
    c.drawString(50, y, "Кредитор")
    c.drawString(180, y, "Тип")
    c.drawString(280, y, "Платеж (факт)")
    c.drawString(380, y, "Нагрузка (расчет)")
    y -= 5
    c.line(50, y, width-50, y)
    y -= 15
    
    c.setFont(font_name, 9)
    credits_info = analyzer_result.get('active_credits_info', []) if analyzer_result else []
    for cred in credits_info:
        if y < 100: # Новая страница
            c.showPage()
            y = height - 50
            c.setFont(font_name, 9)
            
        c.drawString(50, y, textwrap.shorten(cred['bank'], width=25))
        c.drawString(180, y, cred['type'])
        c.drawRightString(350, y, f"{cred['payment']:,.0f} р.")
        c.drawRightString(460, y, f"{cred['calculated_load']:,.0f} р.")
        y -= 14
    
    c.setFont(font_bold, 10)
    c.drawString(50, y-5, f"ИТОГО ТЕКУЩАЯ НАГРУЗКА: {analyzer_result.get('total_load', 0):,.0f} руб./мес.")
    y -= 40

    # --- АНАЛИЗ ПРОСРОЧЕК И ЗАПРОСОВ ---
    if analyzer_result:
        c.setFont(font_bold, 14)
        c.drawString(50, y, "Анализ просрочек и запросов")
        y -= 20
        c.setFont(font_name, 10)
        ov = analyzer_result.get('overdue_details', {})
        c.drawString(60, y, f"Сумма просрочек за 6 мес: {ov.get('sum_6m', 0):,.0f} руб.")
        y -= 14
        c.drawString(60, y, f"Длительность просрочек за 6 мес: {ov.get('days_6m', 0)} дн.")
        y -= 14
        c.drawString(60, y, f"Период без запросов: {analyzer_result.get('months_silent', 0)} мес. (Бонус: +{(analyzer_result.get('months_silent', 0) // 6) * 20} б.)")
        y -= 14
        c.drawString(60, y, f"Запросы за 2 месяца: {analyzer_result.get('recent_inquiries_count', 0)} шт. (Штраф: -{analyzer_result.get('recent_inquiries_count', 0) * 5} б.)")
        y -= 30

    # --- ЭКСПЕРТНОЕ РЕЗЮМЕ ---
    c.setFont(font_bold, 14)
    c.drawString(50, y, "Экспертное заключение (Ollama AI)")
    y -= 20
    c.setFont(font_name, 10)
    for paragraph in llm_advice.split('\n'):
        if not paragraph.strip(): continue
        lines = textwrap.wrap(paragraph, width=95)
        for line in lines:
            if y < 50:
                c.showPage()
                y = height - 50
                c.setFont(font_name, 10)
            c.drawString(50, y, line)
            y -= 14
        y -= 5

    c.save()
    return output_path
