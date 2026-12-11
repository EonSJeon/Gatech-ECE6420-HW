"""Protect the user's consolidated Overleaf report during evidence refreshes."""
from pathlib import Path
import hashlib
import json
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import build_cadence_tex as builder
from package_overleaf_source import collect_source


class SingleFileReportTests(unittest.TestCase):
    def test_evidence_refresh_preserves_user_report_and_does_not_create_includes(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp)
            source = output / 'report.tex'
            original = b'User-edited report.\n% Preserve this discussion.\n'
            source.write_bytes(original)
            with patch.object(builder, 'report_document', side_effect=AssertionError('Would overwrite user edits')):
                self.assertEqual(builder.write_report(output, {}), source)
            self.assertEqual(source.read_bytes(), original)
            self.assertEqual({p.name for p in output.iterdir()}, {'report.tex'})

    def test_only_explicit_refresh_replaces_the_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp)
            source = output / 'report.tex'
            source.write_text('User source\n')
            with patch.object(builder, 'report_document', return_value='Reviewed replacement\n'):
                builder.write_report(output, {}, refresh=True)
            self.assertEqual(source.read_text(), 'Reviewed replacement\n')

    def test_packaging_resolves_report_assets_without_legacy_entry_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp).resolve()
            (source / 'figures').mkdir()
            image = source / 'figures' / 'active.png'
            image.write_bytes(b'\x89PNG\r\n\x1a\nfixture')
            (source / 'report.tex').write_text(
                '\\documentclass{IEEEtran}\n\\begin{document}\n'
                '\\includegraphics{figures/active.png}\n\\end{document}\n')
            (source / 'README.md').write_text('Compile report.tex.\n')
            cls = source / 'IEEEtran.cls'
            cls.write_text('Unchanged class fixture\n')
            digest = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
            (source / 'build_manifest.json').write_text(json.dumps({
                'origin': 'verified_cadence_ade_gui_tex_source', 'compiled_pdf': False,
                'figures': {'active.png': {'sha256': digest(image)}},
                'document_class': {'path': 'IEEEtran.cls', 'sha256': digest(cls)},
            }))
            files = {p.relative_to(source).as_posix() for p in collect_source(source)}
            self.assertEqual(files, {'report.tex', 'README.md', 'build_manifest.json', 'IEEEtran.cls', 'figures/active.png'})

    def test_packaging_includes_verified_bibliography_and_rejects_escape_or_changed_content(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp).resolve()
            report = source / 'report.tex'
            report.write_text('\\bibliographystyle{IEEEtran}\n\\bibliography{refs}\n')
            (source / 'README.md').write_text('Compile report.tex.\n')
            cls = source / 'IEEEtran.cls'
            cls.write_text('Class fixture\n')
            refs = source / 'refs.bib'
            refs.write_text('@book{razavi_rf_2012, title={RF Microelectronics}}\n')
            # The user-supplied export is preserved locally but is not a report dependency.
            (source / 'export-data.bib').write_text('Unreferenced user export\n')
            digest = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
            (source / 'build_manifest.json').write_text(json.dumps({
                'origin': 'verified_cadence_ade_gui_tex_source', 'compiled_pdf': False,
                'document_class': {'path': 'IEEEtran.cls', 'sha256': digest(cls)},
                'bibliography': {'path': 'refs.bib', 'sha256': digest(refs)},
            }))
            self.assertEqual({p.name for p in collect_source(source)},
                             {'report.tex', 'README.md', 'build_manifest.json', 'IEEEtran.cls', 'refs.bib'})
            report.write_text('\\nobibliography{refs}\n\\footnote{\\bibentry{razavi_rf_2012}}\n')
            self.assertIn(refs, collect_source(source))
            refs.write_text('Changed bibliography\n')
            with self.assertRaisesRegex(ValueError, 'Bibliography differs'):
                collect_source(source)
            report.write_text('\\bibliography{../outside}\n')
            with self.assertRaisesRegex(ValueError, 'escapes project'):
                collect_source(source)


if __name__ == '__main__':
    unittest.main()
