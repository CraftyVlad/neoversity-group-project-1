from datetime import datetime, timedelta
import pickle
import re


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

class Email(Field):
    def __init__(self, value):
        if not re.match(r"[^@]+@[^@]+\.[^@]+", value):
            raise ValueError("Invalid email format.")
        super().__init__(value)

class Birthday(Field):
    def __init__(self, value):
        try:
            self.value = datetime.strptime(value, "%d.%m.%Y").date()
        except ValueError:
            raise ValueError("Invalid date format. Use DD.MM.YYYY")

    def __str__(self):
        return self.value.strftime("%d.%m.%Y")

class Address(Field):
    pass

class Note:
    def __init__(self, text, tags=None):
        self.text = text
        self.tags = tags or []


# клас та методи для роботи з контактами та адресною книгою
class Record:
    def __init__(self, name):
        self.name = Name(name)
        self.phones = []
        self.emails = None
        self.birthday = None
        self.address = None
        self.notes = []

    def add_phone(self, phone):
        self.phones.append(Phone(phone))

    def remove_phone(self, phone):
        for item in self.phones:
            if item.value == phone:
                self.phones.remove(item)
                return
        raise ValueError("Phone not found.")

    def edit_phone(self, old_phone, new_phone):
        new_phone_obj = Phone(new_phone)
        for item in self.phones:
            if item.value == old_phone:
                item.value = new_phone_obj.value
                return
        raise ValueError("Phone not found.")

    def add_email(self, email):
        self.emails = Email(email)

    def remove_email(self, email):
        if self.emails and self.emails.value == email:
            self.emails = None
            return
        raise ValueError("Email not found.")

    def edit_email(self, old_email, new_email):
        new_email_obj = Email(new_email)
        if self.emails and self.emails.value == old_email:
            self.emails = new_email_obj
            return
        raise ValueError("Email not found.")

    def add_birthday(self, birthday):
        self.birthday = Birthday(birthday)

    def edit_birthday(self, new_birthday):
        if self.birthday:
            self.birthday = Birthday(new_birthday)
        else:
            raise ValueError("Birthday not found.")

    def delete_birthday(self):
        if self.birthday:
            self.birthday = None
        else:
            raise ValueError("Birthday not found.")

    def add_note(self, note):
        self.notes.append(note)

    def delete_note(self, index):
        if 0 <= index < len(self.notes):
            self.notes.pop(index)
        else:
            raise ValueError("Note not found.")

    def edit_note(self, index, new_text, new_tags=None):
        if 0 <= index < len(self.notes):
            self.notes[index].text = new_text
            self.notes[index].tags = new_tags or []
        else:
            raise ValueError("Note not found.")

    def add_address(self, address):
        self.address = Address(address)

    def edit_address(self, new_address):
        if self.address:
            self.address = Address(new_address)
        else:
            raise ValueError("Address not found.")

    def delete_address(self):
        if self.address:
            self.address = None
        else:
            raise ValueError("Address not found.")

    def __str__(self):
        phones = ", ".join(phone.value for phone in self.phones)
        emails_str = f", email: {self.emails.value}" if self.emails else ""
        birthday_str = f", birthday: {self.birthday}" if self.birthday else ""
        address_str = f", address: {self.address.value}" if self.address else ""
        notes_str = f", notes: {', '.join(note.text for note in self.notes)}" if self.notes else ""
        return f"Contact name: {self.name.value}, phones: {phones}{emails_str}{birthday_str}{address_str}{notes_str}"


# клас та методи для адресної книги
class AddressBook:
    def __init__(self):
        self.data = {}
    
    def add_record(self, record):
        self.data[record.name.value] = record

    def find(self, name):
        return self.data.get(name)

    def get_record(self, name):
            record = self.find(name)
    
            if record is None:
                raise KeyError
    
            return record

    def delete(self, name):
        if name not in self.data:
            raise KeyError("Contact not found.")
        del self.data[name]

    def get_upcoming_birthdays(self, days):
        today = datetime.today().date()
        end_date = today + timedelta(days=days)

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

    def search(self, query):
        result = []

        for record in self.data.values():
            if (
                query.lower() in record.name.value.lower()
                or any(query in phone.value for phone in record.phones)
                or (record.emails and query.lower() in record.emails.value.lower()) or (record.address and query.lower() in record.address.value.lower())
            ):
                result.append(record)

        return result

    def edit_name(self, old_name, new_name):
        record = self.find(old_name)

        if record is None:
            raise KeyError

        if self.find(new_name):
            raise ValueError("A contact with this name already exists.")

        record.name = Name(new_name)
        del self.data[old_name]
        self.data[new_name] = record

    def search_notes(self, query):
        result = []

        for record in self.data.values():
            for note in record.notes:
                if query.lower() in note.text.lower() or any(
                    query.lower() in tag.lower() for tag in note.tags
                ):
                    result.append((record.name.value, note))

        return result

    def filter_notes_by_tag(self, tag):
        result = []

        for record in self.data.values():
            for note in record.notes:
                if any(tag.lower() == item.lower() for item in note.tags):
                    result.append((record.name.value, note))

        return result

    def __str__(self):
        if not self.data:
            return "Address book is empty."

        return "\n".join(str(record) for record in self.data.values())


# декоратор для обробки помилок введення
def input_error(required_args, usage, exact=False):
    def decorator(func):
        def inner(*args, **kwargs):
            command_args = args[0]

            if exact and len(command_args) != required_args:
                return f"Please use: {usage}"

            if not exact and len(command_args) < required_args:
                return f"Please use: {usage}"

            try:
                return func(*args, **kwargs)
            except ValueError as error:
                return str(error)
            except TypeError:
                return f"Please use: {usage}"
            except KeyError:
                return "Contact not found."

        return inner
    return decorator

def parse_input(user_input):
    cmd, *args = user_input.split()
    return cmd.lower(), args


# функції для обробки команд користувача
@input_error(2, "add <name> <phone>", exact=True)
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

@input_error(2, "change-name <old name> <new name>", exact=True)
def change_contact_name(args, book):
    old_name, new_name = args

    book.edit_name(old_name, new_name)

    return "Contact updated."

@input_error(3, "change-phone <name> <old phone> <new phone>", exact=True)
def change_contact_phone(args, book):
    name, old_phone, new_phone = args
    record = book.get_record(name)

    record.edit_phone(old_phone, new_phone)
    return "Phone number changed."

@input_error(1, "delete-contact <name>", exact=True)
def delete_contact(args, book):
    name = args[0]

    book.delete(name)

    return "Contact deleted."

@input_error(1, "find <name, phone, email or address>", exact=True)
def find_contact(args, book):
    query = args[0]

    records = book.search(query)

    if not records:
        return "Contact not found."

    return "\n".join(str(record) for record in records)

@input_error(2, "add-email <name> <email>", exact=True)
def add_email(args, book):
    name, email = args
    record = book.get_record(name)

    record.add_email(email)
    return "Email added."

@input_error(3, "change-email <name> <old email> <new email>", exact=True)
def change_email(args, book):
    name, old_email, new_email = args
    record = book.get_record(name)

    record.edit_email(old_email, new_email)
    return "Email changed."

@input_error(2, "add-address <name> <address>", exact=True)
def add_address(args, book):
    name, address = args
    record = book.get_record(name)

    record.add_address(address)
    return "Address added."

@input_error(2, "change-address <name> <new address>", exact=True)
def change_address(args, book):
    name, new_address = args
    record = book.get_record(name)

    record.edit_address(new_address)

    return "Address changed."

@input_error(1, "delete-address <name>", exact=True)
def delete_address(args, book):
    name = args[0]
    record = book.get_record(name)

    record.delete_address()
    return "Address deleted."

@input_error(2, "add-birthday <name> <DD.MM.YYYY>", exact=True)
def add_birthday(args, book):
    name, birthday = args
    record = book.get_record(name)

    record.add_birthday(birthday)
    return "Birthday added."

@input_error(2, "change-birthday <name> <DD.MM.YYYY>", exact=True)
def change_birthday(args, book):
    name, new_birthday = args
    record = book.get_record(name)

    record.edit_birthday(new_birthday)

    return "Birthday changed."

@input_error(1, "delete-birthday <name>", exact=True)
def delete_birthday(args, book):
    name = args[0]
    record = book.get_record(name)

    record.delete_birthday()
    return "Birthday deleted."

@input_error(1, "show-birthdays <days>", exact=True)
def show_birthdays(args, book):
    days = int(args[0])

    if days < 0:
        raise ValueError("Number of days cannot be negative.")

    upcoming = book.get_upcoming_birthdays(days)

    if not upcoming:
        return "No upcoming birthdays."

    result = []

    for item in upcoming:
        result.append(
            f"{item['name']}: {item['birthday']}"
        )

    return "\n".join(result)

@input_error(2, "add-note <name> <note text> [#tag]", exact=False)
def add_note(args, book):
    name = args[0]
    record = book.get_record(name)

    note_args = args[1:]

    if not note_args:
        raise ValueError("Enter the note text.")

    tags = [arg[1:] for arg in note_args if arg.startswith("#")]
    text = " ".join(arg for arg in note_args if not arg.startswith("#"))

    if not text:
        raise ValueError("Enter the note text.")

    note = Note(text, tags)
    record.add_note(note)

    return "Note added."

@input_error(1, "find-note <text or #tag>", exact=True)
def find_note(args, book):
    query = args[0].lstrip("#")

    notes = book.search_notes(query)

    if not notes:
        return "No notes found."

    result = []

    for name, note in notes:
        tags = f" | Tags: {', '.join(note.tags)}" if note.tags else ""
        result.append(f"{name}: {note.text}{tags}")

    return "\n".join(result)

@input_error(1, "filter-notes-by-tag <#tag>", exact=True)
def filter_notes_by_tag(args, book):
    tag = args[0].lstrip("#")

    if not tag:
        raise ValueError("Enter a tag.")

    notes = book.filter_notes_by_tag(tag)

    if not notes:
        return "No notes found with this tag."

    result = []

    for name, note in notes:
        tags = f" | Tags: {', '.join(note.tags)}" if note.tags else ""
        result.append(f"{name}: {note.text}{tags}")

    return "\n".join(result)

@input_error(3, "edit-note <name> <note number> <new text> [#tag]", exact=False)
def edit_note(args, book):
    name = args[0]
    index = int(args[1]) - 1

    record = book.get_record(name)

    note_args = args[2:]

    if not note_args:
        raise ValueError("Enter the note text.")

    tags = [arg[1:] for arg in note_args if arg.startswith("#")]
    text = " ".join(arg for arg in note_args if not arg.startswith("#"))

    if not text:
        raise ValueError("Enter the note text.")

    record.edit_note(index, text, tags)

    return "Note updated."

@input_error(2, "delete-note <name> <note number>", exact=True)
def delete_note(args, book):
    name = args[0]
    index = int(args[1]) - 1

    record = book.get_record(name)

    record.delete_note(index)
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

    print("\nWelcome to the assistant bot!")

    while True:
        user_input = input("\nEnter a command: ")

        if not user_input:
            continue

        command, args = parse_input(user_input)

        if command in ["close", "exit"]:
            save_data(book)
            print("\nGood bye!")
            break

        elif command == "hello":
            print("\nHow can I help you?")

        elif command == "add":
            print("\n" + add_contact(args, book))

        elif command == "find":
            print("\n" + find_contact(args, book))

        elif command == "change-name":
            print("\n" + change_contact_name(args, book))

        elif command == "change-phone":
            print("\n" + change_contact_phone(args, book))

        elif command == "delete-contact":
            print("\n" + delete_contact(args, book))

        elif command == "add-address":
            print("\n" + add_address(args, book))

        elif command == "change-address":
            print("\n" + change_address(args, book))

        elif command == "delete-address":
            print("\n" + delete_address(args, book))

        elif command == "add-birthday":
            print("\n" + add_birthday(args, book))

        elif command == "change-birthday":
            print("\n" + change_birthday(args, book))

        elif command == "delete-birthday":
            print("\n" + delete_birthday(args, book))

        elif command == "show-birthdays":
            print("\n" + show_birthdays(args, book))

        elif command == "add-email":
            print("\n" + add_email(args, book))

        elif command == "change-email":
            print("\n" + change_email(args, book))

        elif command == "add-note":
            print("\n" + add_note(args, book))

        elif command == "edit-note":
            print("\n" + edit_note(args, book))

        elif command == "delete-note":
            print("\n" + delete_note(args, book))

        elif command == "find-note":
            print("\n" + find_note(args, book))

        elif command == "filter-notes-by-tag":
            print("\n" + filter_notes_by_tag(args, book))

        else:
            print("\nInvalid command.")

if __name__ == "__main__":
    main()
