import tempfile
import unittest
from pathlib import Path
from local_notes_vault import Notes

class NoteTests(unittest.TestCase):
    def setUp(self): self.tmp=tempfile.TemporaryDirectory(); self.notes=Notes(Path(self.tmp.name)/"notes.sqlite3")
    def tearDown(self): self.tmp.cleanup()
    def test_add_and_persist(self):
        row=self.notes.add("Trip plan","Book the train"); self.assertEqual(self.notes.list(),[row])
    def test_search_title_and_body(self):
        self.notes.add("Recipes","Soup with beans"); self.notes.add("Travel","Book a train")
        self.assertEqual([r["title"] for r in self.notes.search("train")],["Travel"])
    def test_case_insensitive_search(self): self.notes.add("Python","SQLite notes"); self.assertEqual(len(self.notes.search("sqlite")),1)
    def test_search_literal_percent(self):
        self.notes.add("100%", "goal")
        self.assertEqual(len(self.notes.search("%")),1)
    def test_search_literal_underscore(self):
        self.notes.add("snake_case", "identifier")
        self.assertEqual(len(self.notes.search("_")),1)
    def test_blank_title_rejected(self):
        with self.assertRaises(ValueError): self.notes.add(" ","body")
    def test_blank_body_rejected(self):
        with self.assertRaises(ValueError): self.notes.add("title"," ")
    def test_blank_search_rejected(self):
        with self.assertRaises(ValueError): self.notes.search(" ")
    def test_query_text_is_not_sql(self):
        self.notes.add("safe","ordinary text")
        self.assertEqual(self.notes.search("%' OR 1=1 --"),[])
    def test_database_reopens(self):
        self.notes.add("A","B"); self.assertEqual(len(Notes(self.notes.path).list()),1)

if __name__=="__main__": unittest.main()
