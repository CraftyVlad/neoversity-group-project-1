from datetime import datetime, timedelta
import pickle


# класи для роботи з полями контактів
class Field:
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return str(self.value)

class Name(Field):
    pass

class Phone(Field):
    def __init__(self, value):
        if not value.isdigit() or len(value) != 10:
            raise ValueError("Phone number must contain 10 digits.")
        super().__init__(value)

class Birthday(Field):
    def __init__(self, value):
        try:
            self.value = datetime.strptime(value, "%d.%m.%Y").date()
        except ValueError:
            raise ValueError("Invalid date format. Use DD.MM.YYYY")

    def __str__(self):
        return self.value.strftime("%d.%m.%Y")

class Note:
    def __init__(self, text, tags=None):
        self.text = text
        self.tags = tags or []

# клас та методи для роботи з контактами та адресною книгою
class Record:
    def __init__(self, name):
        self.name = Name(name)
        self.phones = []
        self.birthday = None

    def add_phone(self, phone):
        self.phones.append(Phone(phone))

    def remove_phone(self, phone):
        for item in self.phones:
            if item.value == phone:
                self.phones.remove(item)
                return
        raise ValueError("Phone not found.")

    def edit_phone(self, old_phone, new_phone):
        for item in self.phones:
            if item.value == old_phone:
                item.value = Phone(new_phone).value
                return
        raise ValueError("Phone not found.")

    def find_phone(self, phone):
        for item in self.phones:
            if item.value == phone:
                return item
        return None

    def add_birthday(self, birthday):
        self.birthday = Birthday(birthday)

    def __str__(self):
        phones = ", ".join(phone.value for phone in self.phones)

        if self.birthday:
            return f"Contact name: {self.name.value}, phones: {phones}, birthday: {self.birthday}"

        return f"Contact name: {self.name.value}, phones: {phones}"


# клас та методи для адресної книги
class AddressBook:
    def __init__(self):
        self.data = {}
        self.notes = []

    def add_record(self, record):
        self.data[record.name.value] = record

    def find(self, name):
        return self.data.get(name)

    def add_note(self, note):
        self.notes.append(note)

    def delete(self, name):
        if name not in self.data:
            raise KeyError("Contact not found.")
        del self.data[name]

    def get_upcoming_birthdays(self):
        today = datetime.today().date()
        end_date = today + timedelta(days=7)

        result = []

        for record in self.data.values():
            if record.birthday is None:
                continue

            birthday = record.birthday.value.replace(year=today.year)

            if birthday < today:
                birthday = birthday.replace(year=today.year + 1)

            if today <= birthday <= end_date:
                result.append({
                    "name": record.name.value,
                    "birthday": birthday.strftime("%d.%m.%Y")
                })

        return result

    def __str__(self):
        if not self.data:
            return "Address book is empty."

        return "\n".join(str(record) for record in self.data.values())


# декоратор для обробки помилок введення
def input_error(func):
    def inner(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except ValueError as error:
            return str(error)
        except IndexError:
            return "Enter the required arguments."
        except KeyError:
            return "Contact not found."

    return inner


def parse_input(user_input):
    cmd, *args = user_input.split()
    return cmd.lower(), args


# функції для обробки команд користувача
@input_error
def add_contact(args, book):
    name, phone = args
    record = book.find(name)

    if record is None:
        record = Record(name)
        record.add_phone(phone)
        book.add_record(record)
        return "Contact added."

    record.add_phone(phone)
    return "Contact updated."

@input_error
def change_contact(args, book):
    name, old_phone, new_phone = args
    record = book.find(name)

    if record is None:
        raise KeyError

    record.edit_phone(old_phone, new_phone)

    return "Phone number changed."

@input_error
def show_phone(args, book):
    name = args[0]
    record = book.find(name)

    if record is None:
        raise KeyError

    if not record.phones:
        return "No phone numbers."

    return ", ".join(phone.value for phone in record.phones)

@input_error
def add_birthday(args, book):
    name, birthday = args
    record = book.find(name)

    if record is None:
        raise KeyError

    record.add_birthday(birthday)

    return "Birthday added."

@input_error
def show_birthday(args, book):
    name = args[0]
    record = book.find(name)

    if record is None:
        raise KeyError

    if record.birthday is None:
        return "Birthday is not set."

    return str(record.birthday)

@input_error
def birthdays(args, book):
    upcoming = book.get_upcoming_birthdays()

    if not upcoming:
        return "No upcoming birthdays."

    result = []

    for item in upcoming:
        result.append(
            f"{item['name']}: {item['birthday']}"
        )

    return "\n".join(result)

@input_error
def add_note(args, book):
    tags = [arg[1:] for arg in args if arg.startswith("#")]
    text = " ".join(arg for arg in args if not arg.startswith("#"))

    note = Note(text, tags)
    book.add_note(note)

    return "Note added."

@input_error
def show_notes(args, book):
    if not book.notes:
        return "No notes."

    result = []

    for index, note in enumerate(book.notes, start=1):
        result.append(f"{index}. {note.text} | Tags: {', '.join(note.tags)}")

    return "\n".join(result)

@input_error
def edit_note(args, book):
    index = int(args[0]) - 1

    if index < 0 or index >= len(book.notes):
        raise IndexError

    tags = [arg[1:] for arg in args[1:] if arg.startswith("#")]
    text = " ".join(arg for arg in args[1:] if not arg.startswith("#"))

    book.notes[index].text = text
    book.notes[index].tags = tags

    return "Note updated."

@input_error
def delete_note(args, book):
    index = int(args[0]) - 1

    if index < 0 or index >= len(book.notes):
        raise IndexError

    book.notes.pop(index)

    return "Note deleted."

# збереження та завантаження даних адресної книги в файл
def save_data(book, filename="addressbook.pkl"):
    with open(filename, "wb") as f:
        pickle.dump(book, f)

def load_data(filename="addressbook.pkl"):
    try:
        with open(filename, "rb") as f:
            return pickle.load(f)
    except FileNotFoundError:
        return AddressBook()


# запуск асистента
def main():
    book = load_data()

    print("Welcome to the assistant bot!")

    while True:
        user_input = input("Enter a command: ")

        if not user_input:
            continue

        command, args = parse_input(user_input)

        if command in ["close", "exit"]:
            save_data(book)
            print("Good bye!")
            break

        elif command == "hello":
            print("How can I help you?")

        elif command == "add":
            print(add_contact(args, book))

        elif command == "change":
            print(change_contact(args, book))

        elif command == "phone":
            print(show_phone(args, book))

        elif command == "all":
            print(book)

        elif command == "add-birthday":
            print(add_birthday(args, book))

        elif command == "show-birthday":
            print(show_birthday(args, book))

        elif command == "birthdays":
            print(birthdays(args, book))

        elif command == "add-note":
            print(add_note(args, book))

        elif command == "edit-note":
            print(edit_note(args, book))

        elif command == "delete-note":
            print(delete_note(args, book))

        elif command == "notes":
            print(show_notes(args, book))

        else:
            print("Invalid command.")

if __name__ == "__main__":
    main()