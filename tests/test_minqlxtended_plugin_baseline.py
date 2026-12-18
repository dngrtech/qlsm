"""The vendored minqlxtended plugin baseline must match its manifest exactly.

A plugin file that drifts from the manifest is a plugin nobody can diff against
upstream, which is the whole point of pinning a commit.
"""
import json
import os

import pytest

from ui.plugin_compat import baseline_digest

BASELINE_DIR = os.path.join('ql-assets', 'data', 'minqlxtended-plugins')
MANIFEST_PATH = os.path.join(BASELINE_DIR, 'manifest.json')

UPSTREAM_COMMIT = 'd93a3ce758bac650ad1b00ff4850f06873c914a9'
UPSTREAM_REPO = 'https://github.com/tjone270/minqlxtended-plugins'

# The 33 baseline plugins plus match_demos.py from 3780c313. Listed rather than
# globbed so an accidental deletion fails loudly instead of silently shrinking
# the baseline.
UPSTREAM_PLUGINS = [
    'aliases.py', 'balance.py', 'ban.py', 'branding.py', 'clan.py',
    'custom_votes.py', 'dictionary.py', 'docs.py', 'essentials.py', 'fun.py',
    'infectedmm.py', 'lan.py', 'last_in.py', 'leaverban.py', 'log.py',
    'maptools.py', 'match_demos.py', 'motd.py', 'names.py', 'permission.py', 'plugin_manager.py',
    'pummel.py', 'queue.py', 'raw.py', 'scores.py', 'silence.py', 'solorace.py',
    'stats.py', 'sv_fps.py', 'untracked.py', 'votecommands.py', 'votestats.py',
    'vpnblock.py', 'workshop.py',
]


# QLSM's own plugins, ported to the minqlxtended API. Not upstream, so a diff against
# the pinned upstream commit must skip them. Listed rather than derived from the
# manifest, so that a port silently reclassified as upstream fails here.
QLSM_PLUGINS = [
    'commands.py', 'lgacc.py', 'myFun.py', 'player_info.py', 'reset_acc.py', 'serverchecker.py',
    'specqueue.py', 'suppress_join_msg.py',
]


@pytest.fixture(scope='module')
def manifest():
    with open(MANIFEST_PATH, 'r', encoding='utf-8') as handle:
        return json.load(handle)


def test_manifest_pins_the_upstream_commit(manifest):
    assert manifest['upstream']['repo'] == UPSTREAM_REPO
    assert manifest['upstream']['commit'] == UPSTREAM_COMMIT


def test_every_upstream_plugin_is_vendored():
    missing = [name for name in UPSTREAM_PLUGINS
               if not os.path.isfile(os.path.join(BASELINE_DIR, name))]
    assert missing == [], f"missing vendored plugins: {missing}"


def test_manifest_covers_every_python_file_in_the_directory(manifest):
    on_disk = {name for name in os.listdir(BASELINE_DIR) if name.endswith('.py')}
    assert on_disk == set(manifest['files']), (
        "manifest.json and the directory disagree; regenerate it "
        "(see ql-assets/data/minqlxtended-plugins/README.md)"
    )


def test_every_manifest_hash_matches_the_file_on_disk(manifest):
    """Hashing goes through baseline_digest, the same rule the generator and
    the compatibility gate use -- not a local raw-byte hash. This baseline
    happens to have zero CRLF files today, so a raw-byte hash agrees with
    baseline_digest by luck alone; the two rules would silently diverge the
    moment a CRLF file was vendored in, and this test would flag the wrong
    component (the file, not the hashing rule) as broken. See
    ui.plugin_compat.baseline_digest for why the normalisation exists at all.
    """
    mismatched = []
    for name, entry in manifest['files'].items():
        with open(os.path.join(BASELINE_DIR, name), 'r', encoding='utf-8') as handle:
            text = handle.read()
        if baseline_digest(text) != entry['sha256']:
            mismatched.append(name)
    assert mismatched == [], f"sha256 drift: {mismatched}"


def test_upstream_files_are_marked_upstream(manifest):
    for name in UPSTREAM_PLUGINS:
        assert manifest['files'][name]['origin'] == 'upstream', name


def test_no_baseline_plugin_imports_minqlx():
    """A file importing `minqlx` on this runtime fails to load, loudly.

    Matching the bare module name rather than the substring: `minqlxtended`
    contains `minqlx`, so a substring check would flag every correct file.
    """
    offenders = []
    for name in os.listdir(BASELINE_DIR):
        if not name.endswith('.py'):
            continue
        with open(os.path.join(BASELINE_DIR, name), 'r', encoding='utf-8') as handle:
            for lineno, line in enumerate(handle, 1):
                stripped = line.strip()
                if stripped.startswith('import minqlx ') or stripped == 'import minqlx':
                    offenders.append(f"{name}:{lineno}")
                elif stripped.startswith('from minqlx ') or stripped.startswith('from minqlx.'):
                    offenders.append(f"{name}:{lineno}")
    assert offenders == [], f"minqlx imports in the minqlxtended baseline: {offenders}"


def test_requirements_carry_the_upstream_floors():
    with open(os.path.join(BASELINE_DIR, 'requirements.txt'), 'r', encoding='utf-8') as handle:
        body = handle.read()
    for requirement in ('redis>=5.1.0', 'hiredis>=3.0.0', 'requests>=2.33.0', 'pyzmq>=25.1.1'):
        assert requirement in body, requirement


def test_qlsm_ports_are_marked_qlsm(manifest):
    for name in QLSM_PLUGINS:
        assert manifest['files'][name]['origin'] == 'qlsm', name


def test_every_qlsm_port_is_vendored():
    missing = [name for name in QLSM_PLUGINS
               if not os.path.isfile(os.path.join(BASELINE_DIR, name))]
    assert missing == [], f"missing QLSM ports: {missing}"


def test_the_baseline_is_upstream_plus_qlsm_and_nothing_else(manifest):
    assert set(manifest['files']) == set(UPSTREAM_PLUGINS) | set(QLSM_PLUGINS)
