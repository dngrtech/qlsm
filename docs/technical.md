# Technical Documentation

This document outlines the technical stack, development environment setup, key technical decisions, and design patterns used in the QLSM project.

## Technology Stack

* **Backend:** Flask (Python)
    *   **Authentication:** `Flask-JWT-Extended` for JWT-based authentication using `HttpOnly` cookies.
* **Database:** SQLite
* **Frontend (New):** React (SPA using Vite for build process)
    *   **State Management:**
        *   `ThemeContext` for dark/light mode.
        *   `LoadingContext` for global loading indicators.
        *   `AuthContext` (`frontend-react/src/contexts/AuthContext.jsx`) for managing client-side authentication state (e.g., `isAuthenticated`, `currentUser`). It verifies session status on load by calling `/api/auth/status` (which checks the `HttpOnly` JWT cookie) and handles login/logout contexts.
* **UI Components (New):**
   *   Headless UI (for accessible, unstyled primitives like Menus, Listbox, Tabs, Transitions, Portals, used in action menus and the Add Instance page)
   *   `@floating-ui/react-dom` (for robust positioning of floating elements like dropdown menus in `HostActionsMenu.jsx` and `InstanceActionsMenu.jsx`)
   *   `lucide-react` (for icons, including sort icons, button icons, and dropdown indicators)
   *   `CodeMirrorEditor.jsx` (reusable component for text editing with syntax highlighting, used by the unified file manager)
   *   `FileManager.jsx` and `frontend-react/src/components/fileManager/` (shared file tree, editor panel, upload/create/rename/delete controls, binary details panel, and adapter-based state handling for configs, plugins, and factories)
   *   `frontend-react/src/components/presetManager/` (`PresetManagerModal`, load/save tabs, preset-name combobox, and rename modal) provides the unified Load / Save / Overwrite / Rename preset workflow shared by Deploy New Instance and Edit Config.
   *   `InstanceBasicInfoForm.jsx` plus add/edit instance containers that embed the shared file manager for config, plugin, and factory editing
* **Styling (New):** Tailwind CSS. Modernized styling for dropdowns (Listboxes) and Tabs on the Add Instance page.
* **Frontend Features:**
    *   Client-side table sorting.
    *   CodeMirror 6 integration for editing Quake Live configuration files (`server.cfg`, `mappool.txt`, `access.txt`, `workshop.txt`, custom `.cfg`/`.txt` files, and `.factories` files) with custom language modes and lint gutters where available.
    *   Unified config/plugin/factory file management. Configs and factories use an in-memory state adapter until the form is saved; plugins use server-side draft workspaces so `.py`, `.txt`, and `.so` files can be staged before committing to a preset or instance.
    *   Global RCON (`/global-rcon`): one command dispatched to many instances over a shared Socket.IO fleet session, with per-user persisted target selection (`qlsm-global-rcon-targets-<user_id>`), per-target readiness, and grouped per-target output. Browser modules are `hooks/useFleetRconSession.js`, `hooks/useRconCommandRuns.js`, `hooks/useGlobalRconPreferences.js`, `utils/rconTargets.js`, and `components/rcon/`. Only `running` / `updated` instances with a configured `zmq_rcon_port` are eligible; dispatch is per target and skipped targets are never retried.
    *   Host Logs (`/host-logs`, `/host-logs/:hostId`): read-only CodeMirror view of `Host.logs` served by `GET /api/hosts/<id>/logs`, as a standalone page with a host picker and as `components/hosts/HostLogsModal.jsx` opened from the host actions menu (state in `hooks/useHostLogsModal.js`). Both views guard their fetch with a request counter so only the newest response may write state, and the modal scopes its scroll-to-bottom to its own editor through a ref. `Host.logs` is unbounded and the endpoint returns it whole.
* **Task Queue:** Flask-RQ2 + Redis
* **Automation (Instance Mgmt):** Ansible (executed via direct `os.system` calls to `ansible-playbook` CLI within RQ tasks)
* **Automation (Host Provisioning):** Terraform (executed via `subprocess` calls to `terraform` CLI within RQ tasks)
* **WSGI Server:** Gunicorn
* **Process Manager:** Systemd
* **Reverse Proxy:** Nginx (Basic setup for V1)
* **Logging:** Python's standard `logging` module.
* **Version Control:** Git
* **Environment:** Linux VPS (Ubuntu Recommended)
* **Testing:** Pytest, Pytest-Mock (Recommended)
* **Architecture:** Simple Monolith (Flask App [via Gunicorn] + RQ Worker + Redis [installed via apt])
* **Deployment Target (Instances):** Quake Live Dedicated Server (QLDS) + minqlx installed directly on host (`/home/ql/qlds-{id}`) via Ansible.
* **Deployment Target (Hosts):** Linux VMs provisioned via Terraform (e.g., on Vultr, GCP).

### Docker migration readiness

Docker Compose assigns database initialization and Alembic upgrades solely to the
`web` service through `RUN_MIGRATIONS=true`. Its healthcheck is therefore the
migration-readiness signal: the database-consuming RQ `worker` and status `poller`
start only after `web` is healthy. This prevents persisted jobs or polling ORM
loads from observing a pre-migration SQLite schema, while their Redis and host-init
dependencies remain in place.

## Architecture Diagram (Reflecting Host Provisioning & Instance Deployment)

```mermaid
graph TD
    %% External User
    User[👤 User] -->|🌐 HTTP/S| Nginx[Nginx]

    %% qlds-ui Runtime Server
    subgraph "qlds-ui runtime server"
        Nginx -->|🔁 Reverse Proxy| Gunicorn[Gunicorn]
        Gunicorn -->|WSGI| FlaskApp[🧩 Flask App UI]

        FlaskApp -->|🔄 Reads/Writes Host & Instance Data| SQLite[(🗄️ SQLite DB)]
        FlaskApp -->|📤 Enqueues Tasks| Redis[(🧠 Redis)]
        FlaskApp -->|⚙️ Reads/Writes| DotEnv[⚙️ Dotenv Config]

        RQWorker[RQ Worker] -->|📥 Dequeues Tasks| Redis
        RQWorker -->|🚀 Executes Ansible/Terraform| AutomationRunner["🛠️ Automation Runner"]
        AutomationRunner -->|📝 Updates Host/Instance Status| SQLite
        AutomationRunner -->|📂 Reads| DotEnv
    end

    %% Target Hosts
    subgraph "Target Host Servers (Managed)"
        AutomationRunner -->|"Terraform Apply - Provision Host"| NewHost["💻 New Host VM"]
        NewHost -->|"Get IP and SSH Key"| AutomationRunner

        AutomationRunner -->|"🔐 SSH - Ansible: Deploy/Manage Instance"| ManagedHost1["💻 Managed Host 1 - /home/ql/qlds-*"]
        AutomationRunner -->|"🔐 SSH - Ansible: Deploy/Manage Instance"| ManagedHostN["💻 Managed Host N - /home/ql/qlds-*"]
    end

```

## Flask Application Structure

The Flask application follows the application factory pattern, which provides several benefits:

-   **Modularity:** The application is organized into separate modules with clear responsibilities.
-   **Testability:** The factory pattern makes it easier to create test instances of the application.
-   **Configuration:** Different configurations can be applied based on the environment (development, production, testing).

### Key Components

-   **App Factory (`ui/__init__.py`):** Creates and configures the Flask application.
-   **Configuration (`ui/config.py`):** Loads settings from environment variables. Includes settings for `Flask-JWT-Extended` (e.g., `JWT_TOKEN_LOCATION`, `JWT_COOKIE_SECURE`, `JWT_COOKIE_SAMESITE`, `JWT_ACCESS_COOKIE_NAME`) and general session cookie attributes.
-   **Database Models (`ui/models.py`):** Defines the SQLAlchemy ORM models (User, Host, QLInstance, ConfigPreset).
-   **Database Helpers (`ui/database.py`):** Provides CRUD operations for models and database initialization.
-   **CLI Modules (`ui/user_cli.py`, `ui/preset_cli.py`, `ui/builtin_presets.py`, `ui/plugin_repository_cli.py`):** Provide focused Flask CLI commands such as `flask create-user`, `flask create-default-admin`, and preset management commands including `flask sync-builtin-presets` (idempotently seeds built-in presets from the image into the database; run automatically by the Docker entrypoint on each container start), and `flask seed-plugin-repositories` (adds the default plugin repositories listed in `DEFAULT_PLUGIN_REPOSITORIES`, skipping any already present by name or URL; the entrypoint runs it only when it first initializes the database, so a repository the operator deletes is not re-added).
-   **Authentication (`Flask-JWT-Extended`):**
    *   JWTs are issued upon successful login and stored in `HttpOnly` cookies.
    *   The `SECRET_KEY` from `ui/config.py` is used for signing JWTs.
    *   Protected API endpoints are decorated with `@jwt_required()` from `Flask-JWT-Extended`.
    *   Key authentication routes in `ui/routes/auth_api_routes.py`:
        *   `/api/auth/login`: Validates credentials, creates a JWT, and sets it as an `HttpOnly` cookie via `set_access_cookies`. Accepts an optional `rememberMe` flag that extends the lifetime from `JWT_EXPIRATION_HOURS` (default) to `JWT_REMEMBER_ME_DAYS` (default 90 days). Either way the cookie now persists via an explicit `max_age` rather than dying when the browser closes.
        *   `/api/auth/status`: A protected route that allows the frontend to check if the current session (via cookie) is valid and retrieve user information.
        *   `/api/auth/logout`: A protected route that clears the JWT cookie via `unset_jwt_cookies`.
-   **Routes (`ui/routes/` package):** Defines application endpoints using Flask Blueprints:
    *   `auth_api_routes.py`: Handles authentication and session management as described above.
    -   `index_routes.py`: Handles the main index page.
    *   `host_routes.py`: Handles CRUD operations for Hosts, protected by `@jwt_required()`.
    *   `instance_routes.py`: Handles CRUD operations for QLInstances, protected by `@jwt_required()`.
    *   `instance_hooks_routes.py`: Lists and manages per-instance LD_PRELOAD hook files from uploaded `.so` files. Hook selection writes use `PUT /instances/<id>/config` rather than a separate user-facing apply route.
    *   `preset_api_routes.py`: Handles CRUD operations for ConfigPresets, protected by `@jwt_required()`. Preset writes accept generic config and factory maps, plugin draft IDs, checked plugin lists, and checked factory lists. Mutating operations (rename, content update, delete) are rejected with `403` for any preset where `is_builtin = True`.
    *   `server_status_routes.py`: Handles live status retrieval (`GET /api/server-status`) and workshop preview lookup (`GET /api/server-status/workshop-preview/<workshop_id>`).
    *   `settings_routes.py`: Handles application settings management (API keys, rate limit config).
    *   `user_routes.py`: Handles user management endpoints.
    *   `operator_routes.py`: CRUD for the Operator directory (name + SteamID64 + default admin level) at `/api/operators`.
    *   `notification_routes.py`: Lists stored notifications and marks them read (`/api/notifications`); written to by core and by addons through `ui/notifications.py`.
    *   `draft_routes.py`: Handles server-side plugin draft workspaces for preset and instance editing, including tree/content reads, upload, delete, rename, touch, and commit.
    *   `binary_meta_routes.py`: Handles `.so` plugin descriptions for draft file manager sessions.
    *   `script_routes.py`: Handles script management endpoints.
    *   `factory_routes.py`: Handles factory file management.
    *   `external_api_routes.py`: Versioned external API at `/api/v1/`. Uses Bearer token authentication via the `ApiKey` model (not JWT cookies). Exposes a rate-limited `GET /api/v1/instances` endpoint for external service integration.

### Database Models

The application has database models including `User`, `Host`, `QLInstance`, `ConfigPreset`, `ApiKey`, `AppSetting`, `BinaryMetadata`, `Operator`, `Notification`, `PluginRepository`, and `AddonState` (see **Addon System** below).

**Host Model:** Represents a target server where Quake Live instances can be deployed. These hosts are provisioned via Terraform triggered by the UI.

```python
import enum

class HostStatus(enum.Enum):
    PENDING = 'pending'
    PROVISIONING = 'provisioning'
    PROVISIONED_PENDING_SETUP = 'provisioned_pending_setup'
    ACTIVE = 'active'
    REBOOTING = 'rebooting'
    CONFIGURING = 'configuring'
    DELETING = 'deleting'
    ERROR = 'error'
    UNKNOWN = 'unknown'

class Host(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    ip_address = db.Column(db.String(50), nullable=True)
    provider = db.Column(db.String(50), nullable=False)  # e.g., 'vultr', 'gcp', 'standalone'
    workspace_name = db.Column(db.String(150), nullable=True, unique=True)
    region = db.Column(db.String(50), nullable=True)
    machine_size = db.Column(db.String(50), nullable=True)
    ssh_user = db.Column(db.String(50), default='ansible')
    ssh_key_path = db.Column(db.String(255), nullable=True)
    ssh_port = db.Column(db.Integer, default=22)
    os_type = db.Column(db.String(50), nullable=True)  # normalized detected host OS family, e.g. 'debian', 'ubuntu'
    os_version = db.Column(db.String(50), nullable=True)  # /etc/os-release VERSION_ID, e.g. '24.04', '12'
    runtime = db.Column(db.String(20), nullable=False, default='minqlx')  # 'minqlx' or 'minqlxtended'; set at creation, changed only by the Host Runtime Upgrade (minqlx -> minqlxtended)
    is_standalone = db.Column(db.Boolean, default=False)  # user-provided host (not Terraform)
    timezone = db.Column(db.String(100), nullable=True)  # IANA timezone name
    cpu_count = db.Column(db.Integer, nullable=True)
    auto_restart_schedule = db.Column(db.String(100), nullable=True)  # cron expression
    lan_rate_uses_hook = db.Column(db.Boolean, default=False, nullable=False)  # uses hook mechanism (True) vs. legacy iptables/sysctl (False)
    firewall_pool_v2 = db.Column(db.Boolean, default=False, nullable=False)  # firewall rendered with the current game/RCON port pool
    status = db.Column(db.Enum(HostStatus), default=HostStatus.PENDING, nullable=False)
    qlfilter_status = db.Column(db.Enum(QLFilterStatus), default=QLFilterStatus.UNKNOWN, nullable=True)
    logs = db.Column(db.Text, nullable=True)
    last_updated = db.Column(db.DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)

    # Relationship to QLInstances
    instances = db.relationship('QLInstance', backref='host', lazy=True, cascade="all, delete-orphan")

```

### 99k LAN Rate Migration Flag

`lan_rate_uses_hook: bool` — defaults to `False`; set to `True` automatically on successful initial host setup or after a successful Re-run Host Setup. When `True`, the host uses the LD_PRELOAD hook mechanism for 99k LAN Rate; when `False`, the legacy iptables NAT + sysctl `route_localnet` mechanism is used.

### Firewall Port Pool Flag

`firewall_pool_v2: bool` — defaults to `False`; set to `True` on a successful host setup run (initial or Re-run Host Setup, cloud and helper-firewall hosts alike), which is the point at which the host's allow-list is rendered from the current `GAME_UDP_PORTS` / `RCON_TCP_PORTS` in `ui/constants.py`. Hosts set up before the pool was widened keep `False`, and the Servers page uses that to advise a Re-run Host Setup before the extra instance slots become reachable. Helper-firewall hosts (`provider` `self` / `standalone`) re-push the rules on every instance operation and so never need the advisory. A failed setup run leaves the flag untouched.

### Self-Host Address Contract

For `provider=self`, `Host.ip_address` remains the client-facing server address shown in the UI and used in connect links. Automation does not SSH to that stored address. QLSM resolves a hidden management target inside the Docker deployment and uses that target for self-host Ansible runs and status polling.

### Self-Host Redis Contract

For `provider=self`, game instances reuse the QLSM Docker Redis on `127.0.0.1:6379`.
QLSM reserves Redis `DB 0`; minqlx instances use `DB 1..8` (Redis ships 16 databases by default, so a ceiling of 15 is available). `MAX_INSTANCES_PER_HOST`, `BASE_GAME_PORT` and the derived `REDIS_DB_PORT_OFFSET` in `ui/constants.py` are the single source of truth for the per-host instance limit and the derived game/ZMQ port pools.
`DB 1..8` is selectable at instance creation via the optional `redis_db` field; it defaults to the port-derived value (`port - REDIS_DB_PORT_OFFSET`) and there is no edit path afterward. `QLInstance.redis_db` is nullable — `NULL` means "derive from the port," which is how every pre-existing instance behaves. `ui.constants.resolve_redis_db(instance)` is the single function that resolves either case; both `ui/task_logic/ansible_instance_mgmt.py` and `ui/task_logic/server_status_poll.py` call it rather than re-deriving the formula.
Self-host minqlx services receive `qlx_redisAddress`, `qlx_redisPassword`, and `qlx_redisDatabase` explicitly at deploy time.

**QLInstance Model:** Represents a Quake Live server instance running on a specific `Host`. A private service-runtime baseline is persisted for safe `UPDATED` reconciliation; it is excluded from the API and backups and is not user-configurable. `to_dict()` also includes a read-only `host_runtime` field (the parent `Host.runtime`, normalized) for frontend display — it is not a column on `QLInstance` itself.

```python
class QLInstance(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    port = db.Column(db.Integer, nullable=False)
    hostname = db.Column(db.String(255), nullable=False)  # sv_hostname
    lan_rate_enabled = db.Column(db.Boolean, default=False, nullable=False)
    qlx_plugins = db.Column(db.Text, nullable=True)  # comma-separated plugin list
    ld_preload_hooks = db.Column(db.Text, nullable=True)  # comma-separated .so list
    cpu_affinity = db.Column(db.Integer, nullable=True)
    redis_db = db.Column(db.Integer, nullable=True)  # Chosen Redis logical DB; NULL = derive from port
    zmq_rcon_port = db.Column(db.Integer, nullable=True)
    zmq_rcon_password = db.Column(db.String(255), nullable=True)
    zmq_stats_port = db.Column(db.Integer, nullable=True)
    zmq_stats_password = db.Column(db.String(255), nullable=True)
    status = db.Column(db.Enum(InstanceStatus), default=InstanceStatus.IDLE, nullable=False)
    logs = db.Column(db.Text, nullable=True)
    last_updated = db.Column(db.DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)

    # Foreign Key to Host
    host_id = db.Column(db.Integer, db.ForeignKey('host.id'), nullable=False)

```

**ConfigPreset Model:** Stores preset metadata. File contents are stored on the filesystem; the model holds a `path` pointer to the preset directory. Built-in presets (e.g., `default`) are flagged with `is_builtin = True` and are read-only — the API rejects any attempt to rename, update, or delete them. Presets can include the protected baseline config files, additional `.cfg`/`.txt` files, plugin files under `scripts/`, factory files under `factories/`, LD_PRELOAD hook `.so` files under `user-hooks/`, and selection metadata in `checked_plugins.json`, `checked_factories.json`, and `enabled_hooks.json`.

```python
class ConfigPreset(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    description = db.Column(db.Text, nullable=True)
    path = db.Column(db.String(500), nullable=True)  # filesystem path to preset config folder
    is_builtin = db.Column(db.Boolean, nullable=False, default=False)  # True for QLSM-shipped presets
    runtime = db.Column(db.String(20), nullable=False, default='minqlx')  # runtime the preset was saved from
    last_updated = db.Column(db.DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)
```

**ApiKey Model:** Stores API keys for external service authentication. Used by `external_api_routes.py` to validate `Authorization: Bearer <key>` headers.

**AppSetting Model:** Generic key-value store for application settings (e.g., rate limit values). Accessed via `settings_routes.py`.

## Addon System

A second extension mechanism alongside plugins: plugins extend the minqlx game-server runtime, addons extend QLSM's own control plane (settings UI, API endpoints, lifecycle hooks). See `ui/addons/` and [Architecture → Addon System](architecture.md#component-descriptions) for the fuller design write-up; this section covers implementation details worth knowing before touching the code.

**Discovery and loading.** `ui/addons/registry.py`'s `init_app()` runs once, at app-factory time, and scans two tiers: `addons/` (bundled in the image) and `ADDON_PACKAGES_DIR` (`./data/addon-packages`, inside the `./data` volume so it survives a container recreate with no extra mount). A directory counts as an addon only if it has a `qlsm-addon.json` (`ui/addons/manifest.py`, validated but never raises — a broken manifest just gets reported `broken` in the catalog). An id present in both tiers resolves to the installed copy. `backend.py`, if present, is imported via `importlib.util.spec_from_file_location` with `submodule_search_locations` set to the addon's own directory, so it loads as a package (`from . import settings` works) rather than a bare module; its `register(ctx)` function is the addon's entry point. Every step here is wrapped so one broken addon can't take the app down.

**Activation is separate from loading.** A loaded addon is inert until enabled. `AddonState` rows (`addon_id`, `scope`, `scope_id`, `enabled`, `settings_json`) gate it at three nested scopes — `GLOBAL` → `HOST` → `INSTANCE`, each requiring the one above to be on. `scope_id` is `0` for the global row (SQLite treats `NULL` as distinct under a unique constraint, so `0` is used as a real sentinel instead). Settings are stored as an opaque JSON blob QLSM core never interprets; `ui/addons/settings.py` validates it against the manifest's own schema.

**Install/update/uninstall (`ui/addons/install.py`).** Installing a `.zip` (via direct upload, `POST /addons/`, or `POST /plugin-repositories/<id>/install-addon`) extracts it fully into a `tempfile.mkdtemp` staging directory *before* touching anything at the final path, then swaps it in with `os.rename(staging, target)` — atomic against a crash mid-extraction, since a killed process just leaves an orphaned, dot-prefixed staging dir that the catalog scan ignores. An existing `target` is first renamed aside to a `.<id>.previous-<pid>` backup and restored if the swap fails.

This scheme is **not safe against two concurrent installs of the same addon id** — there is no lock around the check-exists → rename-aside → rename-in sequence. Two racing installs (an accidental double-click, or a manual upload racing a repository install) can each successfully complete their own `rename(staging, target)`; whichever happens last silently wins, and the loser's response still reports success even though its bytes were never the ones left on disk. Because the web routes run this synchronously in the Flask request (no RQ enqueue, no `flock`), and `ADDON_PACKAGES_DIR` is bind-mounted into every app container per `docs/docker-volume-concurrency.md`, this race isn't confined to one process — two containers hitting the same addon id at once are exposed to it too. Low real-world likelihood (a single operator has to actively race themselves), but worth knowing before building anything that installs addons unattended (e.g. an automated repository sync). Uninstall (`shutil.rmtree`, no staging) racing an install is safe — POSIX rename/rmtree semantics mean the addon ends up either fully removed or freshly installed, never half-written.

**The registry is not re-scanned live.** An install/update/uninstall never touches `app.extensions['addons']` in the running process — the next `GET /addons/` diffs the on-disk state (`scan_installed_ids`/`scan_installed_versions`, plus `package_stamp` so a reinstall at an unchanged version still counts) against what's loaded and reports `pending_restart`; the change only takes effect after QLSM restarts.

**Declared routes are confined to the addon's own prefix.** Every route a manifest declares — a panel's `load`/`submit`, a managed form's `status.load`, a table's `row_actions[].route`/`bulk_actions[].route`, and a `live_status_columns` route — is a `"METHOD path"` string (or a bare path, meaning `GET`) that the frontend joins onto `/api/addons/<addon_id>/` and calls with the operator's session. `ui/addons/manifest.py` rejects anything that could resolve elsewhere: an absolute path or URL, a `.`/`..` or empty segment, `%`, `#`, a backslash, and any control or whitespace character in the path. `_split_route()` there and `parseRoute()` in `frontend-react/src/components/addons/panelRoute.js` must split the method from the path identically (a verb from the fixed list, plain spaces, then the path; no other whitespace anywhere in the route) — if they ever disagree, the path that gets validated is not the path the browser requests. Asset paths (`icon_url`, a mount point's `component`) go through the same escape check, and the frontend re-checks an `icon_url` that arrives in a response (`isSafeAddonAssetPath` in `frontend-react/src/services/addons.js`), since the manifest validator never sees those. `addonRequest`/`addonDownload` there also refuse a final path with a `.`/`..` or empty segment, because a table's row placeholders are filled in from the addon's response after validation.

**`live_status_columns` (`ui_api` 4).** The one mount point that puts addon content inside a component core owns: a column in the players table of the instance Live Status drawer (`LiveServerStatusModal.jsx`, driven by `frontend-react/src/hooks/useAddonPlayerColumns.js`). A column declares `id`, `label` (at most 24 characters), optional `align` and `icon`/`icon_url`, and a `GET` route with no query string of its own; core appends `?steam_ids=` with every connected player and expects `{"data": {"<steam_id>": {...}}, "configured": true}`. Cells are polled every 30s while the drawer is open — separately from core's 15s status tick — plus once after the roster has been stable for 3s. `configured: false` or a 404 hides the column for that instance until the drawer is reopened; any other failure is treated as transient and keeps the last values. At most 3 configured columns render across all addons. Core normalizes the payload before rendering, so a malformed response costs an empty cell, never the table. A cell (or one of its stacked `entries`) may name a `color` from a fixed palette in `frontend-react/src/components/addons/addonCellColors.js` — a name, not a CSS value, so core keeps control of the actual shade per theme. The full contract is in `addons/README.md`.

**Addon-owned hooks.** `ui/addons/hooks.py` declares every hook name, including ones core never dispatches itself: `demo_management.*` and `player_ranks.providers` are extension points that one addon dispatches so that another, separately distributed addon can contribute to it. Core's part is only to know the name and its activation scope.

## Server Runtimes

QLSM builds and runs one of two minqlx forks per host: **minqlx** (`MinoMino/minqlx`, the original) and **minqlxtended** (`tjone270/minqlxtended`, a hard fork with no plugin compatibility in either direction). `ui/runtime.py` is the single source of truth for every value that differs between them — nothing else in the backend, the Ansible playbooks, or the Terraform roots hardcodes a runtime-specific path or pin. Its API:

-   `MINQLX`, `MINQLXTENDED`, `VALID_RUNTIMES`, `DEFAULT_RUNTIME` (`'minqlx'`) — the constants.
-   `normalize_runtime(value)` — coerces any stored value to a valid runtime; `None`, an unrecognized string, or a non-string all resolve to `minqlx`, since a `NULL` column means the row predates this feature and nothing else has ever existed.
-   `is_valid_runtime(value)` — strict check used by API validation, where an unknown caller-supplied value must be rejected with `400` rather than silently defaulted.
-   `runtime_paths(runtime)` — returns a copy of that runtime's path/pin table (see below).
-   `host_runtime(host)` — `normalize_runtime(host.runtime)`, tolerant of `None` and detached ORM objects.
-   `log_filename_pattern(runtime)` — a regex matching the runtime's live log file and its rotated siblings (e.g. `minqlx\.log(\.\d+)?`).
-   `runtime_extravars(host)` — the `runtime`, `runtime_plugins_dirname`, `runtime_shared_dir`, and `launch_script` extra-vars every instance-level playbook needs; callers merge this into their own extravars dict rather than deriving it themselves.

| | minqlx | minqlxtended |
|---|---|---|
| Plugins dir (instance and `ql-assets/data/`) | `minqlx-plugins` | `minqlxtended-plugins` |
| Shared build dir | `/home/ql/minqlx-shared` | `/home/ql/minqlxtended-shared` |
| Engine `.so` | `minqlx.x64.so` | `minqlxtended.x64.so` |
| Launch script | `run_server_x64_minqlx.sh` | `run_server_x64_minqlxtended.sh` |
| Log filename | `minqlx.log` | `minqlxtended.log` |
| Git repo / pinned commit | `MinoMino/minqlx` @ `fbdd915185337791d8e209dc4b686a1ee60d3721` | `tjone270/minqlxtended` @ `1a6ccc1a3d6426da92c909e04dd4c1c859e052ee` |
| Terraform OS image (new cloud hosts) | Ubuntu 24.04 LTS x64 (Debian 12 x64 (bookworm) before v1.53.0) | Ubuntu 24.04 LTS x64 |
| Python floor | none (existing hosts run whatever they already run) | 3.12 (the build links `-lpython3.12`) |

**Host creation:** `POST /api/hosts` accepts an optional `runtime` field (default `minqlx`, `400` if unrecognized) and stores it on `Host.runtime`, which changes only through the **Upgrade to minqlxtended** action (see Host Runtime Upgrade below); moving a host the other way means saving a preset and deploying a new host. A new cloud host records its OS (`os_type`/`os_version`) from the runtime table at creation, and that is Ubuntu 24.04 for both runtimes, so every new minqlx host is eligible for the minqlxtended upgrade (which requires Ubuntu 24.04+). The standalone/self-host remote-OS-detection Python-version check is derived from the chosen runtime, so a minqlxtended host on a machine QLSM doesn't image is refused if it can't meet the Python 3.12 floor. `setup_host.yml` re-asserts the same Python floor server-side (`ansible_python_version is version('3.12', '>=')`) before building, so a manual playbook run against an unsuitable host fails fast rather than compiling against the wrong interpreter.

**Terraform:** `terraform/vultr-root/main.tf` looks up the Vultr OS image through `data "vultr_os" "selected"`, filtered by the `os_name`/`os_family` variables QLSM passes from the host's own recorded OS (via `ui/task_logic/terraform_runner.py:_os_vars()` → `ui/runtime.py:vultr_image_for_host()`), not from the runtime table: the table describes what a *new* host gets, and minqlx hosts created before v1.53.0 are Debian 12 and must stay resolved to Debian 12. A host with no recorded `os_type` falls back to the image its runtime got when it was created (minqlx → Debian 12, minqlxtended → Ubuntu 24.04). Every Terraform entry point — provision, resize, and destroy — passes these; omitting them on resize would re-resolve `os_id` to the variable default and Vultr would reinstall the operating system on a live server.

**Custom Standalone hosts:** An enabled addon can include a `custom_runtime` manifest object and a prebuilt gzip tar bundle. The installer verifies the digest and retains the artifact and release metadata under `ADDON_PACKAGES_DIR/.runtime-releases/`. New hosts pin the activated provider's digest and plugin API. Required Standalone setup verifies the target platform and installs the bundle and dependencies under `/var/lib/qlsm/custom-runtime/<digest>/` before the host becomes active. Instance units use the pinned launcher. Preset and shared-pool lookup instead use the pinned plugin API. The addon documentation describes the manifest fields.

**Host setup (`setup_host.yml`):** builds the selected runtime's shared install from its pinned commit into its own shared directory. minqlx compiles with the local patches under `ql-assets/patches/` applied first (see the Ansible section below); minqlxtended does not need them — the `damage` event is native and `reset_player_stats` is pure Python there — and instead applies its own explicit list under `ql-assets/patches/minqlxtended/` (`qlsm-python-deps.patch` by default). It links `minqlxtended.zip` (the Python package, zipped) beside the compiled `.so` instead of an unpacked package directory. Both builds run under the `ql` system user and sync a runtime-appropriate `requirements.txt` from `ql-assets/data/<runtime>-plugins/`. The minqlxtended repository and commit are playbook vars (`minqlxtended_git_repo`, `minqlxtended_git_version`), not literals in the clone task, so a fork can be built without editing the playbook: with `-e` on a manual run, or from an addon's `host.setup` handler, whose returned dict is passed to `setup_host.yml` as extra-vars on every provider's setup and re-run (`addon_setup_extravar_args()` in `ui/task_logic/ansible_host_setup.py`; keys core owns are dropped). The fork has to stay plugin-compatible with minqlxtended: the host still uses the minqlxtended plugin pool, paths and presets.

**System hooks:** minqlxtended hooks `Sys_IsLANAddress` itself, unconditionally, in its own source (`src/server/hooks.c`). The built-in `force_rate.so` LD_PRELOAD hook overwrites the same function prologue and can crash the server if its `STATIC_SEARCH` fails, so `runtime_paths()['excluded_system_hooks']` excludes it on minqlxtended — `_build_ld_preload_paths()` in `ui/task_logic/ansible_instance_mgmt.py` skips any system hook named in that set before it ever reaches LD_PRELOAD.

**Match demos.** minqlxtended v1.1.1 provides the demo writer, flush and cut APIs. The bundled `match_demos.py` handles match boundaries. On normal completion it stops adding players and checks the engine intermission clock once per second. After ten seconds it flushes open recordings. Earlier map changes, restarts and aborted matches use the available footage. A POV closed before finalization is published separately from the shared time window. The plugin emits `match_demo_started(player, path)` and `match_demos_finalized(match_id, paths)`. Integrations using `demo_recording_started` or `demo_match_finalized` need to update their hooks.

**Plugin baseline:** the shared plugin pool has two tiers per runtime, resolved through `ui/plugin_pool.py`. The **built-in tier** `ql-assets/data/<runtime>-plugins/` (`minqlx-plugins` or `minqlxtended-plugins`) holds every plugin that ships with a host of that runtime, independent of any preset; it is baked into the Docker image and only a release changes it. The **operator tier** `data/shared-plugins/<runtime>/` holds everything downloaded from a plugin repository. It lives under the `./data` bind mount on purpose: `ql-assets/` is image content, so a write there would land in the web container's own layer, invisible to the worker containers that ship plugins to hosts and gone on the next image pull. Every reader (`list_shared_plugins`, `resolve_pool_file`, `pool_file_hashes`, the manifest lookup in `ui/plugin_manifest.py`) sees one **merged view**: built-in files overlaid by operator files of the same name, so a download can deliberately shadow a bundled plugin (the download route requires `overwrite` for that, see the API reference). Two delivery paths cover the merged pool, and they run in this order: `setup_host.yml` mirrors it onto the host at setup time (`tasks/sync_common_plugins.yml` stages both tiers into one temp directory on the controller with `rsync -a`, operator tier last, then does a single `synchronize` with `delete: yes`, so a plugin removed from either tier disappears from the host too) (target `{{ common_assets_dir }}/{{ runtime_plugins_dirname }}/`; **Check for Updates** re-runs the same task on demand, see below); `add_qlds_instance.yml` then rsyncs the preset's `scripts/` into the new instance's plugin directory (also `delete: yes` — an operator's selection is authoritative for what it lists — except for plugin data files: `P_*.log`, `P_*.txt`, `P_*.json` and `P_*.db` protect rules keep what plugins such as `autokick` write next to their `.py` file from being deleted, while still pushing those files when the instance's `scripts/` has them), and only after that backfills anything from the host baseline the preset didn't already provide (`--ignore-existing`). The baseline is therefore always present on every instance but never overrides a preset choice. The config editor's Plugins tab lists its root `.py` files (excluding `__init__.py` and `SYSTEM_PLUGINS`) next to the draft's own files as `shared` rows (`ui/plugin_pool.py`, appended in `draft_routes.get_draft_tree` for `draft_effective_runtime`), so an operator can enable a baseline plugin the preset doesn't carry. Enabling one only adds its name to `qlx_plugins`, and the backfill delivers the file. Editing one writes a local copy into the draft (plain `PUT content`), which then wins on deploy.

**Push after download:** `ui/plugin_push.push_pool_to_hosts(runtimes)` is called by the repository download route once at least one file landed in the operator tier. For every host whose `runtime` is in the set and whose status is ACTIVE it takes the host lock (TTL 240 s, same as the apply endpoint) and enqueues `apply_plugin_updates_task(host_id, True, {}, [])`, i.e. a common-pool refresh and nothing else; hosts that are not ACTIVE, already locked, or unable to take the lock or enqueue (Redis down) are returned as skipped with a reason and never block the download: the files are already in the pool by then, so the push can only ever degrade to "run Check for Updates later". The Plugins tab closes the remaining gap on the frontend: `useHostPoolStatus` calls `GET /hosts/<id>/plugin-updates` when the tab opens for an ACTIVE host, keeps the `added` common-pool entries as the set of pool files the host is missing, and `SharedPluginBadges` marks those shared rows **not on host** with a push button that posts to the apply endpoint (`update_common_pool: true`) and polls the check for up to 90 s until the file appears, spacing ticks 5 s apart and queuing the next one only once the previous has returned (a check is a blocking SSH command, so a fixed interval would stack requests against the host being rsynced to). A check that answers 200 with `common_pool_error` set counts as unreadable rather than "nothing missing": the badges hide, the tab shows the unavailable note, and the poll keeps running to the deadline instead of reading as a completed push.

**Check for Updates (plugin pool refresh):** a host action that brings both delivery paths back in line with the merged pool without re-running host setup. Hashes come from `plugin_pool.pool_file_hashes(host_runtime(host))`, which overlays the operator tier on the built-in one, so a repository download shows up as **added** (or **modified**, when it shadows a bundled file) on the host's common pool until it is pushed. Instance file copies (`ansible_plugin_update._copy_selected_plugin_files`) resolve each name through `resolve_pool_file()` the same way.
- **Check** (`GET /api/hosts/<id>/plugin-updates`, `ui/task_logic/plugin_update_check.py`) is read-only and runs inside the request. `ui/update_checks.py` hashes the top-level `.py`/`.ql-plugin.json` files of the pool locally, then diffs them against:
  - the host's common pool, read by one `find … -exec sha256sum` through `run_host_ssh_command()` in `ui/task_logic/ssh_command.py`: plain `ssh` with `sudo -n`, not Ansible, whose own start-up costs 3-4s of CPU per call and timed out a check of several hosts on a small controller. 15s SSH connect timeout under a 30s process timeout, so a hung host can't hold a web thread; a ControlMaster socket (`ControlPersist=60`, under the temp dir's `qlsm-ssh/`) makes a repeated check of the same host take ~0.1s;
  - each instance's `configs/<host>/<id>/scripts/`, read locally.
- **Apply** (`POST …/plugin-updates/apply`, `ui/task_logic/ansible_plugin_update.py`, RQ task `apply_plugin_updates_task`, host lock):
  1. If selected, runs `update_common_plugins.yml`. It imports the same `tasks/sync_common_plugins.yml` as `setup_host.yml` with `skip_pip_install: true`, so the button path doesn't reinstall pip floors. A failure sets the host to `ERROR` and stops.
  2. Copies the selected pool files into each instance's `scripts/`.
  3. Queues `restart_instance` for the requested, non-stopped instances.

  Nothing reaches a running instance until it restarts. `sync_instance_configs_and_restart.yml` mirrors `scripts/` into the instance plugin directory with `delete: yes` (same plugin-data protect rules as above), then backfills the host pool with `--ignore-existing`, so a refreshed pool file replaces the instance's old copy at that point. A newly copied file is still not loaded unless it is in the instance's `qlx_plugins` selection.

`ql-assets/data/minqlxtended-plugins/manifest.json` pins that baseline specifically: a `filename -> {sha256, origin}` map plus the vendored `upstream` repo/commit, where `origin` is `upstream` for files vendored unmodified from the plugin repo or `qlsm` for QLSM's own additions. There is no equivalent manifest for `minqlx-plugins/` — `scripts/gen_plugin_manifest.py` hardcodes its `BASELINE_DIR` to the minqlxtended directory alone. Regenerate the minqlxtended manifest with `python3 scripts/gen_plugin_manifest.py` after adding or updating a file — it hashes every `.py` file in the directory and preserves each entry's existing `origin` (new files default to `upstream`), so a re-vendor never silently reclassifies a QLSM-owned file as upstream. See `ql-assets/data/minqlxtended-plugins/README.md` for the full re-vendoring procedure.

`serverchecker.py` (marked `origin: qlsm` in the minqlxtended manifest; the minqlx baseline has no manifest to mark it in, but it is the same QLSM-owned plugin there too) is not an upstream plugin — it is QLSM's own, ported per runtime, and `SYSTEM_PLUGINS = ['serverchecker']` in `ui/task_logic/ansible_instance_mgmt.py` prepends it to every instance's `qlx_plugins` regardless of preset selection. It writes the live-status Redis key (`minqlx:server_status:<port>`) that `ui/task_logic/service_runtime.py` reads, so an instance missing `serverchecker` from its plugin directory has no live status. Because the baseline delivery path already guarantees the file is present, no preset — including the built-in defaults — ships it in `scripts/`.

**Preset-only plugins and their native companions:** not every plugin QLSM ships comes from `ql-assets/data/`. `highfps.py`/`highfps_hook.so` and `footsteps.py`/`footsteps_hook.so` live in the separate [`dngrtech/qlsm_plugins`](https://github.com/dngrtech/qlsm_plugins) repo and ship only inside a preset's `scripts/`, on both runtimes — the baseline directories carry no binaries, and each hook has to sit beside the `.py` that `ctypes.CDLL`s it out of its own directory. Both ship disabled: absence from the preset's `checked_plugins.json` is the off switch, and there is no separate flag. Each `.so` is runtime-agnostic native code patching `qzeroded`/`qagamex64.so`, so there is one build per hook and both presets ship the identical binary; `tests/test_default_minqlxtended_preset.py` pins each by sha256 and asserts the two copies match, so rebuilding one alone fails CI. A preset declares each such binary in `preset.json` under `binary_descriptions` (`"scripts/<name>.so"` → operator-facing text); `_validate_binary_descriptions()` in `ui/builtin_presets.py` rejects the whole preset at seed time if a declared key has no file behind it, so a stale entry takes the preset out entirely rather than degrading it. The two ends of that pipe address the same file differently, and the seeder reconciles them: manifest keys are **preset-root relative** so validation can resolve them on disk, while the `BinaryMetadata` row is filed **relative to `scripts/`** because the plugin file manager builds its tree with `scripts/` as the base (`_build_draft_tree()`) and `get_binary_meta()` matches `file_path` as an exact string. `_binary_row_path()` strips the leading `scripts/` and preserves everything below it. Skip that strip and the description sits correctly in the table while the UI renders an empty box.

That hook is runtime-agnostic — it detours `SV_ClientThink` inside `qzeroded` and knows nothing about either Python runtime — so both presets ship the same build and only the Python half is ported. This is unlike `force_rate.so`, which is excluded on minqlxtended (see **System hooks** above): `SV_ClientThink` and `Sys_Milliseconds` appear nowhere in minqlxtended's pattern tables, so the startup-abort risk that governs `force_rate` does not apply. In `qlsm_plugins`, root directories target minqlx and `minqlxtended/` holds the ports; its `Makefile` builds each `.c` once and copies the result, and `make check` fails on drift.

**Presets:** `ConfigPreset.runtime` records which runtime a preset was saved from. Plugins are not portable between runtimes, so loading a preset onto a host of the other runtime goes through the compatibility gate described below (`frontend-react/src/utils/presetRuntimeCompat.js` flags the mismatch client-side and is consumed by the Preset Manager's Load tab) rather than being blocked outright.

**Cross-runtime preset compatibility gate:** `ui/plugin_compat.py` and `ui/preset_compat.py` split the decision from the I/O. `plugin_compat.classify()` is pure text analysis with no filesystem access, so it can only ever prove a `.py` file **incompatible** — its `scan_incompatibilities()` regex/tokenize scan finds it referencing an API the target runtime removed, or its `_scan_arities()` pass finds it registering an event handler whose parameter count doesn't match that event's dispatch arity on the target — never that a file is compatible, because finding nothing is not evidence about code the scanner doesn't understand. The one positive proof is a sha256 match against the target runtime's shipped plugin manifest (`ql-assets/data/<runtime>-plugins/manifest.json`, read by `preset_compat.baseline_hashes()`): a file byte-identical to what the target runtime ships under that name is `compatible`; everything else, flagged or not, is `unknown` and gets stripped right alongside anything flagged `incompatible`. `preset_compat.apply_compatibility()` is the I/O half — it fetches the target's baseline hashes and replacement candidates, classifies each `.py` file in the preset's `scripts/`, and returns a response with the stripped files removed from `scripts` plus a `compatibility` block (see `docs/api_reference.md`). Replacement candidates come from `preset_compat.replacement_scripts()`, which reads the target runtime's **default builtin preset** `scripts/` directory rather than the baseline plugin directory: the baseline also carries files that are always deployed and never operator-selectable (`serverchecker.py`) and lacks preset-only files such as `highfps.py`, while the default preset is exactly the set an operator can pick on a fresh instance of that runtime. Only a root-level file is ever offered a replacement — a file inside a preset's plugin subfolder is stripped and reported but never matched to one. A same-runtime load costs nothing: `apply_compatibility()` returns the very same response object it was given, unchanged, whenever `target_runtime` is absent or equals the preset's own runtime.

**Which strips reach the operator.** A preset's `scripts` map is not the operator's file list: `_read_preset_scripts()` lays the whole default catalog of the preset's *source* runtime down first and overlays the preset's own files on top, so a plain minqlx preset arrives carrying all 48 stock minqlx plugins verbatim — every one of them stripped against minqlxtended. `preset_compat.is_untouched_source_file()` decides whether a file is one the operator actually wrote or edited, **by content, not by name**, against two allow-lists either of which suffices: the source runtime's default preset (hashed by `source_catalog_digests()`) and the source runtime's baseline manifest (`baseline_hashes()`). Both are needed — the manifest is broader (63 files against 53) and for some files records different content, since QLSM's own minqlx default preset ships a customised `motd.py` while the manifest records upstream's. Checking one list alone mislabels in both directions: stock plugins the default preset does not carry read as the operator's own work, and a preset holding upstream's untouched `motd.py` reads as having modified it. The manifest is keyed by bare filename, so it is consulted for root-level paths only. An untouched stock file whose name the target also ships is swapped for the target's copy silently and listed in `compatibility.auto_accepted`; an untouched stock file with no counterpart that the preset did not have enabled is dropped silently. Only what is left — a file this preset customised, or one the target has no version of that the preset had enabled — lands in `compatibility.stripped` with a `kind` (`replaceable` / `helper` / `unavailable`) and a `from_catalog` flag saying whether it was a standard plugin. This is what keeps the dialog at a handful of rows instead of a 48-row wall of files nobody chose.

**Acceptance is not enablement.** `checked_plugins` drops only *reported* paths, so an auto-swapped plugin keeps whatever tick the preset gave it, and `mergeReplacements()` (`frontend-react/src/utils/presetCompatibility.js`) re-adds an accepted path only where the entry is flagged `originally_checked`. A cross-runtime load therefore reproduces the preset's own plugin selection rather than the target runtime's default one. Treating acceptance as enablement is what previously made confirming the dialog switch on the target runtime's entire default catalog.

**`auto_accepted` must reach the draft.** `combineAcceptedPaths()` unions it with the operator's ticks and both call sites send the result to `POST /api/drafts` — including the path where `stripped` is empty and no dialog opens. `_apply_runtime_filter()` deletes the source file and only writes back what it is handed, so dropping that list would leave the instance missing the target runtime's own standard plugins.

**Backups:** `ui/task_logic/backup_files.py` registers the operator tier (`data/shared-plugins/`, both runtimes) as the `plugins/shared-plugins` archive tree. The built-in tiers are image-owned and deliberately not captured, for the same reason `configs/presets/_builtin` is skipped: a restore must never replace a newer release's bundled plugins with an older copy. Archives written before the split carry `plugins/minqlx-plugins` and `plugins/minqlxtended-plugins` trees; restore only extracts prefixes listed in `backup_file_trees()`, so those are ignored.

**Operator Model:** Directory of named operators (`name`, `steam_id64` unique, `default_level` 0-5) assignable as Owner (`qlx_owner` in `server.cfg`) or Admin from the Owner & Admins tab (instance editors) or panel (preset pages). Managed via `operator_routes.py` at `/api/operators`. Admin levels live only in the instance's minqlx Redis permission keys; QLSM keeps no admin table. `ui/task_logic/permission_read.py` reads them for the tab's GET endpoint, together with each admin's last in-game name (`minqlx:players:<id>:current_name`, else the name-history list) for rows not in the directory, and `ui/task_logic/access_permission_sync.py` writes only the changes from a config save (and the Add Instance list once after deploy). `access.txt` only carries Quake Live's own `admin`/`mod`/`ban` role lines; `ui/admin_permissions.py` strips any leftover numeric `steamid|level` line on save.

## Host Runtime Upgrade

`POST /api/hosts/<id>/runtime-upgrade` moves one existing minqlx host to minqlxtended; the endpoints are documented in `docs/api_reference.md`. It is the only code path that changes `Host.runtime`. The flow is summarised in `docs/architecture.md` (Data Flow, Host Runtime Upgrade); this section records the contracts.

**Modules.** `ui/runtime_upgrade.py` (eligibility and the Host `runtime_upgrade` payload), `ui/runtime_upgrade_conversion.py` (config conversion from immutable captured inputs), `ui/runtime_upgrade_snapshot.py` (snapshot and staged restore), `ui/runtime_upgrade_presets.py` (fallback presets), `ui/runtime_upgrade_guard.py` (reservation guards), `ui/task_logic/host_runtime_upgrade*.py` (orchestrator, rollback, recovery, state, deps), and `ui/routes/host_runtime_upgrade_routes.py`.

**Eligibility.** `runtime == minqlx`, `status == ACTIVE`, `os_type` ubuntu with `os_version >= 24.04`, and every instance `RUNNING` or `STOPPED`. Anything else disables the action with a reason; minqlxtended hosts do not see it. The installer playbook's Python >= 3.12 assert remains the real gate and triggers rollback.

**Reservation and fingerprint.** `HostRuntimeUpgradeOperation` rows carry the state (`preparing`, `quiescing`, `installing`, `converting`, `configuring`, `rolling_back`, `recovery_required`, then terminal `succeeded`, `rolled_back` or `failed_preparation`), the fencing token and the captured inputs. A partial unique index allows one nonterminal row per host; that row is the host reservation, and `ui.runtime_upgrade_guard` makes other host and instance mutations, and backup import, refuse while it exists. The dry-run fingerprint is a content hash of source scripts (including enabled plugins that load from the shared minqlx pool with no copy in the instance; the dialog reports each as auto-accepted, replaceable or unavailable, and an unavailable one is switched off; a pool file that cannot be read is reported with the read error and fingerprinted as `unreadable`), plugin selections, configs, hooks, conversion settings and target replacement inputs; the POST refuses to start if it differs, and the worker re-validates it under exclusive ownership before any downtime.

**Plugin uploads.** A plugin that minqlxtended has no version of (an `unavailable` row) can be supplied by the operator in the dialog. Nothing is stored while the operator picks: `POST .../runtime-upgrade/validate-plugin` runs `ui/plugin_upload_validation.py` (`validate_plugin_upload`: text checks, 512 KiB per file, ASCII `<identifier>.py` name, parses, defines a top-level class of that name, `classify` against the target must not return incompatible) and returns the verdict `unknown`. The dialog keeps the text in browser state (`runtimeUploads.js`: one host-wide file per path, per-instance replace or remove overrides) and sends it once in the confirming POST as `uploaded_files` (deduplicated by path and text) plus `uploaded_file_ids` (instance id to path to file id), capped at 2 MiB per request. Under the locks `parse_uploads` re-validates every file against the freshly captured inputs: the path must be an `unavailable` row of that instance. The cleaned result is stored in `HostRuntimeUpgradeOperation.uploads_json` (nullable; NULL means none, for operations created before the column existed; not logged and not returned by the status endpoints). The fingerprint does not cover uploads. When the instance's config is converted, the files are written into the instance's `scripts/` after `filter_scripts_for_target`, replacing whatever the filter left, and `converted_plugin_selection` keeps those plugins enabled.

**Snapshots.** Complete operation-owned copies with a manifest and per-file digests are written to a private (0700, they hold RCON passwords) staging directory and published only after every copy, the metadata and the fallback presets succeed. Restores are staged and validated per instance before live files are replaced, and failures are isolated so later instances still recover. Artifacts are retained on failure.

**Installer and isolated dependencies.** `install_runtime.yml` does not re-run `setup_host.yml`, so firewall, Redis, `lan_rate_uses_hook` and the minqlx Python environment are untouched. It installs only missing additive prerequisites (`build-essential`, `git`, `python3-dev`, `python3-pip`, `python3-venv`) and never upgrades or removes packages; they stay after rollback. Remote state (lock, token, inventories, backups, staging) lives under `/var/lib/qlsm/runtime-ops` (root, 0700); a flock holder fences concurrent runs. A holder left behind by an operation the controller lists as terminal (its worker was killed mid-play and recovery rolled it back) is stopped by the next `acquire` (recorded pid and start time only) so the retry is not blocked until the holder's TTL. Python dependencies go into per-instance venvs under `/home/ql/runtime-deps/minqlxtended/` created and populated as `ql`, never system pip, and dependency errors fail the install. The unit sets `QLSM_PYTHON_DEPS=<venv>` and the minqlxtended launcher puts that venv first on the embedded interpreter's path. `QLInstance.python_deps_path` stores the venv, rollback clears it, and `Host.runtime_deps_isolated` makes instances created or redeployed later on an upgraded host use their own venv too. Every restart, config apply and deploy on such a host refreshes the venv in one `pip install` (core requirements plus the instance's synced `requirements.txt`) followed by `pip check`; when the venv already exists a pip failure only logs a `QLSM_PIP_WARN` line and the play continues, as on legacy hosts, while building a missing venv (a new instance, or a rebuilt one) fails the play on any error, since without its packages the instance could not import even its core dependencies. A new instance's venv (`/home/ql/runtime-deps/minqlxtended/instances/<id>`) is keyed by an id SQLite can reuse, so it holds a `.qlsm-owner` marker (instance id and creation time); a venv whose marker names another instance is removed and rebuilt as `ql`, and deleting the instance removes its venv. `update_instance_runtime.yml` is an idempotent per-instance playbook (engine, launcher, managed configs, plugins, hooks, service definition) that preserves baseq3 data outside managed files, Redis and plugin data, and never starts the service on its own.

**Outcomes.**
-   `succeeded`: host on minqlxtended, original running or stopped states restored.
-   `failed_preparation`: failed before anything was stopped (for example a changed fingerprint or snapshot failure); host back to its prior status, nothing restored.
-   `rolled_back`: failed after mutation began; host fully back on minqlx with every instance's config and state restored, host status `ACTIVE`, and the reason logged as `Upgrade failed: <reason>. Rolled back to minqlx.`
-   Recovery pending (`recovery_required`): rollback could not finish, the host is `ERROR` on `runtime = minqlx`, and the reservation stays. The reconciler scans every 60 s but retries a `recovery_required` operation at most every 5 minutes (`RETRY_INTERVAL_SECONDS`). Retries are not gated on reachability: an attempt against an unreachable host fails and the operation stays pending. There is no manual retry action.
A plugin that merely fails to load inside a running server is not a failure.

**Staging verification before release.** The orchestrator tests fake every remote call, so these are proven only on a staging host (an x86_64 Ubuntu 24.04 minqlx host with one RUNNING and one STOPPED instance, never production):
-   [ ] Full UI-driven upgrade: STOPPED is probed `inactive` (not `stray_process`/`unknown`), and each RUNNING instance passes readiness (serverchecker status from the venv's `redis>=5.1`, newer than `ActiveEnterTimestamp`, within 60 s).
-   [x] Forced rollback (for example a failing readiness): original unit, `LD_PRELOAD`, configs and RUNNING/STOPPED states return; the operation ends `rolled_back` with the host `ACTIVE`, the remote record is finalized, and a second attempt can take the lock.
-   [x] The remote flock holder survives a real SSH `script` session and is released by `runtime_op_release.yml`.
-   [ ] Verify that setup and rebuild apply `qlsm-python-deps.patch` to minqlxtended v1.1.1 and start with `QLSM_PYTHON_DEPS` unset.
-   [ ] With `match_demos` and `sv_demoRecord 1`, play back a completed match and check for ten seconds of final scores. Test a disconnect during intermission and a same-map restart.
-   [ ] `python3-config --ldflags --embed` contains `-lpython3.12` on stock Ubuntu 24.04.
-   [x] A new instance on an upgraded host gets its own venv under `/home/ql/runtime-deps/minqlxtended/instances/<id>`, its unit carries `QLSM_PYTHON_DEPS`, and a restart does not use system pip.

## Custom Runtime Lifecycle

A Standalone host with `runtime = custom` is pinned to one approved release of an addon-provided runtime. `POST /api/hosts/<id>/custom-runtime-update` (see `docs/api_reference.md`) updates it or rolls it back to the previous release. It reuses `HostRuntimeUpgradeOperation` and its reservation, reconciler and recovery, so the guards above apply. Code: `ui/custom_runtime_update.py` (preview and captured inputs), `ui/routes/custom_runtime_update_routes.py` (reservation) and `ui/task_logic/custom_runtime_update.py` / `custom_runtime_remote.py` (worker and remote steps). After the remote operation is finalized there is no rollback; a later readiness failure leaves the host in `ERROR` for the reconciler.

**Provider protection.** `ui/addons/runtime_protection.py` takes a provider lifecycle lock and refuses to remove or disable a provider that hosts depend on (`runtime_provider_in_use`, with `dependent_hosts`). Backups take the same maintenance lock, and backup export skips add-on state rows whose host or instance no longer exists so the strict import can always restore them.

## Testing Framework

The project uses pytest for testing, with fixtures defined in `tests/conftest.py`:

-   **app:** Creates a test Flask application with an in-memory SQLite database.
-   **client:** Provides a test client for making requests to the application.
-   **runner:** Provides a test CLI runner for testing CLI commands.
-   **app_context:** Provides an application context for tests that need it.
-   **Test Structure:** Tests are organized into separate files within the `tests/` directory based on the feature or module being tested (e.g., `test_db.py`, `test_host_routes.py`, `test_task_provision_host.py`).

## Automation Configuration

### Ansible (Host Setup & Instance Management)

-   **Configuration File:** Project-specific Ansible settings are managed in `ansible.cfg` located in the project root (`/home/rage/qlds-ui`). Includes `host_key_checking = False` under `[defaults]` to bypass SSH host key prompts for newly provisioned hosts.
-   **Inventory:** Ansible uses a combination of static and dynamic inventory files located within the `ansible/inventory/` directory (specified in `ansible.cfg`).
    -   **Static:** `ansible/inventory/hosts.yml` can define manually configured servers (if any).
    -   **Dynamic (Terraform Generated):** Terraform generates a unique inventory snippet file per provisioned host (e.g., `ansible/inventory/my-host-name_vultr_host.yml`) using the `templates/vultr_hosts.yml.tftpl` template. This file contains the host's IP, the specific SSH user (`ansible`), and the absolute path to the generated private key.
    -   **Combined Inventory:** Ansible automatically reads all `.yml` files within the specified inventory directory.
-   **Playbook Structure:**
    -   **`ansible/playbooks/setup_host.yml`:** Performs the initial one-time setup on a newly provisioned host. Installs prerequisites (including `iptables-persistent`, and `redis-server` only when the host runtime needs its own Redis), configures the firewall using a template (`ansible/templates/iptables.rules.j2`) that defines both filter and NAT rules which are applied atomically via `iptables-restore` and persisted, creates the `ql` user, installs base SteamCMD/QLDS and the host's selected minqlx **runtime** to its shared location (`/home/ql/qlds-base`, plus `/home/ql/minqlx-shared` or `/home/ql/minqlxtended-shared`), and syncs common assets (`/home/ql/assets/common`). minqlx is built from a pinned upstream commit with local patches from `ql-assets/patches/*.patch` applied on top before compiling (see `rebuild_minqlx.yml` below for the shared patch-apply mechanism); minqlxtended is built from its own pin with the explicit patch list under `ql-assets/patches/minqlxtended/`. Both pins and every other per-runtime path live in `ui/runtime.py` — see **Server Runtimes** above. Building minqlxtended asserts the host's Python is 3.12+ before compiling.
    -   **`ansible/playbooks/rebuild_minqlx.yml`:** Rebuilds minqlx from source and redeploys it to the shared location (`/home/ql/minqlx-shared`) without a full host setup. Clones `MinoMino/minqlx` at the pinned `minqlx_git_version` SHA, applies every `*.patch` file in `ql-assets/patches/` via `patch -p1 --forward`, compiles with `make`, and copies the resulting `minqlx.x64.so` and Python package to the shared location. Patches currently applied: `minqlx-reset-accuracy.patch` (adds `reset_player_stats`) and `minqlx-damage-event.patch` (backports the `damage` event/dispatcher and `DAMAGE_*` flag constants from the `mgaertne/minqlx` fork).
    -   **`ansible/playbooks/add_qlds_instance.yml`:** Adds a new QLDS instance to a pre-configured host. Creates the instance directory (`/home/ql/qlds-{id}`), copies shared resources (QLDS base, the host's runtime build, common assets) into the instance directory, syncs instance-specific configuration files from the UI server (`configs/<host>/<id>/`), installs instance-specific Python dependencies, and manages the systemd service. Every runtime-specific path (`runtime_shared_dir`, `runtime_plugins_dirname`, `launch_script`) is passed in from `ui.runtime.runtime_extravars()` rather than hardcoded in the playbook.
    -   **`ansible/playbooks/sync_instance_configs_and_restart.yml`:** Applies saved configuration changes to an existing instance. It syncs configs, factories, plugin drafts, and `user-hooks/` to the host, mirrors the whole shared runtime build (the engine `.so`, its launch script, and — for minqlx — the `minqlx/` Python package; minqlxtended ships `minqlxtended.zip` instead of an unpacked package) into the instance directory, re-renders the service unit with the current `LD_PRELOAD`, and restarts only when requested/required. Mirroring the whole directory rather than individual files is what lets a rebuilt runtime (see `setup_host.yml` and `rebuild_minqlx.yml` above) reach already-existing instances: the binary and the Python package/zip are two halves of the same build, and syncing only one half leaves patched event dispatchers unregistered at runtime.
    -   **`ansible/playbooks/update_instance_hooks.yml`:** System-hook maintenance path used by backend tasks to re-render a QLDS instance systemd unit with the current LD_PRELOAD value and daemon-reload systemd when a system hook changes outside the user Save Configuration flow.
    -   **`ansible/playbooks/manage_qlds_service.yml`:** Manages the `qlds@<id>.service` systemd service (start, stop, restart, delete service file).
    -   **`ansible/playbooks/get_qlds_logs.yml`:** Retrieves logs for a specific instance service.
    -   **`ansible/playbooks/setup_qlfilter.yml`:** Installs QLFilter (eBPF/XDP packet filter) on a target host.
    -   **`ansible/playbooks/remove_qlfilter.yml`:** Uninstalls QLFilter from a target host.
    -   **`ansible/playbooks/check_qlfilter_status.yml`:** Checks the installation and service status of QLFilter on a target host.
    -   *(Other playbooks like `sync_configs_and_restart.yml` may exist for specific update operations)*
-   **Playbook Execution:** Playbooks are executed via direct `subprocess` calls to the `ansible-playbook` CLI within RQ background tasks defined in `ui/tasks.py`, which call logic functions within the `ui/task_logic/` package.
    -   **Host Setup (`ui/task_logic/ansible_host_setup.py`):** The `setup_host_ansible_logic` function (called by the `setup_host_ansible` task, which is enqueued by `provision_host_logic` in `ui/task_logic/terraform_provision.py` after successful Terraform apply) executes `setup_host.yml` targeting the new host's IP using the generated SSH key.
    -   **Instance Management (`ui/task_logic/ansible_instance_mgmt.py`):** Functions like `deploy_instance_logic`, `restart_instance_logic`, `delete_instance_logic` execute the relevant playbooks (`add_qlds_instance.yml`, `manage_qlds_service.yml`). They retrieve host details (IP, user, key path) from the associated `Host` object in the database and pass necessary instance-specific information (like `id`, `port`, `qlds_args`, `host_name`) as extra variables (`-e`). The core playbook execution is handled by a helper in `ui/task_logic/ansible_runner.py`.
    -   **Runtime Status Polling (`ui/task_logic/server_status_poll.py`):** Periodically probes each host for live Redis status and systemd runtime identity, active state, and service start time. `ui/task_logic/service_runtime.py` samples target-host `time.monotonic()` immediately before `time.time()` to convert systemd's suspend-exclusive `ActiveEnterTimestampMonotonic` to epoch seconds. Its SSH deadline is 12 seconds: 3 for connection, 2 for Redis, 5 for systemd, and 2 for startup/authentication/cleanup/output headroom. `ui/task_logic/instance_runtime_reconciliation.py` conditionally promotes `UPDATED` only after a new invocation reports post-start live status.
    -   **QLFilter Management (`ui/task_logic/ansible_qlfilter_mgmt.py`):** Functions like `install_qlfilter_logic`, `uninstall_qlfilter_logic`, `check_qlfilter_status_logic` execute the QLFilter-related playbooks, targeting a specific host.
-   **QLDS Service Management Playbook (`manage_qlds_service.yml`):** Manages the `qlds@<id>.service` systemd service on the target host using the `ansible/templates/qlds@.service.j2` template.
    *   **Purpose:** Start, stop, restart, enable, disable, delete service file, or query the status of a specific QLDS instance service. Ensures persistence and allows dynamic command-line arguments.
    *   **Usage:** `ansible-playbook manage_qlds_service.yml -i <inventory> -l <target_host> --extra-vars "id=<instance_id> [service_state=<state>] [qlds_args='<args>'] [service_enabled=<yes|no>] [service_action=<action>]"`
    *   **States/Actions:** `service_state` (`started`, `stopped`, `restarted`, `status`) or `service_action` (`delete` - stops and removes service file).
    *   **Args:** `qlds_args` string is required for states that manage the service process (start, restart). Example: `qlds_args='+set net_port 27963 +set sv_hostname \"My Server\"'`
-   **QLDS Log Retrieval Playbook (`get_qlds_logs.yml`):** Retrieves systemd journal logs for a specific QLDS instance service.
    *   **Purpose:** Fetch recent logs generated by the service.
    *   **Usage:** `ansible-playbook get_qlds_logs.yml -i <inventory> -l <target_host> --extra-vars "id=<instance_id> [lines=<num_lines>]"`
    *   **Lines:** Defaults to 100 lines if not specified.
-   **Ansible Run Logging:**
    *   Detailed stdout and stderr from Ansible playbook executions (triggered by tasks in `ui/task_logic/ansible_instance_mgmt.py`) are no longer stored directly in the `QLInstance.logs` database field.
    *   Instead, these verbose logs are saved to individual files within the `logs/ansible_runs/` directory (e.g., `logs/ansible_runs/instance_<instance_id>_<task_name>_<job_id>_<timestamp>.log`). This is managed by the `save_ansible_run_log` function in `ui/task_logic/file_logger.py`.
    *   The `QLInstance.logs` database field now stores concise, timestamped status messages, including a reference to the path of the detailed log file.

### LD_PRELOAD Hooks

Per-instance user hook selections are stored on `QLInstance.ld_preload_hooks` as
a comma-separated list of uploaded `.so` filenames. In the user-facing save flow,
the Hooks tab sends those selections as `enabled_hooks` through
`PUT /api/instances/<id>/config`; the normal **Save Configuration** path validates the
list, drops entries whose binaries are not present in the instance `user-hooks/`
directory, persists the filtered order, and queues the config sync/restart task.
The dedicated user-facing `PUT /instances/<id>/hooks` route/client apply path has
been removed; hook file CRUD routes remain for upload, download, replace, rename,
delete, and description edits.

The **Add Instance** modal has the same Hooks tab, reusing the `HooksTab`
component in its instance-less mode (no `instanceId`, so file upload/delete/rename
are hidden — view, toggle, and reorder only). Because no instance exists yet, its
hook files come from the preset instead: `GET /api/presets/<id>` returns a
`user_hooks` list alongside `enabled_hooks`, seeded from the `default` preset on
open and refreshed whenever a preset is loaded. Toggling/reordering updates the
`enabled_hooks` array sent on `POST /api/instances`, which the create path filters
against the draft's copied `user-hooks/` — same replace-on-load semantics as the
edit flow.

`_build_ld_preload_paths()` in `ui/task_logic/ansible_instance_mgmt.py` converts
the stored user hook list into a colon-joined path string, prepending any active
system hooks whose filename is not in the host runtime's `excluded_system_hooks`
set (see **Server Runtimes** above — `force_rate.so` is always excluded on
minqlxtended). The system-hook task path remains available for backend-managed
system hooks such as `force_rate.so` when their predicates change outside the
user Save Configuration flow.

The `qlds@.service.j2` template emits `Environment=LD_PRELOAD=...` only when
the computed value is non-empty. Deploy, restart, LAN-rate reconfigure, and Save
Configuration flows pass the same `ld_preload_paths` extra-var so later unit
re-renders preserve hook state. `sync_instance_configs_and_restart.yml` now syncs
`user-hooks/` to the game host as part of Save Configuration before templating the
unit; running instances with hook changes force a restart, while stopped instances
are templated and left stopped.

### Terraform Run Logging

Detailed stdout and stderr from Terraform CLI executions (triggered by tasks in `ui/task_logic/terraform_provision.py` and `ui/task_logic/terraform_destroy.py`) are no longer stored directly in the `Host.logs` database field.

Instead, these verbose logs are saved to individual files within the `logs/terraform_runs/` directory (e.g., `logs/terraform_runs/host_<host_id>_<task_name>_<command>_<job_id>_<timestamp>.log`). This is managed by the `save_terraform_run_log` function in `ui/task_logic/file_logger.py`.

The `Host.logs` database field now stores concise, timestamped status messages, including a reference to the path of the detailed log file for each Terraform command executed.

### QLDS CPU Affinity

When a host has more than one CPU, QLSM assigns each QLDS instance a persisted Linux CPU index using a least-used strategy. The assignment is stored on `QLInstance.cpu_affinity`; the detected or inferred host CPU count is stored on `Host.cpu_count`.

Service files render systemd `CPUAffinity=<cpu>` only when an assignment exists. One CPU hosts and hosts with unknown CPU counts omit affinity and use normal Linux scheduling. Existing instances are not restarted or rewritten during upgrade; they get affinity on the next QLSM-managed service render, or after manual DB assignment plus an instance restart.

### QLDS unit enablement invariant

A `qlds@<port>` systemd unit is `enabled` (auto-starts on host boot) **if and only
if** the instance's intended state is "running":

- **Stop** (`manage_qlds_service.yml`, `service_state: stopped`) → `enabled: no`
- **Start / restart / deploy / config-apply-with-restart** → `enabled: yes`
- **Config-apply-without-restart** → enablement left untouched

This ensures a deliberately `STOPPED` instance stays stopped across host reboots
(including the auto-restart timer), which keeps the panel status accurate.

After deploying this change to a host that already has stopped instances, run the
one-shot backfill to clear stale enable symlinks:

```bash
flask reconcile-service-enablement
```

**Preconditions / safety:** the backfill executes `manage_qlds_service.yml` from the
repo working copy on the UI host and SSHes to every target host, so run it only
**after** the updated playbook is live on the UI server, and ideally when target
hosts are reachable. It is safe against unreachable hosts: a `STOPPED` instance whose
stop run fails is restored to `STOPPED` (never left `ERROR`), failures are tallied,
and the command exits non-zero so a deploy script can detect a partial run and
re-run later.

### Server Log Archiving

Before this feature, `filter_mode=all` on `GET /instances/<id>/remote-logs` read the entire journald unit via `fetch_instance_remote_logs()`/`fetch_instance_logs.yml` under the same 30-second Ansible timeout used for every other remote-log fetch (`ui/task_logic/ansible_instance_mgmt.py:943`). A long-lived, high-traffic instance's journal can be large enough for that unbounded read to exceed the timeout. journald remains the log sink and `ansible/templates/qlds@.service.j2` is unchanged — archiving is a read-side addition, not a change to how QLDS logs.

-   **Shared task file (`ansible/playbooks/tasks/server_log_archiving.yml`):** Installs the archiving script, its logrotate policy, and the systemd timer that drives it. Included by both `setup_host.yml` (new hosts) and `setup_server_log_archiving.yml` (existing hosts, run manually); `fetch_server_log_archive.yml` also includes it on demand (see below).
-   **Archive script (`/usr/local/bin/qlsm-archive-serverlogs.sh`):** For each numeric `/home/ql/qlds-<port>/` directory (non-numeric suffixes such as `qlds-base` are skipped), appends new entries from `journalctl -u qlds@<port>.service --cursor-file=/var/lib/qlsm/logcursor-<port>` into `<dir>/serverlogs/server.log`, then runs `logrotate -s /var/lib/qlsm/logrotate.state /etc/qlsm/qlds-serverlogs.conf`. An instance's first sighting seeds its cursor at the journal tail (`journalctl -n0 --cursor-file=...`, emitting nothing) and immediately creates an empty `server.log`, rather than exporting existing history. This is start-fresh, not backfilled, while ensuring a healthy instance never reports that the live file is missing. The cursor file is removed on instance delete (`manage_qlds_service.yml`).
-   **Timer (`qlsm-archive-serverlogs.timer`):** `OnBootSec=2min`, `OnUnitActiveSec=5min`, `AccuracySec=30s`, running the oneshot `qlsm-archive-serverlogs.service`.
-   **logrotate policy (`/etc/qlsm/qlds-serverlogs.conf`):** `/home/ql/qlds-*/serverlogs/server.log { daily; maxsize 10M; rotate 90; compress; delaycompress; dateext; dateformat -%Y%m%d-%H%M%S; missingok; notifempty; su ql ql; create 0644 ql ql }`. It is deployed outside `/etc/logrotate.d/` with its own state file (`/var/lib/qlsm/logrotate.state`) specifically so the distro's cron-driven logrotate run can never race the timer-driven one over the same log file. `dateformat` includes the time, not just the date: `maxsize` can trigger a second rotation on the same calendar day, and a date-only suffix would already be taken by the first rotation, causing logrotate to silently skip the second one. `delaycompress` leaves the newest rotated file uncompressed for one cycle, so the archive listing (`SERVER_LOG_FILENAME_RE` in `ui/task_logic/ansible_server_log_archives.py`) treats the `.gz` suffix as optional.
-   **Storage:** with `rotate 90` and `maxsize 10M`, retained archive size per instance is bounded above by 90 × 10 MB = 900 MB uncompressed in the worst case (every rotation hitting the size cap); `compress` reduces all but the newest rotated file, and text server logs typically compress well, so realistic steady-state usage is well under that bound. Actual growth depends on instance traffic and log verbosity — there is no fixed per-day figure.
-   **Self-provisioning:** `fetch_server_log_archive.yml` (the read playbook) checks both `/etc/systemd/system/qlsm-archive-serverlogs.timer` and its `timers.target.wants` enable symlink, and re-runs `tasks/server_log_archiving.yml` if either is missing. This lets a host provisioned before the feature serve an archive read and recovers from a partial install that wrote the unit but failed to enable it. The gate uses late provisioning artifacts rather than the archive script because the script is deployed first and cannot prove that the logrotate policy or timer setup completed.
-   **Read path:** For the current source, `filter_mode=lines` and `filter_mode=time` retain the existing journald path through `fetch_instance_remote_logs()`. Current `filter_mode=all` and archive `lines`/`all` use `fetch_server_log_archive.yml`, keeping every whole-file read bounded by rotation. The file playbook runs the archive script before reading only when `filename=server.log` — flushing an archive mid-read risks a concurrent rotation deleting the requested file. Content is transported via `ansible.builtin.fetch` with `become: false` (required for the fast SFTP path rather than a base64 slurp) into a local temp file, which `fetch_instance_server_log()` (`ui/task_logic/ansible_server_log_archives.py`) reads and returns; the temp directory is always cleaned up.

### Terraform (Host Provisioning)

-   **Terraform Modules:** Reusable Terraform modules (e.g., `terraform/modules/gcp_instance`, `terraform/modules/vultr_instance`) define the infrastructure for different cloud providers.
-   **Root Configuration:** A generalized root configuration exists for each provider (e.g., `terraform/vultr-root/main.tf`). This configuration utilizes the corresponding module.
-   **Workspace Strategy:** Terraform Workspaces are used to manage the state of each provisioned host independently using the same root configuration. Each host corresponds to a unique workspace (e.g., `cline-test-host`).
-   **Task Execution:** RQ background tasks defined in `ui/tasks.py` orchestrate Terraform execution using the `subprocess` module, calling logic functions within the `ui/task_logic/` package. The core command execution is handled by a helper in `ui/task_logic/terraform_runner.py`.
    -   **Provisioning (`ui/task_logic/terraform_provision.py` - `provision_host_logic` function):**
        *   Determines the correct Terraform root directory based on the selected provider.
        *   Generates a unique workspace name (based on the host name) and stores it in the `Host` database record.
        *   Runs `terraform init`, `terraform workspace new <ws_name>`, `terraform workspace select <ws_name>`.
        *   Runs `terraform apply` passing required variables (`instance_name`, `vultr_region`, `vultr_plan`) via `-var` flags and using `-auto-approve`.
        *   Runs `terraform output -json` to capture outputs.
        *   Parses JSON output to retrieve `main_ip` and `private_key_path`.
        *   Updates the `Host` record in the database with the IP and key path.
        *   **Enqueues the `setup_host_ansible` task (which calls logic in `ui/task_logic/ansible_host_setup.py`) to run `setup_host.yml` on the new host.**
        *   The `setup_host_ansible_logic` function updates the `Host` status to `ACTIVE` on successful Ansible run.
    -   **Destruction (`ui/task_logic/terraform_destroy.py` - `destroy_host_logic` function):**
        *   Determines the Terraform root directory and workspace name from the `Host` record.
        *   Runs `terraform workspace select <ws_name>`.
        *   Runs `terraform destroy` with appropriate variables and `-auto-approve`.
        *   Runs `terraform workspace select default` and `terraform workspace delete <ws_name>` to clean up the workspace.
        *   Deletes the generated SSH key file (`ssh-keys/`) and Ansible inventory snippet (`ansible/inventory/`).
        *   Deletes the `Host` record from the database.
-   **Variable Passing:** User-selected provider, region, and machine size are stored in the `Host` database record and passed as variables (`-var="vultr_region=..."`, `-var="vultr_plan=..."`) to `terraform apply` and `destroy` commands by the background task. The host name is used for the `instance_name` variable and the workspace name.
-   **Startup Script:** The path to the `ansible_client_setup.sh` startup script is hardcoded within `terraform/vultr-root/main.tf` using `file("${path.root}/../startup_scripts/ansible_client_setup.sh")`.
-   **State Management:** Uses the default local backend with workspaces. State files are stored in `terraform/<provider>-root/terraform.tfstate.d/<workspace_name>/terraform.tfstate`. This is suitable for single-user operation but a remote backend (S3, GCS) is recommended for collaboration or production robustness.
-   **Output Handling:** Terraform outputs (`main_ip`, `private_key_path`) are captured by running `terraform output -json` in the task logic and stored in the corresponding `Host` record in the database.
-   **Inventory Snippet Generation:** The `terraform/vultr-root/main.tf` configuration uses a `local_file` resource to generate an Ansible inventory snippet (`ansible/inventory/<instance_name>_vultr_host.yml`) using the `templates/vultr_hosts.yml.tftpl` template. Absolute paths (`abspath("${path.root}/../../ansible/...")`) are used to ensure the file is created in the correct project directory.
-   **Security:** Secure handling of cloud provider credentials (via environment variables) and generated SSH keys is critical. SSH private keys generated by Terraform are stored in `ssh-keys/` with `0600` permissions, and their paths recorded in the database. The `destroy_host` task cleans up these keys.

## 99k LAN Rate Mode

The 99k LAN Rate Mode is a per-instance option that lets QLDS offer LAN-rate
settings to internet clients. On hosts migrated to the hook mechanism
(`Host.lan_rate_uses_hook = true`), QLSM enables this by activating the reserved
system hook `force_rate.so` through the same LD_PRELOAD/system-hook pipeline used
for hook maintenance. On legacy hosts, QLSM falls back to the older NAT-based
iptables path.

### Overview

When enabled, LAN rate mode:
1. Configures the QLDS server with LAN-specific settings (`sv_serverType 1`, `sv_lanForceRate 1`)
2. On migrated hosts, enables the `force_rate.so` system hook when templating the service unit
3. On legacy hosts, applies NAT/`route_localnet` rules so external clients appear as LAN clients

When disabled (default for internet servers):
1. Configures the QLDS server for internet mode (`sv_serverType 2`, `sv_lanForceRate 0`)
2. Removes the migrated-host system-hook predicate or legacy NAT behavior from the active service config

### Server Arguments

**LAN Rate Enabled:**
```
+set net_strict 1 +set sv_serverType 1 +set sv_lanForceRate 1
```

**LAN Rate Disabled (Internet Mode):**
```
+set sv_serverType 2 +set sv_lanForceRate 0
```

### Implementation Details

-   **Database:** `lan_rate_enabled` boolean field on `QLInstance` model (default: `false`); `Host.lan_rate_uses_hook` selects migrated hook-based handling versus the legacy NAT path.
-   **API Endpoint:** `PUT /api/instances/<id>/lan-rate` toggles LAN rate on existing instances.
-   **Migrated host path:** `reconfigure_instance_lan_rate_logic()` delegates to `apply_instance_hooks_logic(..., restart_service=True)`, which re-renders the unit with current LD_PRELOAD paths and restarts the instance.
-   **Legacy host path:** `update_instance_lan_rate.yml` updates systemd arguments, reconciles per-instance NAT rules, and restarts the service.
-   **Host setup/migration:** setup and migration tasks install/sync `force_rate.so` and mark hosts as hook-capable when the system-hook path is available.
-   **Runtimes:** `_build_qlds_args_string()` (`ui/task_logic/ansible_instance_mgmt.py`) sets `sv_lanForceRate` from `effective_lan_rate(instance)`, which is `instance.lan_rate_enabled` on minqlx and unconditionally `True` on minqlxtended. That override is a QLSM product decision — QLSM runs minqlxtended hosts at 99k and does not offer 25k there — not a claim about engine behaviour: the cvar itself is live on both runtimes and has been since the initial public release. The `force_rate.so` exclusion on minqlxtended (see **Server Runtimes** above) is a separate concern — it avoids double-patching a function prologue minqlxtended patches itself — and does not gate this cvar.
-   **Stored vs. effective:** `lan_rate_forced_on(host)` and `effective_lan_rate(instance)` live in `ui/lan_rate_policy.py`. The stored `QLInstance.lan_rate_enabled` column is deliberately *not* forced to `True` on minqlxtended: a preset saved from such an instance would then carry `lan_rate_enabled: true` and silently switch 99k on when loaded onto a minqlx host, where the toggle is the operator's to choose. Every UI surface that shows the setting must render the effective value (`isLanRateForcedOn()` in the frontend mirror), so what the operator sees equals the cvar the backend emits. `tests/test_instance_runtime_paths.py::test_minqlxtended_always_emits_sv_lanforcerate_1` pins that on the generated argument string.
-   **Policy mirrors:** `ui/lan_rate_policy.py` and `frontend-react/src/utils/lanRateCompatibility.js` implement the same compatibility rules and are deliberate mirrors of each other; see [LAN Rate Policy Mirrors](development_guidelines.md#lan-rate-policy-mirrors) in Development Guidelines.

### Frontend

-   **Add Instance Form:** Checkbox to enable LAN rate mode (default: unchecked)
-   **Instance Details Modal:** Toggle switch to enable/disable LAN rate on existing instances
