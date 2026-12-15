"""Whole-project publication without running Blender or rewriting report text."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import unittest
import json

import project_build as build
from project_documents import DRAWINGS


class ProjectBuildTests(unittest.TestCase):
    def source(self, root, name='report'):
        path = root/'official'/'SO01'/'src'/(name+'.md')
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text('# Report\n\nManually maintained text.\n')
        return path

    def test_discovers_official_reports_and_rejects_output_collisions(self):
        with TemporaryDirectory() as directory:
            root=Path(directory);source=self.source(root)
            (root/'TODO.md').write_text('Internal')
            self.assertEqual(build.report_sources(root/'official'),[source])
            (source.parent.parent/'report.md').write_text('Duplicate')
            with self.assertRaisesRegex(ValueError,'Two Markdown sources'):
                build.report_sources(root/'official')

    def test_export_preserves_manual_text_and_publishes_outside_src(self):
        with TemporaryDirectory() as directory:
            root=Path(directory);source=self.source(root);before=source.read_bytes()
            with patch('pdf_utils.markdown_to_pdf') as render:
                successes,errors=build.publish_reports(root/'official')
            self.assertFalse(errors)
            self.assertEqual(source.read_bytes(),before)
            render.assert_called_once_with(source,source.parent.parent/'report.pdf')
            self.assertEqual(successes,[str(source.parent.parent/'report.pdf')])

    def test_preserves_structural_report_formats_without_calling_publishers(self):
        import foundation_report,roof_report,ring_beam_report,lintel_report
        for stem,(module,attribute,margin) in build.REPORT_FORMATS.items():
            options=build.render_options(Path(stem+'.md'))
            self.assertEqual(options['margin'],margin)
            self.assertEqual(options['extra_css'],getattr(__import__(module),attribute))
        self.assertEqual(build.render_options(Path('A. Průvodní list.md')),{})

    def test_all_builds_model_once_then_extra_drawings_then_existing_reports(self):
        with TemporaryDirectory() as directory:
            root=Path(directory);source=self.source(root)
            events=[]
            with patch('project_build.check_drawing_dependencies'),\
                 patch('pdf_utils._load_pdf_libraries'),patch('project_build.shutil.which',return_value='/usr/bin/inkscape'),\
                 patch('project_build.subprocess.run',side_effect=lambda *a,**k:events.append('model')) as worker,\
                 patch('project_build.publish_extra_drawings',side_effect=lambda:(events.append('extra') or ['extra'],[])),\
                 patch('project_build.publish_reports',side_effect=lambda p:(events.append('reports') or ['report'],[])):
                self.assertEqual(build.run(root=root),0)
            command=worker.call_args.args[0]
            self.assertEqual(command[1],str(root/'house2.py'))
            self.assertEqual(command[2:],list(DRAWINGS))
            self.assertNotIn('all',command)
            self.assertEqual(events,['model','extra','reports'])
            manifest=json.loads((root/'build/house2/all-publication.json').read_text())
            self.assertTrue(manifest['report_sources_unchanged'])
            self.assertEqual(source.read_text(),'# Report\n\nManually maintained text.\n')

    def test_dry_run_does_not_invoke_any_render_or_create_manifest(self):
        with TemporaryDirectory() as directory:
            root=Path(directory);self.source(root)
            with patch('project_build.check_drawing_dependencies') as dependencies,\
                 patch('project_build.subprocess.run') as worker,patch('project_build.publish_reports') as reports:
                self.assertEqual(build.run(root=root,dry_run=True),0)
            dependencies.assert_not_called()
            worker.assert_not_called();reports.assert_not_called()
            self.assertFalse((root/'build').exists())

    def test_failed_report_does_not_stop_other_reports_and_returns_error(self):
        with TemporaryDirectory() as directory:
            root=Path(directory);self.source(root,'bad');self.source(root,'good')
            def render(source,output,**kwargs):
                if source.stem=='bad':raise RuntimeError('Bad input')
            with patch('pdf_utils.markdown_to_pdf',side_effect=render):
                successes,errors=build.publish_reports(root/'official')
            self.assertEqual(len(successes),1);self.assertEqual(len(errors),1)
            with patch('pdf_utils._load_pdf_libraries'),patch('project_build.publish_reports',return_value=(successes,errors)):
                self.assertEqual(build.run(root=root,drawings=False),1)

    def test_fire_drawings_are_refreshed_without_rewriting_reports(self):
        fire=next(row for row in build.EXTRA_DRAWINGS if row[0]=='pbr_distances')
        self.assertEqual(fire[2],{'write_reports':False})
        self.assertEqual(len(build.EXTRA_DRAWINGS)+len(DRAWINGS),39)

    def test_preflight_names_missing_packages_and_current_interpreter(self):
        def dependency(module):
            if module in ('pyproj', 'shapefile', 'ezdgn'):
                raise ModuleNotFoundError(f"No module named '{module}'")
        with patch('project_build.import_module',side_effect=dependency):
            with self.assertRaises(RuntimeError) as failure:
                build.check_drawing_dependencies()
        message=str(failure.exception)
        for package in ('pyproj', 'pyshp', 'ezdgn'):
            self.assertIn(package+':',message)
        self.assertIn(build.sys.executable,message)
        self.assertIn('requirements-all.txt',message)

    def test_missing_drawing_dependency_stops_before_model_worker(self):
        with TemporaryDirectory() as directory:
            with patch('project_build.check_drawing_dependencies',side_effect=RuntimeError('Missing pyproj')),\
                 patch('project_build.subprocess.run') as worker:
                with self.assertRaisesRegex(RuntimeError,'Missing pyproj'):
                    build.run(root=Path(directory))
            worker.assert_not_called()

    def test_reports_only_does_not_require_cadastral_dependencies(self):
        with TemporaryDirectory() as directory:
            with patch('project_build.check_drawing_dependencies') as dependencies,\
                 patch('project_build.publish_reports',return_value=([],[])):
                self.assertEqual(build.run(root=Path(directory),drawings=False),0)
            dependencies.assert_not_called()

if __name__=='__main__':unittest.main()
