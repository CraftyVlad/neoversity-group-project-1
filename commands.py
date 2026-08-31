from functools import wraps
from typing import Callable

from address_book import AddressBook
from models import Note, Record

def input_error(required_args: int, usage: str, exact: bool = False):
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

        return inner
    return decorator

def parse_input(user_input):
    cmd, *args = user_input.split()
    return cmd.lower(), args

@input_error(2, "add <name> <phone>", exact=True)
def add_contact(args: list[str], book: AddressBook) -> str:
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
def change_contact_name(args: list[str], book: AddressBook) -> str:
    old_name, new_name = args

    book.edit_name(old_name, new_name)

    return "Contact updated."

@input_error(3, "change-phone <name> <old phone> <new phone>", exact=True)
def change_contact_phone(args: list[str], book: AddressBook) -> str:
    name, old_phone, new_phone = args
    record = book.get_record(name)

    record.edit_phone(old_phone, new_phone)
    return "Phone number changed."

@input_error(2, "delete-phone <name> <phone>", exact=True)
def delete_phone(args: list[str], book: AddressBook) -> str:
    name, phone = args

    record = book.get_record(name)
    record.remove_phone(phone)

    return "Phone number deleted."

@input_error(2, "delete-email <name> <email>", exact=True)
def delete_email(args: list[str], book: AddressBook) -> str:
    name, email = args

    record = book.get_record(name)
    record.remove_email(email)

    return "Email deleted."

@input_error(1, "delete-contact <name>", exact=True)
def delete_contact(args: list[str], book: AddressBook) -> str:
    name = args[0]

    book.delete(name)

    return "Contact deleted."

@input_error(1, "find <name, phone, email or address>", exact=False)
def find_contact(args: list[str], book: AddressBook) -> str:
    query = " ".join(args)

    records = book.search(query)

    if not records:
        return "Contact not found."

    return "\n".join(str(record) for record in records)

@input_error(2, "add-email <name> <email>", exact=True)
def add_email(args: list[str], book: AddressBook) -> str:
    name, email = args
    record = book.get_record(name)

    record.add_email(email)
    return "Email added."

@input_error(3, "change-email <name> <old email> <new email>", exact=True)
def change_email(args: list[str], book: AddressBook) -> str:
    name, old_email, new_email = args
    record = book.get_record(name)

    record.edit_email(old_email, new_email)
    return "Email changed."

@input_error(2, "add-address <name> <address>", exact=False)
def add_address(args: list[str], book: AddressBook) -> str:
    name = args[0]
    address = " ".join(args[1:])

    record = book.get_record(name)
    record.add_address(address)

    return "Address added."

@input_error(2, "change-address <name> <new address>", exact=False)
def change_address(args: list[str], book: AddressBook) -> str:
    name = args[0]
    new_address = " ".join(args[1:])

    record = book.get_record(name)
    record.edit_address(new_address)

    return "Address changed."

@input_error(1, "delete-address <name>", exact=True)
def delete_address(args: list[str], book: AddressBook) -> str:
    name = args[0]
    record = book.get_record(name)

    record.delete_address()
    return "Address deleted."

@input_error(2, "add-birthday <name> <DD.MM.YYYY>", exact=True)
def add_birthday(args: list[str], book: AddressBook) -> str:
    name, birthday = args
    record = book.get_record(name)

    record.add_birthday(birthday)
    return "Birthday added."

@input_error(2, "change-birthday <name> <DD.MM.YYYY>", exact=True)
def change_birthday(args: list[str], book: AddressBook) -> str:
    name, new_birthday = args
    record = book.get_record(name)

    record.edit_birthday(new_birthday)

    return "Birthday changed."

@input_error(1, "delete-birthday <name>", exact=True)
def delete_birthday(args: list[str], book: AddressBook) -> str:
    name = args[0]
    record = book.get_record(name)

    record.delete_birthday()
    return "Birthday deleted."

@input_error(1, "show-birthdays <days>", exact=True)
def show_birthdays(args: list[str], book: AddressBook) -> str:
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
def add_note(args: list[str], book: AddressBook) -> str:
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
def find_note(args: list[str], book: AddressBook) -> str:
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
def filter_notes_by_tag(args: list[str], book: AddressBook) -> str:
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

@input_error(0, "sort-notes-by-tag")
def sort_notes_by_tag(args: list[str], book: AddressBook) -> str:
    notes = book.sort_notes_by_tag()

    if not notes:
        return "No notes."

    result = []

    for name, note in notes:
        tags = (
            f" | Tags: {', '.join(note.tags)}"
            if note.tags
            else ""
        )

        result.append(
            f"{name}: {note.text}{tags}"
        )

    return "\n".join(result)

@input_error(3, "edit-note <name> <note number> <new text> [#tag]", exact=False)
def edit_note(args: list[str], book: AddressBook) -> str:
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
def delete_note(args: list[str], book: AddressBook) -> str:
    name = args[0]
    index = int(args[1]) - 1

    record = book.get_record(name)

    record.delete_note(index)
    return "Note deleted."