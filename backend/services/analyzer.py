from datetime import datetime, timedelta
import re

def calculate_detailed_analysis(parsed_data: dict) -> dict:
    """
    Выполняет глубокий анализ кредитной истории согласно правилам из TEXT.md
    """
    now = datetime.now()
    
    # --- 1. РАСЧЕТ ДОЛГОВОЙ НАГРУЗКИ (PTI/PDN) ---
    total_load = 0.0
    active_credits_info = []
    
    for credit in parsed_data.get("credit_details", []):
        if credit.get("status") != "Открыт": continue
        
        c_type = credit.get("type", "")
        amount = credit.get("amount", 0.0)
        debt = credit.get("debt", 0.0)
        payment = credit.get("payment", 0.0)
        bank_load = payment
        
        if "карта" in c_type.lower():
            if debt > 0:
                # 10% от задолженности + платеж
                bank_load = (debt * 0.10) + payment
            else:
                # 5% от лимита (amount)
                bank_load = (amount * 0.05)
        
        total_load += bank_load
        active_credits_info.append({
            **credit,
            "calculated_load": round(bank_load, 2)
        })

    # --- 2. АНАЛИЗ ЗАКРЫТЫХ КРЕДИТОВ ---
    closed_credits = [c for c in parsed_data.get("credit_details", []) if c.get("status") == "Закрыт"]

    # --- 3. АНАЛИЗ СТОП-ФАКТОРОВ ---
    stop_factors = []
    
    # СТОП-ФАКТОР 4: МФО
    if parsed_data.get("mfo_found", False):
        stop_factors.append("Наличие МФО (микрозаймов)")

    # Анализ просрочек
    overdues_6m_sum = 0.0
    overdues_6m_days = 0
    overdue_60d_1y = False
    overdue_30d_6m = False
    
    overdues_history = parsed_data.get("overdues_history", [])
    six_months_ago = now - timedelta(days=180)
    one_year_ago = now - timedelta(days=365)
    
    overdue_dynamics = []
    
    for ov in overdues_history:
        try:
            ov_date = datetime.strptime(ov["date"], "%d.%m.%Y")
        except: continue
        
        days = ov["days"]
        amount = ov["amount"]
        
        # Округление дней согласно TEXT.md
        rounded_days = days
        if 1 <= days <= 5: rounded_days = 5
        elif 5 < days <= 30: rounded_days = 30
        
        if days > 0:
            overdue_dynamics.append(f"{ov['date']}: {rounded_days} дн.")

        if ov_date >= six_months_ago:
            overdues_6m_sum += amount
            overdues_6m_days += rounded_days
            
        if ov_date >= one_year_ago:
            if days > 60:
                overdue_60d_1y = True

    if overdues_6m_sum > 180000:
        stop_factors.append(f"Сумма просрочек > 180к за 6 мес ({int(overdues_6m_sum)} руб.)")
    
    if overdues_6m_days >= 30:
        stop_factors.append(f"Суммарная длительность просрочек >= 30 дней за 6 мес ({overdues_6m_days} дн.)")
        overdue_30d_6m = True
        
    if overdue_60d_1y:
        stop_factors.append("Единоразовая просрочка > 60 дней за последний год")

    # --- 4. РАСЧЕТ СКОРИНГА ---
    base_scores = parsed_data.get("credit_scores_all", [600])
    avg_score = sum(base_scores) / len(base_scores) if base_scores else 600
    
    inquiries = parsed_data.get("inquiries", [])
    inquiry_dates = []
    for d in inquiries:
        try:
            inquiry_dates.append(datetime.strptime(d, "%d.%m.%Y"))
        except: continue
    
    # Корректировка за запросы
    inquiry_modifier = 0
    two_months_ago = now - timedelta(days=60)
    
    # Штраф за недавние подачи
    recent_inquiries_count = len([d for d in inquiry_dates if d >= two_months_ago])
    inquiry_modifier -= (recent_inquiries_count * 5)
    
    # Бонус за тишину
    months_silent = 0
    if inquiry_dates:
        last_inquiry = max(inquiry_dates)
        months_silent = (now - last_inquiry).days // 30
        if months_silent >= 6:
            periods_of_6m = months_silent // 6
            inquiry_modifier += (periods_of_6m * 20)
    else:
        # Если запросов вообще не было
        months_silent = 12
        inquiry_modifier += 40

    final_score = avg_score + inquiry_modifier
    
    # Определение шанса
    chance = "Высокий"
    if final_score < 650: chance = "Кредитование недоступно"
    elif 650 <= final_score < 750: chance = "Низкий"
    elif 750 <= final_score < 850: chance = "Средний"
    
    if stop_factors:
        chance = "Кредитование недоступно"

    return {
        "avg_score": round(avg_score),
        "final_score": round(final_score),
        "inquiry_modifier": inquiry_modifier,
        "recent_inquiries_count": recent_inquiries_count,
        "months_silent": months_silent,
        "total_load": round(total_load),
        "active_credits_info": active_credits_info,
        "closed_credits": closed_credits,
        "stop_factors": stop_factors,
        "overdue_details": {
            "sum_6m": overdues_6m_sum,
            "days_6m": overdues_6m_days,
            "has_60d_1y": overdue_60d_1y,
            "has_30d_6m": overdue_30d_6m,
            "dynamics": overdue_dynamics[:5]
        },
        "chance": chance,
        "is_approved": len(stop_factors) == 0 and final_score >= 650
    }
