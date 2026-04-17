import os
import joblib
import pandas as pd

# Загрузка модели при инициализации сервиса
model_path = os.path.join(os.path.dirname(__file__), '..', 'ml', 'scoring_model.joblib')
try:
    model = joblib.load(model_path)
except FileNotFoundError:
    model = None
    print("ВНИМАНИЕ: Модель не найдена! Сначала запустите ml_trainer.py")

def calculate_risk_score(parsed_data: dict) -> dict:
    """
    Принимает спарсенные данные и возвращает результат скоринга:
    вероятность дефолта и решение (Одобрить / Отказать).
    """
    if model is None:
        return {"error": "Модель не загружена"}

    # Подготавливаем фичи (features), как при обучении
    # В модели: 'credit_score', 'debt_ratio', 'overdue_debt', 'active_accounts'
    
    total_credit = parsed_data.get("total_credit_amount", 0)
    total_debt = parsed_data.get("total_debt", 0)
    
    debt_ratio = 0.0
    if total_credit > 0:
        debt_ratio = total_debt / total_credit
        
    features = pd.DataFrame([{
        'credit_score': parsed_data.get("credit_score", 500) or 500, # fallback
        'debt_ratio': debt_ratio,
        'overdue_debt': parsed_data.get("overdue_debt", 0.0),
        'active_accounts': parsed_data.get("active_accounts", 1)
    }])

    # Предсказание: 0 - норм, 1 - дефолт
    # predict_proba возвращает вероятности [вероятность_0, вероятность_1]
    probabilities = model.predict_proba(features)[0]
    default_probability = float(probabilities[1]) * 100 # в процентах

    # Логика решения (бизнес-правила)
    if default_probability > 70:
        decision = "ОТКАЗАТЬ"
        risk_level = "Высокий"
    elif default_probability > 30:
        decision = "ОДОБРИТЬ С ОГРАНИЧЕНИЯМИ"
        risk_level = "Средний"
    else:
        decision = "ОДОБРИТЬ"
        risk_level = "Низкий"

    return {
        "default_probability_percent": round(default_probability, 2),
        "risk_level": risk_level,
        "decision": decision
    }
