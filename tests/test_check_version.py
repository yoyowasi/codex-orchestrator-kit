"""check_version.py: a change under plugins/ needs a higher version, compared in a throwaway git repository."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import check_version  # noqa: E402


class CheckVersionTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.git('init', '-q')
        self.write('src/manifest.toml', 'version = "2.9.0"\n')
        self.write('plugins/core/SKILL.md', 'old\n')
        self.write('docs/guide.md', 'old\n')
        self.commit()
        self.base = self.git('rev-parse', 'HEAD').strip()

    def git(self, *args):
        config = ['-c', 'user.name=t', '-c', 'user.email=t@example.com', '-c', 'commit.gpgsign=false', '-c', 'core.autocrlf=false']
        return subprocess.run(['git', *config, *args], cwd=self.root, check=True, capture_output=True, text=True).stdout

    def commit(self):
        self.git('add', '-A')
        self.git('commit', '-qm', 'change')

    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding='utf-8', newline='\n')

    def check(self):
        return check_version.check(self.root, self.base)

    def test_plugin_change_needs_a_higher_version(self):
        self.write('plugins/core/SKILL.md', 'new\n')
        self.assertIn('the version is still 2.9.0', self.check())  # before the commit
        self.commit()
        self.assertIn('First change: plugins/core/SKILL.md', self.check())
        self.write('src/manifest.toml', 'version = "2.10.0"\n')  # 10 > 9 as numbers, not as text
        self.assertIsNone(self.check())

    def test_new_and_deleted_plugin_files_count(self):
        self.write('plugins/core/agents/new.md', 'x\n')
        self.assertIn('plugins/core/agents/new.md', self.check())
        (self.root / 'plugins/core/agents/new.md').unlink()
        self.assertIsNone(self.check())
        (self.root / 'plugins/core/SKILL.md').unlink()
        self.assertIn('plugins/core/SKILL.md', self.check())

    def test_other_changes_need_no_version(self):
        self.write('docs/guide.md', 'new\n')
        self.commit()
        self.assertIsNone(self.check())

    def test_lower_version_is_refused(self):
        self.write('src/manifest.toml', 'version = "2.8.9"\n')
        self.assertIn('lower than 2.9.0', self.check())

    def test_main_keeps_failing_until_the_version_goes_up(self):
        def problem():
            return check_version.check(self.root, check_version.release_commit(self.root))
        main = self.git('rev-parse', '--abbrev-ref', 'HEAD').strip()
        self.git('switch', '-qc', 'release')  # a release that arrives through a merge commit
        self.write('src/manifest.toml', 'version = "3.0.0"\n')
        self.write('plugins/core/SKILL.md', 'three\n')
        self.commit()
        self.git('switch', '-q', main)
        self.git('merge', '-q', '--no-ff', '-m', 'merge release', 'release')
        self.assertEqual(check_version.release_commit(self.root), self.git('rev-parse', 'HEAD').strip())
        self.assertIsNone(problem())
        self.write('plugins/core/SKILL.md', 'changed without a bump\n')
        self.commit()
        self.assertIn('the version is still 3.0.0', problem())
        self.write('docs/guide.md', 'only docs\n')  # the next push changes no plugin, the gap is still there
        self.commit()
        self.assertIn('the version is still 3.0.0', problem())
        self.write('src/manifest.toml', 'version = "3.0.1"\n')
        self.commit()
        self.assertIsNone(problem())

    def released(self):
        """What CI runs on main, on a clean checkout."""
        self.assertEqual(self.git('status', '--porcelain'), '')
        with mock.patch.object(check_version, 'REPO', self.root), mock.patch('builtins.print') as output:
            return check_version.main([]), ' '.join(str(arg) for call in output.call_args_list for arg in call.args)

    def test_main_check_works_on_a_clean_checkout(self):
        self.assertEqual(self.released()[0], 0)
        self.write('plugins/core/SKILL.md', 'changed without a bump\n')
        self.commit()
        self.assertEqual(self.released()[0], 1)
        self.write('src/manifest.toml', 'version = "2.9.1"\n')
        self.commit()
        self.assertEqual(self.released()[0], 0)

    def test_an_old_branch_merged_after_the_release_does_not_count_as_a_release(self):
        main = self.git('rev-parse', '--abbrev-ref', 'HEAD').strip()
        self.git('switch', '-qc', 'old')  # starts before the release and changes a plugin without a bump
        self.write('plugins/core/old.md', 'x\n')
        self.commit()
        self.git('switch', '-q', main)
        self.write('src/manifest.toml', 'version = "3.0.0"\n')
        self.commit()
        self.git('merge', '-q', '--no-ff', '-m', 'merge old', 'old')
        code, said = self.released()
        self.assertEqual(code, 1)
        self.assertIn('the version is still 3.0.0', said)

    def test_other_manifest_edits_do_not_count_as_a_release(self):
        self.write('src/manifest.toml', 'version = "2.9.0"\ndescription = "new words"\n')
        self.write('plugins/core/SKILL.md', 'new words\n')
        self.commit()
        self.assertEqual(self.released()[0], 1)

    def test_shallow_clone_is_refused_instead_of_passing(self):
        self.write('plugins/core/SKILL.md', 'changed without a bump\n')
        self.commit()
        with tempfile.TemporaryDirectory() as folder:
            clone = Path(folder) / 'clone'
            self.git('clone', '-q', '--depth', '1', self.root.as_uri(), str(clone))
            with self.assertRaisesRegex(ValueError, 'shallow'):
                check_version.release_commit(clone)

    def test_exit_codes(self):
        with mock.patch.object(check_version, 'REPO', self.root), mock.patch('builtins.print'):
            self.assertEqual(check_version.main([self.base]), 0)
            self.write('plugins/core/SKILL.md', 'new\n')
            self.assertEqual(check_version.main([self.base]), 1)
            self.assertEqual(check_version.main([]), 1)  # without a base: the commit that set 2.9.0
            self.assertEqual(check_version.main(['no-such-commit']), 2)
            self.assertEqual(check_version.main(['0' * 40]), 2)
            self.assertEqual(check_version.main([self.base, self.base]), 2)
            self.write('src/manifest.toml', 'version = "next"\n')
            self.assertEqual(check_version.main([self.base]), 2)


if __name__ == '__main__':
    unittest.main()
