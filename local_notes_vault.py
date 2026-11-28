"""Private, local SQLite notes with literal keyword search."""
from __future__ import annotations
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
import sqlite3

class Notes:
    def __init__(self,path:Path):
        self.path=path
        with self._db() as db: db.execute("CREATE TABLE IF NOT EXISTS notes(id INTEGER PRIMARY KEY, title TEXT NOT NULL, body TEXT NOT NULL, created_utc TEXT NOT NULL)")
    @contextmanager
    def _db(self):
        self.path.parent.mkdir(parents=True,exist_ok=True); con=sqlite3.connect(self.path); con.row_factory=sqlite3.Row
        try: yield con; con.commit()
        except Exception: con.rollback(); raise
        finally: con.close()
    def add(self,title:str,body:str)->dict:
        title,body=title.strip(),body.strip()
        if not title or not body: raise ValueError("title and body must not be empty")
        created=datetime.now(timezone.utc).isoformat()
        with self._db() as db:
            cur=db.execute("INSERT INTO notes(title,body,created_utc) VALUES(?,?,?)",(title,body,created))
            row=db.execute("SELECT * FROM notes WHERE id=?",(cur.lastrowid,)).fetchone(); return dict(row)
    def list(self)->list[dict]:
        with self._db() as db: return [dict(r) for r in db.execute("SELECT * FROM notes ORDER BY id")]
    def search(self,term:str)->list[dict]:
        term=term.strip()
        if not term: raise ValueError("search term must not be empty")
        pattern="%"+term.replace("\\","\\\\").replace("%","\\%").replace("_","\\_")+"%"
        with self._db() as db: return [dict(r) for r in db.execute("SELECT * FROM notes WHERE title LIKE ? ESCAPE '\\' OR body LIKE ? ESCAPE '\\' ORDER BY id",(pattern,pattern))]

def main():
    import argparse,json
    parser=argparse.ArgumentParser(description="Store and search notes in a local SQLite file.")
    parser.add_argument("--db",type=Path,default=Path.home()/".local-notes-vault.sqlite3")
    sub=parser.add_subparsers(dest="command",required=True)
    add=sub.add_parser("add"); add.add_argument("title"); add.add_argument("body")
    find=sub.add_parser("search"); find.add_argument("term")
    sub.add_parser("list")
    args=parser.parse_args(); notes=Notes(args.db)
    try: result=notes.add(args.title,args.body) if args.command=="add" else notes.search(args.term) if args.command=="search" else notes.list()
    except (OSError,ValueError) as exc: print(json.dumps({"ok":False,"error":str(exc)},ensure_ascii=False)); return 2
    print(json.dumps({"ok":True,"result":result},ensure_ascii=False,indent=2)); return 0

if __name__=="__main__": raise SystemExit(main())
