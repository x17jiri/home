"""Archive the entire official folder and replace older archives completely."""
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile


class OfficialZipTests(unittest.TestCase):
    def test_entire_folder_is_archived_and_old_entries_are_removed(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            shutil.copyfile(Path(__file__).with_name('zip.sh'), root/'zip.sh')
            report = root/'official/SO01/Report.pdf'
            report.parent.mkdir(parents=True)
            report.write_bytes(b'PDF')
            source = report.parent/'src/Report.md'
            source.parent.mkdir()
            source.write_text('Source')
            (root/'official/IS01/src').mkdir(parents=True)
            (root/'official/IS01/src/.gitkeep').touch()
            (root/'build').mkdir()
            (root/'build/cache.svg').write_text('cache')
            with ZipFile(root/'official.zip', 'w') as archive:
                archive.writestr('obsolete.pdf', b'old')
            # Run from outside the script's directory.
            subprocess.run(['bash', str(root/'zip.sh')], cwd='/tmp', check=True, capture_output=True)
            with ZipFile(root/'official.zip') as archive:
                names = archive.namelist()
                self.assertIn('official/SO01/Report.pdf', names)
                self.assertIn('official/SO01/src/Report.md', names)
                self.assertIn('official/IS01/src/', names)
                self.assertNotIn('obsolete.pdf', names)
                self.assertIn('official/IS01/src/.gitkeep', names)
                self.assertFalse(any('build/' in name for name in names))


if __name__ == '__main__':
    unittest.main()
