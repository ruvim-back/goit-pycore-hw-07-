from address_book import AddressBook, Record
from typing import Tuple


# ---------- допоміжне ----------

def parse_input(user_input: str) -> Tuple[str, list[str]]:
    parts = user_input.strip().split()
    if not parts:
        return "", []
    return parts[0].lower(), parts[1:]


def input_error(func):
    """Декоратор, що перехоплює типові помилки та повертає дружні повідомлення."""
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except KeyError:
            return "Контакт із таким ім'ям не знайдено."
        except ValueError as e:
            # або власне повідомлення, або загальне
            return str(e) if str(e) else "Невірні дані."
        except IndexError:
            return "Не вистачає аргументів для команди."
        except Exception as e:
            return f"Сталася помилка: {e}"
    return wrapper


# ---------- обробники команд ----------

@input_error
def add_contact(args, book: AddressBook):
    name, phone, *_ = args
    record = book.find(name)
    msg = "Контакт оновлено."
    if record is None:
        record = Record(name)
        book.add_record(record)
        msg = "Контакт додано."
    if phone:
        record.add_phone(phone)
    return msg


@input_error
def change_contact(args, book: AddressBook):
    name, old_phone, new_phone, *_ = args
    record = book.find(name)
    if record is None:
        raise KeyError
    record.edit_phone(old_phone, new_phone)
    return "Номер змінено."


@input_error
def show_phones(args, book: AddressBook):
    name, *_ = args
    record = book.find(name)
    if record is None:
        raise KeyError
    phones = ", ".join(p.value for p in record.phones) if record.phones else "—"
    return f"{name}: {phones}"


def show_all(book: AddressBook) -> str:
    if not book.data:
        return "Книга порожня."
    lines = [str(rec) for rec in book.data.values()]
    return "\n".join(lines)


@input_error
def add_birthday(args, book: AddressBook):
    name, birthday_str, *_ = args
    record = book.find(name)
    if record is None:
        # якщо контакту ще нема — створимо
        record = Record(name)
        book.add_record(record)
    record.add_birthday(birthday_str)
    return "День народження додано."


@input_error
def show_birthday(args, book: AddressBook):
    name, *_ = args
    record = book.find(name)
    if record is None:
        raise KeyError
    if not record.birthday:
        return "Для цього контакту день народження не задано."
    return record.birthday.value.strftime("%d.%m.%Y")


@input_error
def birthdays(args, book: AddressBook):
    upcoming = book.get_upcoming_birthdays()
    if not upcoming:
        return "Немає привітань на наступний тиждень."
    # Форматований вивід по днях
    lines = []
    order = ["Пн", "Вт", "Ср", "Чт", "Пт"]
    for key in order:
        if key in upcoming:
            lines.append(f"{key}: {', '.join(upcoming[key])}")
    return "\n".join(lines)


# ---------- головний цикл ----------

def main():
    book = AddressBook()
    print("Вітаю! Це помічник-бот. Введіть команду:")

    while True:
        user_input = input("Enter a command: ")
        command, args = parse_input(user_input)

        if command in ("close", "exit"):
            print("Good bye!")
            break

        elif command == "hello":
            print("How can I help you?")

        elif command == "add":
            print(add_contact(args, book))

        elif command == "change":
            print(change_contact(args, book))

        elif command == "phone":
            print(show_phones(args, book))

        elif command == "all":
            print(show_all(book))

        elif command == "add-birthday":
            print(add_birthday(args, book))

        elif command == "show-birthday":
            print(show_birthday(args, book))

        elif command == "birthdays":
            print(birthdays(args, book))

        else:
            print("Invalid command.")


if __name__ == "__main__":
    main()
