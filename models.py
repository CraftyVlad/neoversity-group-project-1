from datetime import datetime
import re

class Field:
    def __init__(self, value: str) -> None:
        self.value = value

    def __str__(self) -> str:
        return str(self.value)

class Name(Field):
    pass

class Phone(Field):
    def __init__(self, value: str) -> None:
        if not value.isdigit() or len(value) != 10:
            raise ValueError("Phone number must contain 10 digits.")

        super().__init__(value)

class Email(Field):
    def __init__(self, value: str) -> None:
        if not re.match(r"[^@]+@[^@]+\.[^@]+", value):
            raise ValueError("Invalid email format.")

        super().__init__(value)

class Birthday(Field):
    def __init__(self, value: str) -> None:
        try:
            self.value = datetime.strptime(
                value,
                "%d.%m.%Y"
            ).date()
        except ValueError:
            raise ValueError(
                "Invalid date format. Use DD.MM.YYYY"
            )

    def __str__(self) -> str:
        return self.value.strftime("%d.%m.%Y")

class Address(Field):
    pass

class Note:
    def __init__(
        self,
        text: str,
        tags: list[str] | None = None
    ) -> None:
        self.text = text
        self.tags = tags or []


class Record:
    def __init__(self, name: str) -> None:
        self.name = Name(name)
        self.phones: list[Phone] = []
        self.email: Email | None = None
        self.birthday: Birthday | None = None
        self.address: Address | None = None
        self.notes: list[Note] = []

    def add_phone(self, phone: str) -> None:
        self.phones.append(Phone(phone))

    def remove_phone(self, phone: str) -> None:
        for item in self.phones:
            if item.value == phone:
                self.phones.remove(item)
                return

        raise ValueError("Phone not found.")

    def edit_phone(self, old_phone: str, new_phone: str) -> None:
        new_phone_obj = Phone(new_phone)

        for item in self.phones:
            if item.value == old_phone:
                item.value = new_phone_obj.value
                return

        raise ValueError("Phone not found.")

    def add_email(self, email: str) -> None:
        self.email = Email(email)

    def remove_email(self, email: str) -> None:
        if self.email and self.email.value == email:
            self.email = None
            return

        raise ValueError("Email not found.")

    def edit_email(
        self,
        old_email: str,
        new_email: str
    ) -> None:
        new_email_obj = Email(new_email)

        if self.email and self.email.value == old_email:
            self.email = new_email_obj
            return

        raise ValueError("Email not found.")

    def add_birthday(self, birthday: str) -> None:
        self.birthday = Birthday(birthday)

    def edit_birthday(self, new_birthday: str) -> None:
        if self.birthday:
            self.birthday = Birthday(new_birthday)
        else:
            raise ValueError("Birthday not found.")

    def delete_birthday(self) -> None:
        if self.birthday:
            self.birthday = None
        else:
            raise ValueError("Birthday not found.")

    def add_note(self, note: Note) -> None:
        self.notes.append(note)

    def delete_note(self, index: int) -> None:
        if 0 <= index < len(self.notes):
            self.notes.pop(index)
        else:
            raise ValueError("Note not found.")

    def edit_note(
        self,
        index: int,
        new_text: str,
        new_tags: list[str] | None = None
    ) -> None:
        if 0 <= index < len(self.notes):
            self.notes[index].text = new_text
            self.notes[index].tags = new_tags or []
        else:
            raise ValueError("Note not found.")

    def add_address(self, address: str) -> None:
        self.address = Address(address)

    def edit_address(self, new_address: str) -> None:
        if self.address:
            self.address = Address(new_address)
        else:
            raise ValueError("Address not found.")

    def delete_address(self) -> None:
        if self.address:
            self.address = None
        else:
            raise ValueError("Address not found.")

    def __str__(self) -> str:
        phones = ", ".join(phone.value for phone in self.phones)

        email_str = (
            f", email: {self.email.value}"
            if self.email
            else ""
        )

        birthday_str = (
            f", birthday: {self.birthday}"
            if self.birthday
            else ""
        )

        address_str = (
            f", address: {self.address.value}"
            if self.address
            else ""
        )

        notes_str = ""

        if self.notes:
            notes = []

            for index, note in enumerate(self.notes, 1):
                tags = (
                    f" | Tags: {', '.join(note.tags)}"
                    if note.tags
                    else ""
                )

                notes.append(
                    f"{index}. {note.text}{tags}"
                )

            notes_str = ", notes: " + "; ".join(notes)

        return (
            f"Contact name: {self.name.value}, "
            f"phones: {phones}"
            f"{email_str}"
            f"{birthday_str}"
            f"{address_str}"
            f"{notes_str}"
        )