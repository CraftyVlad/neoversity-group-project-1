# Опис

Personal Assistant — це наш консольний персональний помічник для зберігання та організації контактної інформації та нотаток.

За допомогою програми можна створювати контакти та зберігати для них номер телефону та день народження.

Також можна створювати нотатки, додавати до них теги, редагувати та видаляти їх.

Дані зберігаються після виходу з програми та доступні після наступного запуску.

# Системні вимоги

- Python 3.10 або новіша версія
- Windows, macOS або Linux

# Встановлення

### Клонуйте репозиторій та перейдіть до папки проєкту:

git clone <repository-url>
cd neoversity-group-project-1

### Створіть віртуальне оточення:

python -m venv venv

### Активуйте віртуальне оточення.

Windows:

venv\Scripts\activate

macOS / Linux:

source venv/bin/activate

#### *Додаткові бібліотеки для роботи програми не потрібні, оскільки використовуються стандартні модулі Python.*

### Запуск

Для запуску програми виконайте:

python PersonalAssistant.py

# Команди

### 1. Контакти

```
add <name> <phone>
find <name, phone, email or address>
change-name <old name> <new name>
delete-contact <name>
change-phone <name> <old phone> <new phone>
delete-phone <name> <phone>
add-email <name> <email>
change-email <name> <old email> <new email>
delete-email <name> <email>
add-address <name> <address>
change-address <name> <new address>
delete-address <name>
```

### 2. Дні народження

```
add-birthday <name> <DD.MM.YYYY>
change-birthday <name> <DD.MM.YYYY>
delete-birthday <name>
show-birthdays <days>
```

### 3. Нотатки

```
add-note <note text> [#tag]
find-note <text or #tag>
edit-note <note number> <new text> [#tag]
delete-note <note number>
filter-notes-by-tag <#tag>
sort-notes-by-tag
```

### 4. Завершення роботи

```
close
exit
```

### Команди "close" та "exit" завершують роботу програми із збереженням даних.

## Після повторного запуску збережені контакти та нотатки залишаються доступними.
