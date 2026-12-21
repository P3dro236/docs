# Access rules

- The owner can read, change, share and delete a note.
- A person the note is shared with can only read it, and never sees who else can.
- For anyone else the note does not exist. The answer is the same as for an id that was never used, so nobody can find out which ids exist.
- Only `title` and `text` can be changed. A request that contains anything else is refused completely with `False`.
- `search(db, user, text)` returns the notes the user can read whose title or text contains the given text, ignoring upper and lower case. Same form and order as `list_notes`. An empty text finds nothing.
