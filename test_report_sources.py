"""Publishing keeps useful research outside the report without losing references."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from report_sources import clean_external_references,web_links


class ReportSourceTests(unittest.TestCase):
    def test_archive_external_links_keep_standards_statutes_and_images(self):
        text=('Text. [Výrobce](https://example.com/a_(b).pdf).\n\n'
              '[ČSN EN 12831-1](https://standard.example/12831)\n\n'
              '[NV č. 272/2011 Sb.](https://law.example/272)\n\n'
              '![Schéma](<src/moje schéma.svg>)\n')
        with TemporaryDirectory() as directory:
            archive=Path(directory)/'sources.md'
            result=clean_external_references(text,'VYT',archive)
            self.assertNotIn('example.com',result)
            self.assertIn('Text.\n',result)
            self.assertNotIn('Text..',result)
            self.assertNotIn('law.example',result)
            self.assertIn('[ČSN EN 12831-1](https://standard.example/12831)',result)
            self.assertIn('NV č. 272/2011 Sb.',result)
            self.assertIn('![Schéma](<src/moje schéma.svg>)',result)
            self.assertIn('https://example.com/a_(b).pdf',archive.read_text())
            before=archive.read_bytes()
            self.assertEqual(clean_external_references(result,'VYT',archive),result)
            self.assertEqual(archive.read_bytes(),before)

    def test_remove_empty_source_list_and_duplicate_urls(self):
        text='# Report\n\nText.\n\n## Podklady\n\n- [A](https://example.com/a)\n- [B](https://example.com/a)\n'
        with TemporaryDirectory() as directory:
            archive=Path(directory)/'sources.md'
            result=clean_external_references(text,'VYT',archive)
            self.assertNotIn('Podklady',result)
            self.assertEqual(len(list(web_links(archive.read_text()))),1)

    def test_inline_citation_punctuation_does_not_damage_numbers(self):
        text=('Výkon 0,60 kW. [A](https://example.com/a), '
              '[B](https://example.com/b). Další věta.\n'
              '[A](https://example.com/a), [B](https://example.com/b). Nový odstavec.\n')
        with TemporaryDirectory() as directory:
            result=clean_external_references(text,'VYT',Path(directory)/'sources.md')
            self.assertEqual(result,'Výkon 0,60 kW. Další věta.\nNový odstavec.\n')


if __name__=='__main__':unittest.main()
