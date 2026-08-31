from commands import (
    add_contact,
    change_contact_name,
    change_contact_phone,
    delete_phone,
    delete_email,
    delete_contact,
    find_contact,
    add_address,
    change_address,
    delete_address,
    add_birthday,
    change_birthday,
    delete_birthday,
    show_birthdays,
    add_email,
    change_email,
    add_note,
    edit_note,
    delete_note,
    find_note,
    filter_notes_by_tag,
    sort_notes_by_tag
)
from difflib import get_close_matches
from storage import load_data, save_data

COMMANDS = [
    "hello",
    "add",
    "find",
    "all",
    "change-name",
    "change-phone",
    "delete-phone",
    "delete-contact",
    "add-email",
    "change-email",
    "delete-email",
    "add-address",
    "change-address",
    "delete-address",
    "add-birthday",
    "change-birthday",
    "delete-birthday",
    "show-birthdays",
    "add-note",
    "edit-note",
    "delete-note",
    "find-note",
    "filter-notes-by-tag",
    "sort-notes-by-tag",
]

def parse_input(user_input: str) -> tuple[str, list[str]]:
    cmd, *args = user_input.split()

    return cmd.lower(), args

def main():
    book = load_data()

    print("\nWelcome to the assistant bot!")

    try:
        while True:
            user_input = input("\nEnter a command: ")

            if not user_input:
                continue

            command, args = parse_input(user_input)

            if command in ["close", "exit"]:
                print("\nGood bye!")
                break

            elif command == "hello":
                print("\nHow can I help you?")
            
            elif command == "add":
                print("\n" + add_contact(args, book))
            
            elif command == "find":
                print("\n" + find_contact(args, book))

            elif command == "all":
                print("\n" + str(book))
        
            elif command == "change-name":
                print("\n" + change_contact_name(args, book))
        
            elif command == "change-phone":
                print("\n" + change_contact_phone(args, book))
                
            elif command == "delete-phone":
                print("\n" + delete_phone(args, book))
        
            elif command == "delete-email":
                print("\n" + delete_email(args, book))
        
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
        
            elif command == "sort-notes-by-tag":
                print("\n" + sort_notes_by_tag(args, book))

            else:
                suggestion = get_close_matches(command, COMMANDS, n=1, cutoff=0.6)

                if suggestion:
                    print(f"\nInvalid command. " f"Did you mean '{suggestion[0]}'?"
                    )
                else:
                    print("\nInvalid command.")

    except KeyboardInterrupt:
        print("\nGood bye!")
    finally:
        save_data(book)

if __name__ == "__main__":
    main()