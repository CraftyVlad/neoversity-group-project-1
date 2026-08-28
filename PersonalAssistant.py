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


# клас та методи для роботи з контактами та адресною книгою
class Record:
    def __init__(self, name):
        self.name = Name(name)
        self.phones = []
        self.emails = None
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

    def find_phone(self, phone):
        for item in self.phones:
            if item.value == phone:
                return item
        return None

    def add_birthday(self, birthday):
        self.birthday = Birthday(birthday)

    def __str__(self):
        phones = ", ".join(phone.value for phone in self.phones)
        emails_str = f", email: {self.emails.value}" if self.emails else ""
        birthday_str = f", birthday: {self.birthday}" if self.birthday else ""
        return f"Contact name: {self.name.value}, phones: {phones}{emails_str}, birthday: {self.birthday}"

# класи та методи для роботи з нотатками
class Note:
    def __init__(self, title, content, tags=None):
        self.title = title
        self.content = content
        self.tags = tags if tags else []

    def __str__(self):
        tags_str = f" [Tags: {', '.join(self.tags)}]" if self.tags else ""
        return f"Title: {self.title}\nContent: {self.content}{tags_str}"

class NoteBook:
    def __init__(self):
        self.notes = []

    def add_note(self, note):
        self.notes.append(note)

    def search_notes(self, query):
        query = query.lower()
        results = []
        for note in self.notes:
            
            if (query in note.title.lower() or 
                query in note.content.lower() or 
                any(query in tag.lower() for tag in note.tags)):
                results.append(note)
        return results

    def search_by_tag(self, tag):
            tag = tag.lower()
            return [note for note in self.notes if any(tag in note_tag.lower() for note_tag in note.tags)]

    def sort_by_tags(self):
        return sorted(self.notes, key=lambda note: note.tags)

    def __str__(self):
        if not self.notes:
            return "No notes found."
        return "\n---\n".join(str(note) for note in self.notes)

# клас та методи для адресної книги
class AddressBook:
    def __init__(self):
        self.data = {}

    def add_record(self, record):
        self.data[record.name.value] = record

    def find(self, name):
        return self.data.get(name)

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
def add_email(args, book):
    name, email = args
    record = book.find(name)
    if record is None:
        raise KeyError
    record.add_email(email)
    return "Email added."

@input_error
def change_email(args, book):
    name, old_email, new_email = args
    record = book.find(name)
    if record is None:
        raise KeyError
    record.edit_email(old_email, new_email)
    return "Email changed."

@input_error
def add_note(args, notebook):
    if len(args) < 2:
        raise IndexError
    title = args[0]
    content = " ".join(args[1:])
    notebook.add_note(Note(title, content))
    return "Note added."

@input_error
def find_note(args, notebook):
    query = args[0]
    results = notebook.search_notes(query)
    if not results:
        return "No notes matching the query were found."
    return "\n---\n".join(str(note) for note in results)

@input_error
def add_note(args, notebook):
  if len(args) < 2:
    raise IndexError
  title = args[0]
  content_words = []
  tags = []
  for word in args[1:]:
    if word.startswith("#"):
      tags.append(word[1:])
    else:
      content_words.append(word)
  content = " ".join(content_words)
  notebook.add_note(Note(title, content, tags))
  return "Note added."


@input_error
def find_by_tag(args, notebook):
  tag = args[0]
  results = notebook.search_by_tag(tag)
  if not results:
    return f"No notes found with tag '#{tag}'."
  return "\n---\n".join(str(note) for note in results)


@input_error
def sort_notes_by_tags(args, notebook):
  sorted_notes = notebook.sort_by_tags()
  if not sorted_notes:
    return "No notes found."
  return "\n---\n".join(str(note) for note in sorted_notes)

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


# збереження та завантаження даних адресної книги в файл
def save_data(book, notebook, filename="addressbook.pkl", filename_notes="filename_notes.pkl"):
    with open(filename, "wb") as f:
        pickle.dump(book, f)
    with open(filename_notes, "wb") as f:
        pickle.dump(notebook, f)

def load_data(filename="addressbook.pkl", filename_notes="filename_notes.pkl"):
    try:
        with open(filename, "rb") as f:
            book = pickle.load(f)
    except FileNotFoundError:
        book = AddressBook()

    try:
        with open(filename_notes, "rb") as f:
            notebook = pickle.load(f)
    except FileNotFoundError:
        notebook = NoteBook()
    return book, notebook


# запуск асистента
def main():
    book, notebook = load_data()

    print("Welcome to the assistant bot!")

    while True:
        user_input = input("Enter a command: ")

        if not user_input:
            continue

        command, args = parse_input(user_input)

        if command in ["close", "exit"]:
            save_data(book, notebook)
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

        elif command == "add-email":
            print(add_email(args, book))

        elif command == "change-email":
            print(change_email(args, book))

        elif command == "add-note":
            print(add_note(args, notebook))

        elif command == "find-note":
            print(find_note(args, notebook))

        elif command == "all-notes":
            print(notebook)

        elif command == "find-tag":
            print(find_by_tag(args, notebook))

        elif command == "sort-notes":
            print(sort_notes_by_tags(args, notebook))

        else:
            print("Invalid command.")

if __name__ == "__main__":
    main()