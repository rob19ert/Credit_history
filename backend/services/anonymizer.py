import re
from presidio_analyzer import AnalyzerEngine, RecognizerRegistry, PatternRecognizer, Pattern
from presidio_analyzer.nlp_engine import NlpEngineProvider
from presidio_anonymizer import AnonymizerEngine

# 1. Настройка NLP движка для поддержки русского языка
configuration = {
    "nlp_engine_name": "spacy",
    "models": [{"lang_code": "ru", "model_name": "ru_core_news_sm"}],
}
provider = NlpEngineProvider(nlp_configuration=configuration)
nlp_engine = provider.create_engine()

# 2. Инициализация реестра распознавателей
registry = RecognizerRegistry()
registry.load_predefined_recognizers(nlp_engine=nlp_engine)

# 3. Кастомные распознаватели (Российские форматы)
# Паспорт РФ (например: 12 34 567890, 1234 567890)
passport_pattern = Pattern(name="ru_passport", regex=r"\b\d{2}\s?\d{2}\s?\d{6}\b", score=0.9)
passport_recognizer = PatternRecognizer(supported_entity="RU_PASSPORT", patterns=[passport_pattern], supported_language="ru")
registry.add_recognizer(passport_recognizer)

# СНИЛС (например: 123-456-789 01)
snils_pattern = Pattern(name="ru_snils", regex=r"\b\d{3}-\d{3}-\d{3}\s\d{2}\b", score=0.9)
snils_recognizer = PatternRecognizer(supported_entity="RU_SNILS", patterns=[snils_pattern], supported_language="ru")
registry.add_recognizer(snils_recognizer)

# ИНН (10 или 12 цифр)
inn_pattern = Pattern(name="ru_inn", regex=r"\b\d{10}\b|\b\d{12}\b", score=0.5)
inn_recognizer = PatternRecognizer(supported_entity="RU_INN", patterns=[inn_pattern], supported_language="ru")
registry.add_recognizer(inn_recognizer)

# 4. Создание движков
analyzer = AnalyzerEngine(nlp_engine=nlp_engine, registry=registry, supported_languages=["ru"])
anonymizer = AnonymizerEngine()

def clean_doubled_chars(text: str) -> str:
    """
    Убирает дублирование символов, которое часто возникает при парсинге PDF 
    (например, 'ММААТТГГИИРРИИЕЕВВАА' -> 'МАТГИРИЕВА').
    Применяется точечно к словам, где дублируются ВСЕ буквы.
    """
    cleaned_words = []
    for word in text.split(" "):
        # Если слово длиннее 3 символов и состоит из пар одинаковых букв
        if len(word) > 3 and all(word[i] == word[i+1] for i in range(0, len(word)-1, 2)):
            cleaned_words.append(word[::2])
        else:
            cleaned_words.append(word)
    return " ".join(cleaned_words)

def anonymize_text(text: str) -> str:
    """
    Анализирует текст на наличие PII (персональных данных) и заменяет их на плейсхолдеры.
    Длинные тексты разбиваются на части, чтобы избежать ошибки spaCy [E088].
    """
    # Шаг 1: Предочистка (убираем дублирование из PDF)
    text = clean_doubled_chars(text)

    # Шаг 2: Анализ текста и Анонимизация по частям
    entities = ["PERSON", "PHONE_NUMBER", "EMAIL_ADDRESS", "RU_PASSPORT", "RU_SNILS", "RU_INN", "DATE_TIME"]
    
    chunk_size = 500000 # Лимит spaCy = 1,000,000. Берем с запасом
    anonymized_chunks = []
    
    for i in range(0, len(text), chunk_size):
        chunk = text[i:i+chunk_size]
        
        # Если чанк обрезал слово посередине, это не критично для общих метрик,
        # но стараемся анонимизировать то, что есть
        try:
            results = analyzer.analyze(text=chunk, entities=entities, language="ru")
            anonymized_result = anonymizer.anonymize(text=chunk, analyzer_results=results)
            anonymized_chunks.append(anonymized_result.text)
        except Exception as e:
            # Fallback: если анализатор упал на чанке, оставляем как есть,
            # но в продакшене лучше заменять на плейсхолдер или логировать
            print(f"Ошибка анонимизации чанка: {e}")
            anonymized_chunks.append(chunk)
            
    return "".join(anonymized_chunks)
