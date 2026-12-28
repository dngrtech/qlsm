#!/usr/bin/env bash
# The tests of one part, as .github/workflows/tests.yml runs them. Needs no .env.
# `check.sh backend tests/test_x.py` runs only the named backend tests, for a builder.
#
# Exit codes: 1 or 2 the change broke something (2: pytest could not collect the tests),
# 3 the Python environment or the frontend packages could not be set up.
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/../.."

# These need Linux and fail on a Mac on an unchanged main: no /proc, a file system that ignores case and no
# /etc/os-release. The `pytest` check on GitHub runs them, and land.md waits for it before a merge.
linux_only=(
    tests/test_custom_runtime_update.py::test_installer_checks_actual_platform_even_for_existing_release
    tests/test_runtime_op_helper.py::test_service_mutation_rechecks_remote_fence
    tests/test_task_ansible_host_rename.py::test_update_inventory_file_standalone_suffix
    tests/test_task_ansible_host_rename.py::test_update_inventory_file_vultr_suffix
    tests/test_task_ansible_host_rename.py::test_update_inventory_file_updates_yaml_host_key
    tests/test_task_ansible_host_rename.py::test_update_inventory_file_case_only_rename
    tests/test_task_ansible_host_rename.py::test_rename_config_folder_happy_path
    tests/test_task_ansible_host_rename.py::test_rename_config_folder_destination_exists
    tests/test_task_ansible_host_rename.py::test_rename_config_folder_os_error
)

backend() {
    local cache key venv build test skip=()
    command -v python3.12 >/dev/null || { echo "Python 3.12 is not on PATH." >&2; exit 3; }
    # Outside the repository, and a new one whenever the requirements or the steps here change.
    cache=${XDG_CACHE_HOME:-$HOME/.cache}/qlsm-factory
    key=$(cat requirements.txt .archon/factory/check.sh | git hash-object --stdin)
    venv=$cache/venv-$key
    if [[ ! -x $venv/bin/pytest ]]; then
        mkdir -p "$cache"
        build=$(mktemp -d "$cache/build.XXXXXX")
        {
            python3.12 -m venv "$build" &&
            "$build/bin/pip" install -q "setuptools>=68.0.0,<81.0.0" &&
            "$build/bin/pip" install -q "ansible-core>=2.17,<2.18" &&
            "$build/bin/pip" install -q -r requirements.txt &&
            "$build/bin/pip" install -q pytest
        } || { rm -rf "$build"; echo "The Python environment could not be set up." >&2; exit 3; }
        # Read-only, so a stray `pip install` cannot change what the merge check runs with.
        chmod -R a-w "$build"
        # A venv cannot be moved, so the finished one gets a link. When another run was first, its link stays.
        ln -sn "$build" "$venv" 2>/dev/null || { chmod -R u+w "$build" && rm -rf "$build"; }
    fi
    # shellcheck disable=SC1091
    source "$venv/bin/activate"
    # Dummy value, the same as in CI.
    if [[ $(uname) == Darwin ]]; then
        for test in "${linux_only[@]}"; do skip+=(--deselect "$test"); done
    fi
    # The expansion of an empty array is an error in the Mac's bash with `set -u`.
    SECRET_KEY=ci-test-secret-key-not-for-production pytest ${skip[@]+"${skip[@]}"} "${@:-tests/}"
}

frontend() {
    cd frontend-react
    # Without CI=true pnpm may stop to ask a question.
    export CI=true
    pnpm install --frozen-lockfile || { echo "The frontend packages could not be installed." >&2; exit 3; }
    pnpm lint
    pnpm test
}

case ${1:-} in
    backend) backend "${@:2}" ;;
    frontend) frontend ;;
    *) echo "Usage: $0 <backend [pytest arguments]|frontend>" >&2; exit 64 ;;
esac
