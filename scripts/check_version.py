"""Fail when the plugins changed but the release version did not go up.

Claude Code keeps an installed plugin on its cached copy until the `version` in plugin.json changes, so a
change merged under the old version never reaches plugin users.

  python scripts/check_version.py           # compare with the commit that set the current version (main)
  python scripts/check_version.py <base>    # compare with <base>, for example origin/main (a branch or pull request)

Compares the working tree with that commit. A branch must already contain <base>; CI checks the merge commit.
Exit codes: 0 fine, 1 the version must go up, 2 git or manifest error.
"""
from __future__ import annotations

from pathlib import Path
import re
import subprocess
import sys
import tomllib

REPO = Path(__file__).resolve().parents[1]
MANIFEST = 'src/manifest.toml'


def _git(root: Path, *args: str) -> str:
    result = subprocess.run(['git', *args], cwd=root, capture_output=True, text=True, encoding='utf-8')
    if result.returncode:
        raise ValueError(f'git {" ".join(args)}: {result.stderr.strip()}')
    return result.stdout


def _version(source: str, label: str) -> tuple[int, ...]:
    version = tomllib.loads(source).get('version')
    if not isinstance(version, str) or not re.fullmatch(r'\d+\.\d+\.\d+', version):
        raise ValueError(f'{label}: version {version!r} is not MAJOR.MINOR.PATCH')
    return tuple(int(part) for part in version.split('.'))


def release_commit(root: Path) -> str:
    """The commit on the main line that last changed the version. Later plugin changes need a new one, so a
    missed bump keeps failing on every push until the version goes up, not only on the push that missed it."""
    if _git(root, 'rev-parse', '--is-shallow-repository').strip() == 'true':
        # The oldest commit of a shallow clone looks as if it added the whole manifest, so it would pass for the release.
        raise ValueError('this clone is shallow; fetch the full history (git fetch --unshallow)')
    commit = _git(root, 'log', '--first-parent', '-m', '-1', '--format=%H', '-G^version = ', '--', MANIFEST).strip()
    if not commit:
        raise ValueError(f'no commit on this branch sets the version in {MANIFEST}')
    return commit


def check(root: Path, base: str) -> str | None:
    """Return what is wrong, or None."""
    try:
        _git(root, 'rev-parse', '--verify', '--quiet', f'{base}^{{commit}}')
    except ValueError:
        raise ValueError(f'{base} is not a commit in this clone; fetch it first') from None
    before = _version(_git(root, 'show', f'{base}:{MANIFEST}'), f'{base}:{MANIFEST}')
    now = _version((root / MANIFEST).read_text(encoding='utf-8'), MANIFEST)
    # New files count before they are committed too: `git diff` alone does not list untracked ones.
    changed = (_git(root, 'diff', '--name-only', base, '--', 'plugins')
               + _git(root, 'ls-files', '--others', '--exclude-standard', '--', 'plugins')).splitlines()
    old, new = ('.'.join(map(str, version)) for version in (before, now))
    if now < before:
        return f'{MANIFEST}: version {new} is lower than {old} in {base}.'
    if changed and now == before:
        return (f'{len(changed)} file(s) under plugins/ changed since {base[:12]}, but the version is still {old}, so '
                f'installed plugins would never get the change. Raise version in {MANIFEST}, add the release to '
                f'CHANGELOG.md and run python scripts/build.py. First change: {changed[0]}')
    return None


def main(argv=None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if len(args) > 1:
        print('usage: python scripts/check_version.py [base commit]', file=sys.stderr)
        return 2
    try:
        problem = check(REPO, args[0] if args else release_commit(REPO))
    except (OSError, ValueError) as error:  # tomllib.TOMLDecodeError is a ValueError
        print(f'Version check failed: {error}', file=sys.stderr)
        return 2
    print(problem or 'Version check passed.')
    return 1 if problem else 0


if __name__ == '__main__':
    raise SystemExit(main())
