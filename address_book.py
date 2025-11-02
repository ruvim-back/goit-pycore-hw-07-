from __future__ import annotations
from collections import UserDict
from datetime import datetime, date, timedelta
import re


# ---------- Поля ----------

class Field:
    """Базовий клас поля запису."""
    def __init__(self, value):
        self.value = value

    def __str__(self) -> str:
        return str(self.value)


class Name(Field):
    """Обов'язкове поле з іменем контакту."""
    pass


class Phone(Field):
    """Поле з телефоном. Дозволяє лише 10 цифр."""
    PHONE_RE = re.compile(r"^\d{10}$")

    def __init__(self, value: str):
        if not self.PHONE_RE.fullmatch(value):
            raise ValueError("Номер телефону має містити рівно 10 цифр.")
        super().__init__(value)


class Birthday(Field):
    """Поле з днем народження (формат DD.MM.YYYY)."""
    def __init__(self, value: str):
        try:
            # Зберігаємо як date для зручних обчислень
            self.value: date = datetime.strptime(value, "%d.%m.%Y").date()
        except ValueError:
            raise ValueError("Невірний формат дати. Використовуйте DD.MM.YYYY")


# ---------- Запис ----------

class Record:
    """Один контакт: ім'я, список телефонів, опційно — день народження."""
    def __init__(self, name: str):
        self.name = Name(name)
        self.phones: list[Phone] = []
        self.birthday: Birthday | None = None

    # --- телефони ---
    def add_phone(self, phone: str) -> None:
        self.phones.append(Phone(phone))

    def find_phone(self, phone: str) -> Phone | None:
        for p in self.phones:
            if p.value == phone:
                return p
        return None

    def remove_phone(self, phone: str) -> None:
        target = self.find_phone(phone)
        if not target:
            raise ValueError("Вказаного телефону не знайдено.")
        self.phones.remove(target)

    def edit_phone(self, old_phone: str, new_phone: str) -> None:
        target = self.find_phone(old_phone)
        if not target:
            raise ValueError("Старий номер не знайдено.")
        # перевірка нового значення:
        Phone(new_phone)  # згенерує помилку, якщо формат невалідний
        target.value = new_phone

    # --- день народження ---
    def add_birthday(self, birthday_str: str) -> None:
        self.birthday = Birthday(birthday_str)

    def __str__(self) -> str:
        phones = "; ".join(p.value for p in self.phones) if self.phones else "—"
        bday = self.birthday.value.strftime("%d.%m.%Y") if self.birthday else "—"
        return f"Ім'я: {self.name.value}, телефони: {phones}, день народження: {bday}"


# ---------- Книга адрес ----------

class AddressBook(UserDict):
    """Колекція записів (Record), ключ — ім'я (рядок)."""

    def add_record(self, record: Record) -> None:
        self.data[record.name.value] = record

    def find(self, name: str) -> Record | None:
        return self.data.get(name)

    def delete(self, name: str) -> None:
        if name in self.data:
            del self.data[name]

    # ---- дні народження на наступний тиждень ----
    def get_upcoming_birthdays(self) -> dict[str, list[str]]:
        """
        Повертає словник {День_тижня: [імена,...]} для привітань у межах
        наступних 7 днів. Якщо ДН припадає на суботу/неділю — переносимо на понеділок.
        """
        today = date.today()
        end = today + timedelta(days=7)

        # Українські скорочення днів
        wd_names = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Нд"]
        result: dict[str, list[str]] = {}

        for rec in self.data.values():
            if not rec.birthday:
                continue

            bday_this_year = rec.birthday.value.replace(year=today.year)

            # якщо ДН уже минув цього року до сьогодні — беремо наступний рік
            if bday_this_year < today:
                bday_this_year = rec.birthday.value.replace(year=today.year + 1)

            # у вікні наступних 7 днів?
            if today <= bday_this_year <= end:
                # перенесення вихідних на понеділок
                weekday = bday_this_year.weekday()  # 0=Пн ... 6=Нд
                if weekday in (5, 6):  # Сб/Нд -> Пн
                    shift = 7 - weekday
                    bday_this_year = bday_this_year + timedelta(days=shift)
                    weekday = 0

                key = wd_names[weekday]
                result.setdefault(key, []).append(rec.name.value)

        # впорядкуємо за робочими днями (Пн–Пт), щоб гарно друкувати
        ordered = {}
        for idx in range(5):
            key = wd_names[idx]
            if key in result:
                ordered[key] = sorted(result[key])

        return ordered
