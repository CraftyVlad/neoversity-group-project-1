import os
import pickle
from pathlib import Path
from address_book import AddressBook

DATA_FILE = Path.home() / "addressbook.pkl"

def save_data(
    book: AddressBook,
    filename: Path = DATA_FILE
) -> None:
    with open(filename, "wb") as file:
        pickle.dump(book, file)
        
def load_data(
    filename: Path = DATA_FILE
) -> AddressBook:
    try:
        with open(filename, "rb") as file:
            return pickle.load(file)
    except FileNotFoundError:
        return AddressBook()