# Local Notes Vault

Keep notes in a local SQLite database and search title/body text with a literal keyword. Queries are parameterized and wildcard characters are escaped. No account or network service is used.

```powershell
py -3.12 .\local_notes_vault.py add "Trip plan" "Book the train"
py -3.12 .\local_notes_vault.py search train
py -3.12 .\local_notes_vault.py list
py -3.12 -m unittest discover -s tests -v
```

The default database is `~/.local-notes-vault.sqlite3`. Select another path with `--db` before the command. The database is not encrypted; choose an appropriate local folder for private notes.
