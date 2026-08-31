from datetime import datetime, timedelta

from models import Name, Note, Record

class AddressBook:
    def __init__(self) -> None:
        self.data: dict[str, Record] = {}

    def add_record(self, record: Record) -> None:
        self.data[record.name.value] = record

    def find(self, name: str) -> Record | None:
        return self.data.get(name)

    def get_record(self, name: str) -> Record:
        record = self.find(name)

        if record is None:
            raise ValueError("Contact not found.")

        return record

    def delete(self, name: str) -> None:
        if name not in self.data:
            raise ValueError("Contact not found.")

        del self.data[name]

    def get_upcoming_birthdays(
        self,
        days: int
    ) -> list[dict[str, str]]:
        today = datetime.today().date()
        end_date = today + timedelta(days=days)

        result = []

        for record in self.data.values():
            if record.birthday is None:
                continue

            try:
                birthday = record.birthday.value.replace(
                    year=today.year
                )
            except ValueError:
                birthday = record.birthday.value.replace(
                    year=today.year,
                    day=28
                )

            if birthday < today:
                try:
                    birthday = birthday.replace(
                        year=today.year + 1
                    )
                except ValueError:
                    birthday = birthday.replace(
                        year=today.year + 1,
                        day=28
                    )

            if today <= birthday <= end_date:
                result.append({
                    "name": record.name.value,
                    "birthday": birthday.strftime("%d.%m.%Y")
                })

        return result

    def search(self, query: str) -> list[Record]:
        query = query.lower()
        result = []

        for record in self.data.values():
            if (
                query in record.name.value.lower()
                or any(
                    query in phone.value
                    for phone in record.phones
                )
                or (
                    record.email
                    and query in record.email.value.lower()
                )
                or (
                    record.address
                    and query in record.address.value.lower()
                )
            ):
                result.append(record)

        return result

    def edit_name(
        self,
        old_name: str,
        new_name: str
    ) -> None:
        record = self.find(old_name)

        if record is None:
            raise ValueError("Contact not found.")

        if self.find(new_name):
            raise ValueError(
                "A contact with this name already exists."
            )

        record.name = Name(new_name)
        del self.data[old_name]
        self.data[new_name] = record

    def search_notes(
        self,
        query: str
    ) -> list[tuple[str, Note]]:
        query = query.lower()
        result = []

        for record in self.data.values():
            for note in record.notes:
                if (
                    query in note.text.lower()
                    or any(
                        query in tag.lower()
                        for tag in note.tags
                    )
                ):
                    result.append((record.name.value, note))

        return result

    def filter_notes_by_tag(
        self,
        tag: str
    ) -> list[tuple[str, Note]]:
        tag = tag.lower()
        result = []

        for record in self.data.values():
            for note in record.notes:
                if any(
                    tag == item.lower()
                    for item in note.tags
                ):
                    result.append((record.name.value, note))

        return result

    def sort_notes_by_tag(
        self
    ) -> list[tuple[str, Note]]:
        result = []

        for record in self.data.values():
            for note in record.notes:
                result.append((record.name.value, note))

        return sorted(
            result,
            key=lambda item: (
                item[1].tags[0].lower()
                if item[1].tags
                else ""
            )
        )

    def __str__(self) -> str:
        if not self.data:
            return "Address book is empty."

        return "\n".join(
            str(record)
            for record in self.data.values()
        )