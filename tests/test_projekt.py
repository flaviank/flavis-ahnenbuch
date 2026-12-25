"""Prüft das Projekt mit der erfundenen Beispielfamilie, ohne fremde Bibliotheken.

Aufruf: python3 -m unittest discover tests
Alles läuft in einer Kopie, eigene Daten werden weder gelesen noch verändert.
"""
import re
import shutil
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
            for link in re.findall(r"\]\((?!https?:|#|mailto:)([^)\s]+)\)", page.read_text(encoding="utf-8")):
                self.assertTrue((page.parent / link.split("#")[0]).exists(), f"{page.name}: {link}")


if __name__ == "__main__":
    unittest.main()
