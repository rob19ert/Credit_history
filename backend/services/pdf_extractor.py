import pdfplumber
import pytesseract
from pdf2image import convert_from_path
import io
import os

def extract_text(file_path: str) -> str:
    """
    Извлекает текст из PDF-файла.
    Если текстовый слой отсутствует или текст слишком короткий, 
    запускается OCR для распознавания текста с картинок.
    """
    text = ""
    try:
        # 1. Пытаемся извлечь текстовый слой
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
    except Exception as e:
        print(f"Ошибка при чтении PDF через pdfplumber: {e}")

    # 2. Если текста почти нет, скорее всего это скан. Подключаем Tesseract OCR
    if len(text.strip()) < 50:
        print("Текст не найден. Запускаем OCR обработку...")
        text = ""
        try:
            # Конвертируем страницы PDF в изображения
            images = convert_from_path(file_path)
            for img in images:
                # Распознаем текст (указываем русский и английский)
                page_text = pytesseract.image_to_string(img, lang='rus+eng')
                text += page_text + "\n"
        except Exception as e:
            print(f"Ошибка OCR: {e}")

    return text.strip()
