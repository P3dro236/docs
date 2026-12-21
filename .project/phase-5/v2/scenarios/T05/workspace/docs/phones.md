# Phones (version 3)

Table `contact_phones` with `contact_id`, `position` and `number`.

- `contacts.phone` can hold several numbers separated by commas. Spaces around a number are not part of it. Empty pieces are ignored.
- `position` starts at 1 for each contact and follows the order of the text. A number repeated for the same contact is stored once, at its first place, and leaves no gap.
- A number has at most 15 characters. The table must reject longer ones. Old data with a longer number makes the migration fail.
- A phone always belongs to an existing contact.
- After the migration `contacts` has no `phone` column. Nothing else about the contacts changes.
