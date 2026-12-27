"""Prüft das Projekt mit der erfundenen Beispielfamilie, ohne fremde Bibliotheken.

Aufruf: python3 -m unittest discover tests
Alles läuft in einer Kopie, eigene Daten werden weder gelesen noch verändert.
"""
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class ProjectTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.copy = Path(tmp.name) / "Ahnenbuch mit Leerzeichen"
        self.copy.mkdir()
        files = subprocess.run(["git", "-C", str(ROOT), "ls-files", "-z", "--cached", "--others", "--exclude-standard"], capture_output=True, check=True).stdout
        for name in filter(None, files.decode("utf-8").split("\0")):
            if (ROOT / name).is_file():
                (self.copy / name).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / name, self.copy / name)

    def run_script(self, *args, ok=True):
        done = subprocess.run([sys.executable, *args], cwd=self.copy, capture_output=True)
        text = (done.stdout + done.stderr).decode("utf-8")
        if ok:
            self.assertEqual(done.returncode, 0, text)
        return done.returncode, text

    def use_example_as_own(self):
        self.run_script("einrichten.py")
        shutil.copytree(self.copy / "beispiel" / "forschungsbuch", self.copy / "forschungsbuch", dirs_exist_ok=True)

    def test_example(self):
        self.run_script("ansicht/bauen.py", "--beispiel")
        page = (self.copy / "beispiel.html").read_text(encoding="utf-8")
        self.assertIn("Tannhuber", page)
        self.assertNotIn("/*DATEN*/null", page)
        self.assertNotIn("/*KARTE*/null", page)

    def test_assumed_places(self):
        sys.path.insert(0, str(self.copy / "ansicht"))
        self.addCleanup(sys.path.remove, str(self.copy / "ansicht"))
        self.addCleanup(sys.modules.pop, "bauen", None)
        import bauen
        person = lambda i: dict(id=i)
        event = lambda i, kind, date, place: dict(persons=[i], kind=kind, date=date, place=place)
        parent = lambda a, b, **more: dict(kind="parent", a=a, b=b, **more)
        data = dict(
            people=[person(i) for i in range(1, 11)],
            places=[dict(id="A", lat=1.0), dict(id="B", lat=2.0), dict(id="X", lat=None)],
            events=[event(1, "Tod", "1700", "B"), event(1, "Geburt", "1650", "A"), event(5, "Beruf", "", "X"), event(7, "Geburt", "1800", "X"), event(2, "Beruf", "1690", None)],
            relations=[parent(2, 1), parent(3, 2), dict(kind="spouse", a=1, b=4), parent(5, 1), parent(6, 1, role="stief"), parent(8, 7), parent(9, 1, guess=True)])
        found = {e["persons"][0]: (e["place"], e["assumed"], e["by"]) for e in bauen.assume_places(data)}
        # 2: Geburtsort des Kindes, der Beruf ohne Ort ändert nichts. 4: Partner. 3 (nur Vermutung), 5 (eigener Ort), 6 (Stiefkind), 8 (Lage unklar) und 9 (nur vermutet verbunden) bleiben ohne.
        self.assertEqual(found, {2: ("A", "kind", 1), 4: ("B", "partner", 1)})

    def test_family_records_count_as_documents(self):
        sys.path.insert(0, str(self.copy / "ansicht"))
        self.addCleanup(sys.path.remove, str(self.copy / "ansicht"))
        self.addCleanup(sys.modules.pop, "bauen", None)
        import bauen
        book = self.copy / "beispiel" / "forschungsbuch" / "research.db"
        # Ein Familienstammbuch zählt, ein Ahnenpass und ein Papier ohne Bild nicht
        for pages, image, level in (("Familienstammbuch, S. 10", "evidence/x.jpg", "beleg"), ("Ahnenpass, S. 9", "evidence/x.jpg", "familie"),
                                    ("Familienstammbuch, S. 10", None, "familie")):
            db = sqlite3.connect(book)
            person = db.execute("SELECT id FROM person ORDER BY id LIMIT 1").fetchone()[0]
            db.execute("UPDATE person SET origin='told by user', refuted=NULL WHERE id=?", (person,))
            db.execute("DELETE FROM proof")
            db.execute("UPDATE search SET refuted='x'")
            source = db.execute("SELECT id FROM source WHERE name=?", (bauen.FAMILY,)).fetchone()[0]
            question = db.execute("INSERT INTO question(person,text,status,created) VALUES(?,?,'open','2026')", (person, f"{pages}{image}")).lastrowid
            db.execute("INSERT INTO search(question,source,scope_key,pages,result,image,at) VALUES(?,?,?,?,'found',?,'2026')",
                       (question, source, f"{pages}{image}", pages, image))
            db.commit()
            db.close()
            data = bauen.load(book)[0]
            self.assertEqual(next(p["level"] for p in data["people"] if p["id"] == person), level, pages)

    def test_guessed_links(self):
        sys.path.insert(0, str(self.copy / "ansicht"))
        self.addCleanup(sys.path.remove, str(self.copy / "ansicht"))
        self.addCleanup(sys.modules.pop, "bauen", None)
        import bauen
        data = bauen.load(self.copy / "beispiel" / "forschungsbuch" / "research.db")[0]
        name = {p["id"]: p["name"] for p in data["people"]}
        # Nur die vermutete Verbindung selbst, unsichere ohne dieses Wort und belegte nicht
        self.assertEqual([(name[r["a"]], name[r["b"]]) for r in data["relations"] if r.get("guess")], [("Kilian Kipfelberger", "Korbinian Kipfelberger")])

    def test_index_is_no_document(self):
        sys.path.insert(0, str(self.copy / "ansicht"))
        self.addCleanup(sys.path.remove, str(self.copy / "ansicht"))
        self.addCleanup(sys.modules.pop, "bauen", None)
        import bauen
        for origin, level in (("Kirchenbuch, nur Index", "hinweis"), ("Taufbuch", "beleg"), ("Ahnenpass, beglaubigt; Index Standesamt", "amtlich"),
                              ("Geburtsurkunde; Kirchenbuch, nur Index", "beleg"),
                              ("Archion, Kirchenbücher Musterdorf", "beleg"), ("Taufeintrag des Sohnes, Musterdorf 1802", "beleg"),
                              ("Heiratsbuch Musterdorf, S. 4", "beleg"), ("Heiratsbuch Musterdorf, S. 4. Vermutung", "hinweis"),
                              ("Taufeintrag, nur Index", "hinweis")):
            self.assertEqual(bauen.origin_level(origin), level, origin)

    def test_register_level(self):
        sys.path.insert(0, str(self.copy / "ansicht"))
        self.addCleanup(sys.path.remove, str(self.copy / "ansicht"))
        self.addCleanup(sys.modules.pop, "bauen", None)
        import bauen
        folder = self.copy / "beispiel" / "forschungsbuch"
        head = "suche,was,bild,wo,bejaht\n"
        db = sqlite3.connect(folder / "research.db")
        number, person = db.execute("SELECT s.id, q.person FROM search s JOIN question q ON q.id=s.question JOIN index_kind k ON k.search=s.id").fetchone()
        relation = db.execute("SELECT id FROM relation WHERE kind='parent' AND a=?", (person,)).fetchone()[0]
        db.execute("INSERT INTO relproof VALUES(?,?,'2026')", (relation, number))
        db.commit()

        def state(yes="2026-12-26", kind="register", seen="index", origin="Fremder Stammbaum", search=number):
            db.execute("UPDATE index_kind SET kind=?", (kind,))
            db.execute("UPDATE proof SET seen=? WHERE id=?", (seen, number))
            db.execute("UPDATE person SET origin=? WHERE id=?", (origin, person))
            db.commit()
            (folder / "register.csv").write_text(f"{head}{search},Taufe,Bild 12,Lesesaal,{yes}\n", encoding="utf-8")
            data = bauen.load(folder / "research.db")[0]
            level = next(p["level"] for p in data["people"] if p["id"] == person)
            linked = next(r["level"] for r in data["relations"] if r["kind"] == "parent" and r["a"] == person)
            return level, linked, len(data["pending"]), len(data["registerOdd"])

        self.assertEqual(state(), ("register", "register", 1, 0))
        self.assertEqual(state(yes=""), ("hinweis", "hinweis", 1, 0))
        self.assertEqual(state(kind="tree"), ("hinweis", "hinweis", 0, 1))
        self.assertEqual(state(seen="original"), ("beleg", "beleg", 0, 0))
        self.assertEqual(state(origin="Ahnenpass, amtlich beglaubigt")[0], "amtlich")
        self.assertEqual(state(origin="told by family")[0], "register")
        self.assertEqual(state(search=9999), ("hinweis", "hinweis", 0, 1))
        db.close()

    def test_known_in_person(self):
        sys.path.insert(0, str(self.copy / "ansicht"))
        self.addCleanup(sys.path.remove, str(self.copy / "ansicht"))
        self.addCleanup(sys.modules.pop, "bauen", None)
        import bauen
        folder = self.copy / "beispiel" / "forschungsbuch"

        def state(line, **person):
            (folder / "bekannt.csv").write_text(f"person,zu,von,bejaht\n{line}\n", encoding="utf-8")
            data = dict(people=[dict(dict(id=i, name=f"P{i}", birth="", birthPlace="", death="", deathPlace="", origin="told by family", level="familie"), **person) for i in (1, 2)],
                        relations=[dict(kind="parent", a=2, b=1, origin=person.get("origin", "told by family"), level="familie")])
            wrong, waiting = bauen.read_known(folder, data)
            return data["people"][1]["level"], data["relations"][0]["level"], len(wrong), waiting

        self.assertEqual(state("2,,1,2026-12-26"), ("bekannt", "familie", 0, 0))
        self.assertEqual(state("2,1,Tante Erna,2026-12-26"), ("familie", "bekannt", 0, 0))
        self.assertEqual(state("1,2,1,2026-12-26"), ("familie", "bekannt", 0, 0))
        self.assertEqual(state("2,1,1,"), ("familie", "familie", 0, 1))                  # noch kein Ja
        self.assertEqual(state("2,1,,2026-12-26"), ("familie", "familie", 1, 0))         # niemand genannt
        self.assertEqual(state("2,9,1,2026-12-26"), ("familie", "familie", 1, 0))
        self.assertEqual(state("2,,1,2026-12-26", level="beleg")[0], "beleg")
        self.assertEqual(state("2,,1,2026-12-26", birth="1900?", level="hinweis")[0], "hinweis")
        self.assertEqual(state("2,1,1,2026-12-26", origin="nicht amtlich")[1], "familie")

    def test_lives(self):
        sys.path.insert(0, str(self.copy / "ansicht"))
        self.addCleanup(sys.path.remove, str(self.copy / "ansicht"))
        self.addCleanup(sys.modules.pop, "bauen", None)
        import bauen
        book = self.copy / "beispiel" / "forschungsbuch"
        shutil.rmtree(book / "leben", ignore_errors=True)
        (book / "leben").mkdir()

        def page(file, *persons):
            return dict(file=file, title=file, persons=list(persons), image=True, href=file)

        def build(text, name="1.md"):
            head = "person: Anna Beispiel"                                                # ein gemeinsamer Name reicht
            text = text.replace("---\n", f"---\n{head}\n", 1) if text.startswith("---") else f"---\n{head}\n---\n{text}"
            (book / "leben" / name).write_text(text, encoding="utf-8")
            data = dict(people=[dict(id=1, name="Anna Muster"), dict(id=2, name="Karl Muster")], places=[dict(id="O001")], documents=[dict(key="a", pages=[page("x/1900_brief_a.jpg", 1, 2), page("x/1900_portraet_b.jpg", 2)])])
            wrong = bauen.read_lives(book, data, {7: dict(text="Archiv", link=None)}, [dict(pages=[page("x/geheim.jpg", 1)])])
            (book / "leben" / name).unlink()
            return data["lives"], wrong

        lives, wrong = build("---\nsatz: Ein Satz: kurz\n---\nText.[^x/1900_brief_a.jpg] Mehr.[^Suche 7] Noch.[^x/1900_brief_a.jpg]\n\n"
                             "![Bild](x/1900_portraet_b.jpg 10% 0% 50% 100%)\n\n## Titel\n")
        self.assertEqual(wrong, [])
        self.assertEqual(lives["1"]["satz"], "Ein Satz: kurz")
        self.assertEqual(lives["1"]["blocks"], [dict(text="Text.[[1]] Mehr.[[2]] Noch.[[1]]"), dict(title="Titel")])
        self.assertEqual([s.get("doc") for s in lives["1"]["sources"]], ["a", None])
        self.assertEqual(lives["1"]["image"]["box"], [10, 0, 50, 100])
        self.assertEqual(lives["2"]["image"]["page"], 1)                                 # Bildnis findet sich von selbst
        self.assertNotIn("1", build("Aus einem Brief.[^x/geheim.jpg]")[0])               # Vertrauliches bleibt draußen
        for text, name in (("Text.[^Suche 99]", "1.md"), ("Text.[^x/fehlt.jpg]", "1.md"), ("![B](x/fehlt.jpg)", "1.md"), ("Text.", "99.md")):
            self.assertEqual(len(build(text, name)[1]), 1, text)
        # Verweise: gültige bleiben, von kaputten bleibt der Text. Umgezogene Dateien findet der Dateiname
        lives, wrong = build("[Karl](person:2), [Ort](ort:O001), [Wiki](https://example.org/A_(B)), [Weg](person:9), [Fort](ort:O9).[^alt/1900_brief_a.jpg]")
        self.assertEqual(lives["1"]["blocks"][0]["text"], "[Karl](person:2), [Ort](ort:O001), [Wiki](https://example.org/A_(B)), Weg, Fort.[[1]]")
        self.assertEqual(lives["1"]["sources"][0]["doc"], "a")
        self.assertEqual(len(wrong), 2)
        # Reiter Geschichten: genug eigener Text, oder die Kopfzeile bestimmt es
        long = "wort " * bauen.STORY
        for text, story in (("Kurz.", False), (long + "[^Suche 7]", True), ("wort " * (bauen.STORY - 1) + "[^Suche 7]\n\n## Titel zählt nicht", False),
                            ("---\ngeschichte: ja\n---\nKurz.", True), ("---\ngeschichte: nein\n---\n" + long, False), ("---\ngeschichte: ja\n---\n", False)):
            self.assertEqual(build(text)[0]["1"]["story"], story, text[:40])
        self.assertNotIn("story", build("Kurz.")[0]["2"])                                # nur ein Bildnis ist keine Geschichte
        self.assertNotIn("1", self.foreign(bauen, book))

    def foreign(self, bauen, book):
        """Text mit dem Namen einer anderen Person darf nicht erscheinen."""
        (book / "leben" / "1.md").write_text("---\nperson: Otto Fremd\n---\nText.", encoding="utf-8")
        data = dict(people=[dict(id=1, name="Anna Muster")], documents=[])
        self.assertEqual(len(bauen.read_lives(book, data, {}, [])), 1)
        return data["lives"]

    def test_living(self):
        """Ohne Sterbetag gilt nur als vielleicht lebend, wer jung genug ist."""
        for folder in ("ansicht", "werkzeuge"):
            sys.path.insert(0, str(self.copy / folder))
            self.addCleanup(sys.path.remove, str(self.copy / folder))
        for name in ("bauen", "leben"):
            self.addCleanup(sys.modules.pop, name, None)
        import leben
        born = {1: "1990", 2: "1780", 3: None, 4: None, 5: "bef 1790", 6: "1990"}
        people = [dict(id=i, birth=b, dead=i == 6) for i, b in born.items()]
        self.assertEqual(leben.living(dict(people=people, relations=[dict(kind="parent", a=3, b=2)])), {1, 4})

    def test_pages_switch(self):
        sys.path.insert(0, str(self.copy / "ansicht"))
        self.addCleanup(sys.path.remove, str(self.copy / "ansicht"))
        self.addCleanup(sys.modules.pop, "bauen", None)
        import bauen
        rules = self.copy / "AGENTS.local.md"
        self.assertFalse(bauen.wants_pages(self.copy))
        for line, on in (("Personenseiten: ja", True), ("- Personenseiten: ja, auch Suche", True), ("Personenseiten: nein", False), ("Hier steht nichts", False)):
            rules.write_text(f"# Regeln\n{line}\n", encoding="utf-8")
            self.assertEqual(bauen.wants_pages(self.copy), on, line)
        rules.unlink()

    def test_setup_keeps_existing_files(self):
        self.run_script("einrichten.py")
        note = self.copy / "STAND.md"
        note.write_text("Meins", encoding="utf-8")
        self.run_script("einrichten.py")
        self.assertEqual(note.read_text(encoding="utf-8"), "Meins")

    def test_own_book(self):
        self.use_example_as_own()
        self.run_script("ansicht/bauen.py")
        self.assertIn("Tannhuber", (self.copy / "stammbaum.html").read_text(encoding="utf-8"))

    def test_missing_book_is_explained(self):
        code, text = self.run_script("ansicht/bauen.py", ok=False)
        self.assertNotEqual(code, 0)
        self.assertIn("Forschungsbuch nicht gefunden", text)

    def test_open_chooses_family(self):
        sys.path.insert(0, str(self.copy / "ansicht"))
        self.addCleanup(sys.path.remove, str(self.copy / "ansicht"))
        self.addCleanup(sys.modules.pop, "bauen", None)
        import bauen
        book = self.copy / "forschungsbuch" / "research.db"
        self.assertFalse(bauen.has_people(book))
        self.use_example_as_own()
        self.assertTrue(bauen.has_people(book))

    def test_private_extra_runs(self):
        self.use_example_as_own()
        (self.copy / "eigenes").mkdir(exist_ok=True)
        (self.copy / "eigenes" / "nach_dem_bauen.py").write_text("from pathlib import Path\nPath('zusatz.txt').write_text('ja')\n", encoding="utf-8")
        self.run_script("ansicht/bauen.py")
        self.assertTrue((self.copy / "zusatz.txt").is_file())

    def test_privacy_check(self):
        text = self.copy / "text.txt"
        text.write_text("Schöne Karte → gut", encoding="utf-8")
        self.run_script("werkzeuge/privat_pruefen.py", "--text", str(text))
        text.write_text("Bitte an jemand" + "@" + "beispielfamilie.at schreiben", encoding="utf-8")
        code, _ = self.run_script("werkzeuge/privat_pruefen.py", "--text", str(text), ok=False)
        self.assertNotEqual(code, 0)

    def test_links_between_files(self):
        for page in self.copy.rglob("*.md"):
            if page.parent.name == "leben":                              # Pfade gelten dort ab unterlagen/, das prüft bauen.py
                continue
            for link in re.findall(r"\]\((?!https?:|#|mailto:)([^)\s]+)\)", re.sub(r"```.*?```|`[^`\n]*`", "", page.read_text(encoding="utf-8"), flags=re.S)):
                self.assertTrue((page.parent / link.split("#")[0]).exists(), f"{page.name}: {link}")


if __name__ == "__main__":
    unittest.main()
