import re
from datetime import datetime
import pandas as pd

class ReportParser:
    def __init__(self, text: str):
        self.text = text
        self.data = {
            "credit_scores": [],
            "credit_details": [],
            "inquiries": [],
            "overdues": [],
            "mfo_found": False,
            "total_debt_summary": 0.0,
            "total_credit_summary": 0.0,
            "monthly_payment_summary": 0.0
        }

    def parse(self) -> dict:
        self._extract_scores()
        self._extract_summaries()
        self._extract_credits()
        self._extract_inquiries()
        self._extract_overdues()
        self._check_mfo()
        return self.data

    def _extract_scores(self):
        scores = []
        
        # 1. НБКИ: "Скоринг бюро: 650"
        nbki_matches = re.findall(r"Скоринг\s+бюро[^0-9]*?(\d{3})", self.text, re.IGNORECASE)
        for m in nbki_matches:
            val = int(m)
            if 300 <= val <= 998: scores.append(val)
            
        # 2. Кредистория/ОКБ: "Индивидуальный рейтинг субъекта ... 794" 
        # Или "Ваш рейтинг лучше, чем у..." -> ищем число перед "от 1 до"
        okb_match = re.search(r"Ваш рейтинг[^0-9]*?(\d{3})\b", self.text, re.IGNORECASE)
        if okb_match:
            val = int(okb_match.group(1))
            if 300 <= val <= 998: scores.append(val)
            
        # Общий поиск, если ничего не нашли
        if not scores:
            general = re.findall(r"(?:индивидуальный рейтинг|рейтинг субъекта)[^0-9]*?(\d{3})\b", self.text, re.IGNORECASE)
            for m in general:
                val = int(m)
                if 300 <= val <= 998 and val not in [850, 999, 1000]:
                    scores.append(val)

        # Оставляем только уникальные валидные скоринги
        self.data["credit_scores"] = list(set(scores))

    def _extract_summaries(self):
        # Поиск сводных данных о задолженности (из шапки отчета)
        
        # Кредистория: Задолженности по обязательствам в рублях РФ \n 1 000 000
        # Или Скоринг бюро: срочный основной долг ... 0.00
        
        debt_match1 = re.search(r"Задолженности по обязательствам в рублях.*?\n.*?([\d\s\xa0]+\.?\d{0,2})", self.text, re.IGNORECASE)
        if debt_match1:
            self.data["total_debt_summary"] = self._clean_float(debt_match1.group(1))
            
        # Ищем среднемесячный платеж в сводке
        pay_match = re.search(r"среднемесячный плат[её]ж.*?([\d\s\xa0]+\.?\d{0,2})", self.text, re.IGNORECASE)
        if pay_match:
            self.data["monthly_payment_summary"] = self._clean_float(pay_match.group(1))

    def _extract_credits(self):
        # Более интеллектуальный поиск кредитов
        # НБКИ формат: "X. АО БАНК - Договор займа - Иной заем - действующий"
        
        blocks = re.split(r"\d+\.\s+[А-Яа-я\"«»A-Z]+\s+[\"«][^\"»]+[\"»].*?\-.*?(?:действующий|закрыт|активный)", self.text)
        
        # Альтернативный поиск по таблицам или строкам
        credit_pattern = r"(?:Банк|АО|ООО|ПАО|Источник|МКК|МФК)\s+[\"«]?([^\"»\n\d]{3,50})[\"»]?"
        
        # Найдем все упоминания сумм рядом с датами
        # Формат: DD.MM.YYYY ... 100000 RUB
        details = re.findall(r"(\d{2}\.\d{2}\.\d{4}).{1,150}?([\d\s\xa0]{3,}\.?\d{0,2})\s*(?:RUB|руб\.|₽)", self.text, re.DOTALL | re.IGNORECASE)
        
        seen_ids = set()
        for date_str, amount_str in details:
            amount = self._clean_float(amount_str)
            if amount < 1000: continue # Игнорируем мелочь
            
            # Контекст для поиска банка и типа
            idx = self.text.find(date_str)
            context = self.text[max(0, idx-300):min(len(self.text), idx+300)]
            
            bank_name = "Неизвестный кредитор"
            bank_match = re.search(credit_pattern, context, re.IGNORECASE)
            if bank_match:
                bank_name = bank_match.group(1).strip()
                
            credit_type = "Потребительский"
            c_low = context.lower()
            if "ипотек" in c_low: credit_type = "Ипотека"
            elif "авто" in c_low: credit_type = "Автокредит"
            elif "карт" in c_low: credit_type = "Кредитная карта"
            elif "микро" in c_low or "мфо" in c_low or "мкк" in c_low: credit_type = "МФО"

            # Ищем платеж
            payment_match = re.search(r"(?:Платеж|Ежемесячный|плат[её]ж)\s*[:\-]?\s*([\d\s\xa0]+\.?\d{2})", context, re.IGNORECASE)
            payment = self._clean_float(payment_match.group(1)) if payment_match else 0.0

            # Ищем долг
            debt_match = re.search(r"(?:Задолженность|Остаток|Основной долг)\s*[:\-]?\s*([\d\s\xa0]+\.?\d{2})", context, re.IGNORECASE)
            debt = self._clean_float(debt_match.group(1)) if debt_match else amount # Если долг не найден, предполагаем весь лимит (для карт)

            status = "Открыт"
            # Активные кредитки могут иметь долг 0.00, поэтому не закрываем их только по нулевому долгу
            if "закрыт" in c_low or "прекращен" in c_low or "выплачен" in c_low:
                status = "Закрыт"
                debt = 0.0


            end_date_match = re.search(r"(?:прекращения|закрытия|окончания)\s*[:\-]?\s*(\d{2}\.\d{2}\.\d{4})", context, re.IGNORECASE)
            end_date = end_date_match.group(1) if end_date_match else "Не указана"

            credit_id = f"{bank_name}_{amount}_{date_str}"
            if credit_id in seen_ids: continue
            seen_ids.add(credit_id)

            self.data["credit_details"].append({
                "bank": bank_name,
                "type": credit_type,
                "amount": amount,
                "start_date": date_str,
                "end_date": end_date,
                "payment": payment,
                "debt": debt,
                "status": status
            })

    def _extract_inquiries(self):
        inquiry_section = self.text
        dates = re.findall(r"(\d{2}\.\d{2}\.\d{4})", inquiry_section)
        for d in dates:
            try:
                dt = datetime.strptime(d, "%d.%m.%Y")
                if 2010 <= dt.year <= 2026:
                    self.data["inquiries"].append(d)
            except: continue
        self.data["inquiries"] = sorted(list(set(self.data["inquiries"])), reverse=True)

    def _extract_overdues(self):
        pattern = r"(\d{2}\.\d{2}\.\d{4}).{0,100}?(?:просрочки|просроченная).{0,100}?([\d\s\xa0]+\.?\d{0,2})\s*(?:р|RUB|₽)"
        details = re.findall(pattern, self.text, re.IGNORECASE | re.DOTALL)
        
        for date_str, amount_str in details:
            amount = self._clean_float(amount_str)
            if amount > 0:
                idx = self.text.find(date_str)
                context = self.text[max(0, idx-50):idx+200]
                days_match = re.search(r"(\d+)\s*(?:дня|дней|дн\.)", context, re.IGNORECASE)
                days = int(days_match.group(1)) if days_match else 5 # По умолчанию небольшая просрочка
                self.data["overdues"].append({
                    "date": date_str,
                    "amount": amount,
                    "days": days
                })

    def _check_mfo(self):
        mfo_keywords = ["МФО", "МКК", "МФК", "Микрофинанс", "Микрозайм", "Займер", "Екапуста", "MoneyMan", "МигКредит"]
        for kw in mfo_keywords:
            if re.search(rf"\b{kw}\b", self.text, re.IGNORECASE):
                self.data["mfo_found"] = True
                break

    def _clean_float(self, s: str) -> float:
        if not s: return 0.0
        clean = re.sub(r"[^\d.,]", "", s).replace(',', '.')
        try:
            return float(clean)
        except:
            return 0.0

def parse_credit_data(text: str) -> dict:
    parser = ReportParser(text)
    parsed = parser.parse()
    
    scores = parsed["credit_scores"]
    avg_score = sum(scores) // len(scores) if scores else 600
    
    # Считаем долги
    # Если мы нашли сводку, используем ее как базу, иначе суммируем детали
    total_debt = sum(c["debt"] for c in parsed["credit_details"])
    if parsed["total_debt_summary"] > 0:
        total_debt = max(total_debt, parsed["total_debt_summary"])
        
    total_credit_amount = sum(c["amount"] for c in parsed["credit_details"])
    
    res = {
        "credit_score": avg_score,
        "total_debt": total_debt,
        "overdue_debt": sum(o["amount"] for o in parsed["overdues"] if o["days"] > 0),
        "total_credit_amount": total_credit_amount,
        "accounts_count": len(parsed["credit_details"]),
        "active_accounts": len([c for c in parsed["credit_details"] if c["status"] == "Открыт"]),
        "closed_accounts": len([c for c in parsed["credit_details"] if c["status"] == "Закрыт"]),
        "credit_details": parsed["credit_details"],
        "inquiries": parsed["inquiries"],
        "overdues_history": parsed["overdues"],
        "mfo_found": parsed["mfo_found"],
        "credit_scores_all": scores,
        "monthly_payment_summary": parsed["monthly_payment_summary"]
    }
    return res

