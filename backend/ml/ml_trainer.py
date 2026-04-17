import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
import joblib
import os

def generate_synthetic_data(n_samples=2000):
    """
    Генерирует синтетический датасет для обучения скоринговой модели.
    """
    np.random.seed(42)
    
    # Характеристики
    credit_score = np.random.randint(300, 850, n_samples)
    total_credit_amount = np.random.uniform(50000, 5000000, n_samples)
    total_debt = total_credit_amount * np.random.uniform(0.1, 0.9, n_samples)
    
    # Имитация просрочки: чем ниже скор, тем вероятнее просрочка
    overdue_prob = 1.0 - ((credit_score - 300) / 550.0)
    overdue_debt = np.where(np.random.rand(n_samples) < overdue_prob, 
                            total_debt * np.random.uniform(0.05, 0.5, n_samples), 
                            0.0)
    
    active_accounts = np.random.randint(1, 10, n_samples)
    
    # Целевая переменная: 1 - Дефолт (плохой заемщик), 0 - Норма (хороший)
    # Правила: скор < 500, или просрочка > 10% от долга -> высокий шанс дефолта
    target = np.zeros(n_samples, dtype=int)
    
    for i in range(n_samples):
        risk_points = 0
        if credit_score[i] < 600: risk_points += 2
        if overdue_debt[i] > 0: risk_points += 3
        if total_debt[i] / total_credit_amount[i] > 0.8: risk_points += 1
        if active_accounts[i] > 5: risk_points += 1
        
        # Если "штрафных баллов" >= 3, считаем это дефолтом
        if risk_points >= 3:
            target[i] = 1

    df = pd.DataFrame({
        'credit_score': credit_score,
        'debt_ratio': total_debt / total_credit_amount,
        'overdue_debt': overdue_debt,
        'active_accounts': active_accounts,
        'default': target
    })
    return df

def train_and_save_model():
    print("Генерация данных...")
    df = generate_synthetic_data()
    
    X = df.drop('default', axis=1)
    y = df['default']
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    print("Обучение модели RandomForest...")
    pipeline = Pipeline([
        ('scaler', StandardScaler()),
        ('classifier', RandomForestClassifier(n_estimators=100, max_depth=5, random_state=42))
    ])
    
    pipeline.fit(X_train, y_train)
    score = pipeline.score(X_test, y_test)
    print(f"Точность модели (Accuracy): {score:.2f}")
    
    # Сохраняем модель
    model_path = os.path.join(os.path.dirname(__file__), 'scoring_model.joblib')
    joblib.dump(pipeline, model_path)
    print(f"Модель сохранена в: {model_path}")

if __name__ == "__main__":
    train_and_save_model()
