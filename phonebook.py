from pprint import pprint
import csv
import re

# ========== ЧТЕНИЕ ФАЙЛА ==========
with open("phonebook_raw.csv", encoding="utf-8") as f:
    rows = csv.reader(f, delimiter=",")
    contacts_list = list(rows)

# Убираем заголовок, он нам не нужен в обработке
header = contacts_list.pop(0)

# ========== ЭТАП 1: ОБРАБОТКА ФИО ==========
for row in contacts_list:
    # Объединяем первые 3 поля и разбиваем по пробелам
    joined = " ".join(row[:3]).strip()
    parts = joined.split()

    # Распределяем по полям: Фамилия, Имя, Отчество
    if len(parts) >= 3:
        row[0], row[1], row[2] = parts[0], parts[1], parts[2]
    elif len(parts) == 2:
        row[0], row[1], row[2] = parts[0], parts[1], ""
    elif len(parts) == 1:
        row[0], row[1], row[2] = parts[0], "", ""
    else:
        row[0], row[1], row[2] = "", "", ""

print("=== После обработки ФИО ===")
pprint(contacts_list)

# ========== ЭТАП 2: ОБРАБОТКА ТЕЛЕФОНОВ (ИСПРАВЛЕННЫЙ) ==========
# Регулярка теперь игнорирует любые пробелы и скобки вокруг цифр и слова "доб."
PHONE_PATTERN = re.compile(
    r'(\+7|8)\s*\(?(\d{3})\)?[\s\-]*(\d{3})[\s\-]*(\d{2})[\s\-]*(\d{2})'
    r'\s*(?:\(?\s*(доб\.?)\s*(\d+)\s*\)?)?'
)

for row in contacts_list:
    phone = row[5]
    if not phone.strip():
        continue

    match = PHONE_PATTERN.search(phone)
    if match:
        # Собираем основной номер строго без пробелов
        formatted = f"+7({match.group(2)}){match.group(3)}-{match.group(4)}-{match.group(5)}"

        # Если есть добавочный номер (группа 7), добавляем его в правильном формате
        if match.group(7):
            formatted += f" доб.{match.group(7)}"

        row[5] = formatted

print("\n=== После обработки телефонов (ИСПРАВЛЕНО) ===")
pprint(contacts_list)
# ========== ЭТАП 3: ОБЪЕДИНЕНИЕ ДУБЛЕЙ ==========
# Словарь: ключ = (Фамилия, Имя), значение = строка с данными
unique_contacts = {}

for row in contacts_list:
    key = (row[0], row[1])  # Фамилия + Имя = уникальный человек

    if key not in unique_contacts:
        unique_contacts[key] = row
    else:
        # Объединяем: берём непустые значения из обеих записей
        existing = unique_contacts[key]
        for i in range(len(row)):
            if not existing[i].strip() and row[i].strip():
                existing[i] = row[i]

# Собираем обратно в список
contacts_list = list(unique_contacts.values())

print("\n=== После удаления дублей ===")
pprint(contacts_list)

# ========== ЗАПИСЬ В ФАЙЛ ==========
with open("phonebook.csv", "w", encoding="utf-8", newline='') as f:
    datawriter = csv.writer(f, delimiter=',')
    datawriter.writerow(header)  # заголовок
    datawriter.writerows(contacts_list)

print("\n✅ Файл phonebook.csv сохранён!")