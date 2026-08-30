--Опис:

Це проєкт в якому ми створили імітацію персонального помічника, в ньому можна створювати контакти й додавати різну інформацію як телефон, пошту, адресу, день народження та нотатки з тегами. Він також запам'ятовує ваши контакти при виході з програми.

--Команди:

```
add <name> <phone>
find <name, phone, email or address>
delete-contact <name>

change-name <old name> <new name>
change-phone <name> <old phone> <new phone>

add-email <name> <email>
change-email <name> <old email> <new email>

add-address <name> <address>
change-address <name> <new address>
delete-address <name>

add-birthday <name> <DD.MM.YYYY>
change-birthday <name> <DD.MM.YYYY>
delete-birthday <name>
show-birthdays <in amount of days>

add-note <name> <note text> [#tag]
find-note <text or #tag>
filter-notes-by-tag <#tag>
edit-note <name> <note number> <new text> [#tag]
delete-note <name> <note number>

close або exit - вийти з програми
```
