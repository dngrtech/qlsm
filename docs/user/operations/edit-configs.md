# Edit Configs, Plugins, Factories, And Hooks

## Configuration Files

The **Config** tab uses the file manager. These protected baseline files are always present:

- `server.cfg`
- `mappool.txt`
- `access.txt`
- `workshop.txt`

Protected files can be edited, but they cannot be renamed or deleted. You can also add custom flat `.cfg` and `.txt` files with **New** or **Upload**. Custom config files can be renamed or deleted.

In `workshop.txt`, hover over a Workshop item ID to preview the item: its thumbnail, title, and a short description from Steam, with an **Open in Steam** link to the full Workshop page. Unknown IDs show **Workshop item not found**.

You can also create **subfolders** (one level deep) to hold `.ent` entity override files. Use the **New** dropdown and choose **New Folder** to create a subfolder, then add `.ent` files inside it. Subfolders and the `.ent` files within them can be renamed or deleted via the row context menu (⋮).

![](../images/instance-edit-config.png)

## Owner & Admins

The **Owner & Admins** tab, to the right of **Hooks**, lets you assign people
from the [Operators](../administration/operators.md) directory without
hand-editing `server.cfg` or `access.txt`. Pick an **Owner** to write
`qlx_owner`, or add an operator as an **Admin** with a level from 1 to 5.
The admin list is read straight from the server's minqlx Redis database as
soon as the window opens, so it includes anyone promoted in-game with
`!setperm`. See [Operators](../administration/operators.md#assign-owner-or-admin).

![Owner & Admins panel](../images/owner-admins-panel.png)

When you click **Save Configuration**, QLSM writes only the admins you changed
in the tab: an added admin gets their level, a removed one goes back to 0.
Everyone else on the server is left alone, and nothing is re-applied on later
saves or restarts. Changes can take up to about 30 seconds to apply in-game. If
the write fails, a warning appears in the instance log. See
[What Happens When You Save](../administration/operators.md#what-happens-when-you-save).

Any numeric `steamid|level` line left in `access.txt` from an older QLSM
version is stripped out automatically whenever the file is saved — Quake
Live's own `admin`, `mod` and `ban` lines are left untouched. The editor's
autocomplete now inserts a bare SteamID rather than a `steamid|level` line.


## Editor Buttons

The file manager includes these controls where the file type supports them:

- Create a new file
- Upload file content <img class="docs-inline-icon" src="../../images/file-upload-button.png" width="34" />
- Rename or delete a selected custom file
- Copy content <img class="docs-inline-icon" src="../../images/file-copy-button.png" width="34" />
- Expand to full-screen editor <img class="docs-inline-icon" src="../../images/expand-fulls-screen-button.png" width="34" />

Use **Upload** when you want to bring in an existing file from another server. Use **Copy** when you want to export the current text. Use **Expand** when you need more room for editing.

## Linting

- `server.cfg` shows inline lint diagnostics.
- In the deploy form, instance creation is blocked if `server.cfg` has blocking lint errors.

## Autocomplete

In `.cfg` files the editor suggests console commands at the start of a line, and cvar names after `set` or `seta`. Each suggestion shows a short description and, underneath it, **where that description came from** — so a line that was read off the cvar's name is never mistaken for a verified fact.

![Cvar autocomplete in server.cfg, with the description panel open](../images/cvar-autocomplete.png)

Two things are suggested, from two different places:

- **Engine and server cvars** come from the catalog the server keeps in `ui/data/ql_cvar_catalog.json`. It lists every cvar a live Quake Live dedicated server registers (a `listcvars` dump), with descriptions taken from the game's own annotated `server.cfg`, from its factory definitions, and from verified reference notes. Bitmask settings such as `g_startingWeapons` and `g_voteFlags` show their bit table, and settings the official factories use show real example values. Regenerate the catalog with `python scripts/gen_cvar_catalog.py` after refreshing its inputs in `scripts/cvar-catalog/`.
- **Plugin (`qlx_`) cvars** come from the plugins of the server you are editing, read from each plugin's `<plugin>.ql-plugin.json` manifest. Plugins that are enabled are offered first, plugins that are only present are offered below them, and a plugin that isn't on this server is not offered at all. A plugin you uploaded yourself counts exactly as much as a bundled one.

Cvars QLSM sets itself (ports, passwords, Redis, plugin list) are marked as app-managed, the same ones the linter flags when you set them by hand.

`.factories` files get their own suggestions: the keys of a factory definition, the base gametypes for `basegt`, and cvar names inside the `cvars` block — with the cvars the game's own factories actually use offered first.

## Restart After Saving

<img src="../../images/forced-restart.png" width="220" />

- If **Restart after saving** is enabled, QLSM syncs the updated config to the instance and immediately restarts it, so the new config is applied right away.
- If **Restart after saving** is disabled, QLSM still pushes and syncs the updated config to the instance, but it is not applied until that instance is restarted later.

When restart is skipped, the instance remains **Updated** until QLSM confirms that
the service has started a new runtime and that runtime has reported live status.
This applies to both configuration saves and Workshop updates and also covers the
next scheduled auto-restart. An instance that was already stopped remains
**Stopped** after a no-restart Workshop update.

When a managed or manual restart is requested through QLSM, the instance returns
to **Running** promptly after Ansible completes.

**Restart after saving** starts on, unless **Defer restarts** is on under
**Settings** → **Instance Restarts**: then it starts off for every save. Some
changes always restart a running or **Updated** instance whatever the toggle
says, and the toggle is greyed out with the reason: changing hooks (the old
hooks would stay loaded otherwise) and switching **99k LAN Rate**.

### Pending changes

An **Updated** instance has its status badge as a button. Click it to open
**Pending changes**: every save, plugin update or Workshop update made since
the last restart, oldest first, with the changed files as a diff (binary and
very large files by name only) and changed settings such as the server
hostname, enabled plugins, enabled hooks or 99k LAN rate. **Restart now**
applies them all. Any restart clears the list: this button, a scheduled
auto-restart, a crash or a host reboot.

## Managed `server.cfg` Cvars

QLSM applies several runtime cvars outside the raw `server.cfg` text during deploy, restart, and config apply.

These cvars are ignored by QLSM regardless of whether they are present in `server.cfg`.

| Cvar | How QLSM manages it | Effect of value in `server.cfg` |
| --- | --- | --- |
| `net_ip` | Forced by QLSM. | Ignored. QLSM always injects `""` (binds all interfaces, required for 99k LAN rate to work). |
| `net_port` | Stored as the instance port and passed at launch. | Ignored. A value in `server.cfg` does not change the instance port. |
| `sv_serverType` | Controlled by the 99k LAN rate toggle. | Ignored. QLSM injects `1` when 99k LAN rate is enabled, otherwise `2`. On minqlxtended hosts QLSM always injects `1`. |
| `sv_lanForceRate` | Controlled by the 99k LAN rate toggle. | Ignored. QLSM injects `1` when 99k LAN rate is enabled, otherwise `0`. On minqlxtended hosts QLSM always injects `1` — see [99k LAN Rate](../features/99k-lan-rate.md). |
| `net_strict` | Forced by QLSM. | Ignored. QLSM always injects `1`. |
| `qlx_redisAddress` | Forced by QLSM. | Ignored. TCP hosts: `127.0.0.1:6379`. Socket-enabled hosts: `/var/run/redis/redis.sock`. |
| `qlx_redisUnixSocket` | Forced by QLSM. | Ignored. Set to `1` on socket-enabled hosts; omitted on TCP hosts. |
| `qlx_redisPassword` | Forced by QLSM. | Ignored. QLSM injects the backend Redis password (self-host only). |
| `qlx_redisDatabase` | Chosen when the instance is created ([Deploy A New Instance](../getting-started/deploy-new-instance.md)), otherwise derived from the instance port. | Ignored. QLSM injects the chosen DB, or `port - 27959` if none was chosen. |
| `fs_homepath` | Derived from the instance port. | Ignored. QLSM injects `/home/ql/qlds-<port>`. |
| `qlx_pluginsPath` | Derived from `fs_homepath`. | Ignored. QLSM injects the instance minqlx plugin path. |
| `zmq_rcon_enable` | Forced by QLSM. | Ignored. QLSM always injects `1`. |
| `zmq_rcon_port` | Deterministically generated from the game port. | Ignored. QLSM injects `28888 + (port - 27960)`. |
| `zmq_rcon_password` | Generated and stored by QLSM. | Ignored. QLSM injects the instance secret. |
| `zmq_stats_port` | Deterministically generated from the game port. | Ignored. QLSM injects `29999 + (port - 27960)`. |
| `zmq_stats_password` | Generated and stored by QLSM. | Ignored. QLSM injects the instance secret. |
| `qlx_plugins` | Built from the **Plugins** tab selection. | Ignored. QLSM injects the Plugins tab selection. |

### What the command line looks like

QLSM assembles all managed cvars into a single argument string that is passed to the QLDS binary at launch. The two examples below use real variable names from the instance record.

**Example command line arguments with 99k LAN rate enabled** (`sv_serverType 1`, `sv_lanForceRate 1`):

```
/home/ql/qlds-$port/run_server_x64_minqlx.sh
  +set sv_serverType 1
  +set sv_lanForceRate 1
  +set net_strict 1
  +set net_port $port
  +set sv_hostname "$hostname"
  +set qlx_redisAddress "127.0.0.1:6379"
  +set qlx_redisPassword "$redis_password"
  +set qlx_redisDatabase $redis_db_index
  +set fs_homepath /home/ql/qlds-$port
  +set qlx_pluginsPath /home/ql/qlds-$port/minqlx-plugins
  +set zmq_rcon_enable 1
  +set zmq_rcon_port $zmq_rcon_port
  +set zmq_rcon_password "$zmq_rcon_password"
  +set zmq_stats_port $zmq_stats_port
  +set zmq_stats_password "$zmq_stats_password"
  +set qlx_plugins "names of plugins from the Plugins tab selection"
```

**Socket-enabled host — Redis-specific args only** (cloud or standalone after Re-run Host Setup). All other managed cvars are the same as the example above; only the Redis lines differ:

```
+set qlx_redisAddress "/var/run/redis/redis.sock"
+set qlx_redisUnixSocket 1
+set qlx_redisDatabase $redis_db_index
```

## Plugins

The `Plugins` tab manages Python plugins for this instance:

- folders and files in the plugin tree
- `.py`, `.txt`, native `.so` plugin files, and font files (`.ttf`, `.otf`, `.ttc`, `.otc`, `.woff`, `.woff2`, `.eot`, `.fon`, `.fnt`, `.pfb`, `.pfa`, `.pfm`, `.afm`) for plugins that bundle a font asset
- checkbox selection for which Python plugins are included in `qlx_plugins` — top-level
  `.py` files only. Files inside a subfolder have no checkbox: expand the folder and hover
  the info icon beside its name for the reason. Top-level `__init__.py` carries its own
  info icon in place of a checkbox.
- `Validate` button for checking Python plugin files
- binary file details and descriptions for `.so` files

![](../images/plugins.png)

### Shared Plugins

The list also includes plugins from QLSM's shared plugin folder for the host's runtime that this instance or preset doesn't have its own copy of. That folder is the plugins QLSM ships with, plus anything in `data/shared-plugins/minqlx/` or `data/shared-plugins/minqlxtended/` under your QLSM install (a downloaded plugin with the same name as a built-in one takes its place). They're marked **shared**. That covers plugins you download from a [plugin repository](plugin-repositories.md).

- Tick a shared plugin like any other. Deploying copies it from the host's shared folder into the instance.
- A shared plugin must be on the host before you enable it. A row marked **not on host** in place of **shared** is not there yet: click the upload icon next to it to push QLSM's shared folder to the host, or run [Check for Updates](check-for-updates.md). The badge clears once the host has the file. If the host is not Active or cannot be reached, the tab says "Host pool status unavailable" and shows no badges.
- Shared plugins can't be renamed or deleted here, but you can view their code.
- Editing a shared plugin's code saves a copy into this instance or preset. The row then loses its **shared** mark, and this configuration keeps its own copy instead of receiving updates to the shared one.
- When the instance or preset has its own file with the same name, only that copy is listed.
- The Add Instance form lists shared plugins once a host is selected, since the host decides the runtime.

Use **New**, **Upload**, **Rename**, and **Delete** to stage plugin file changes. Plugin changes are saved through a draft workspace while the modal or deploy form is open; they are committed to the instance or preset only when you save, update, or create.

`.so` files are shown as binary files instead of text. You can replace the binary and add a short description so the file is easier to identify later.

Font files are shown the same way — binary, download/replace-only — but without the description field. Like any other file in this tab, they always sync to the instance or preset; there's no separate "enable" toggle for a font, since it's just an asset your plugin's own code loads at runtime.

### Record match demos on minqlxtended

On a host built or rebuilt with minqlxtended v1.1.1, sync the shared plugins, enable **match_demos** in **Plugins**, set `set sv_demoRecord "1"` in `server.cfg`, then save and restart the instance. Each player gets a separate demo with about ten seconds of the final scoreboard. A disconnect, map change or restart can end the recording sooner.

If you previously used `sv_demoCut 1`, enable **match_demos** when upgrading to keep per-match archives. Remove `sv_demoCut` and move any custom `sv_demoCutJoinLead` value to `qlx_matchDemosJoinLead` (default 15 seconds). Set `qlx_matchDemosKeepCaptures 1` to keep raw recordings alongside the match files.

### Python Dependency Auto-Install

On built-in runtimes, QLSM runs `pip install -r requirements.txt` when you deploy or sync configs if your plugin directory contains that file.

If pip encounters an error (e.g. a package unavailable on the host Python version), QLSM logs a warning but does not fail the deploy. Check the instance logs if a plugin behaves unexpectedly after a fresh deploy.

On Custom hosts, the pinned addon supplies Python plugin dependencies during host setup. QLSM skips per-instance `scripts/requirements.txt`.

### Validate Plugin

The **Validate** button appears when a Python plugin file is open. Use it to check the current editor contents for errors before saving or applying plugin changes.

When validation succeeds, QLSM confirms that the current plugin file passed its Python checks.

![Successful plugin validation](../images/validate-success.png)

When validation fails, QLSM shows line-level errors above the editor. Fix the reported lines, then run `Validate` again.

![Failed plugin validation](../images/validate-failure.png)

### Plugin Settings (Cvars)

A plugin can ship an optional `<plugin>.ql-plugin.json` file next to its `.py` file with metadata QLSM reads and displays — none of this is required for the plugin to work as a plain checkbox.

The central plugin pool (QLSM's built-in plugins plus your downloaded ones in `data/shared-plugins/`) is the source of truth: if it has a manifest for a plugin with that filename, that's what's used everywhere the plugin appears — a preset or instance's own copy is not checked, even if it has its own (possibly outdated) sidecar. A local sidecar only applies as a fallback for a plugin the pool doesn't have at all, e.g. a custom/one-off plugin written directly for one preset or instance. This means metadata for a pool plugin can't drift between presets and instances, and updating the pool's manifest (adding `cvars`, for example) applies everywhere immediately, including already-deployed instances, without re-copying anything by hand.

If that file declares a `cvars` list, a settings (gear) icon appears next to the plugin's row. Click it to edit the plugin's cvars directly, instead of hand-editing `server.cfg`:

- **Toggle** for `bool` cvars.
- **Number field** (with min/max, when the manifest sets them) for `number` cvars.
- **Text field** for `string` cvars.

![The plugin settings dialog for a plugin that declares cvars](../images/plugin-cvars-modal.png)

Saving writes each edited cvar as a `set <cvar> "<value>"` line into `server.cfg` — the same mechanism used to sync the **Hostname** field with `sv_hostname`. Only settings you change are written. Settings you don't touch are left as they are: an existing line stays unchanged, and a setting with no line gets no new one, so the plugin keeps using its own default (including a new default from a later plugin update). Saving without changes leaves `server.cfg` untouched. Clearing a text field writes it as `""`. This is plain text editing under the hood, so it's still visible and editable directly in the **Config** tab afterward.

This is available both when editing an existing instance's config and when deploying a new instance.


## Load Preset

**Load preset** in the config editor fills the form with a preset's configs, factories and plugin selection. A few values belong to the server, not to the preset, so the server keeps its own for them:

- everything QLSM sets on the server's launch line: `sv_hostname`, the ports, the `zmq_` and Redis settings and the rest of the [managed cvars](#managed-servercfg-cvars). `qlx_plugins` is not among them: the plugin list comes from the preset.
- cvars an addon reserves for the server. An addon declares them through the `preset.keep_cvars` hook (see the addons README).
- plugin cvars the plugin's manifest marks `"per_server": true`, for settings that must differ on every server:

```json
{ "cvar": "qlx_myServerId", "label": "Server id", "type": "string", "default": "", "per_server": true }
```

For each of these cvars the server keeps the `set` lines it has in its own `server.cfg`; a cvar the server has no line for gets none from the preset. Only plugins enabled on the server or ticked in the preset are read for `per_server`.

A hostname you typed into the **Hostname** field before loading is kept as well.

A legacy preset without a recorded plugin selection keeps the server’s enabled plugins and scripts. It can still add bundled hook files.

A preset with an admin list no longer replaces the server's admins: QLSM compares it with the list it reads from the server, and **Owner & Admins** then shows the server's admins with the preset's changes applied (added, re-levelled, and removed where the preset leaves someone out). Save writes only those changes. If the server's admin list cannot be read, the preset's admins are not loaded and you are told so; the rest of the preset still loads.

While a preset is loading, **Load** is disabled; only the last load you started is applied, and a load still running when you close the editor is dropped. **Save Configuration** stays disabled until the preset's plugin list has been matched to its files.

## Bulk actions: Apply preset

**Bulk actions** in the header of the **Servers** page, tab **Apply preset**, loads one preset into many servers at once. It works like [Load Preset](#load-preset) for each server, with a preview before anything is changed.

![Bulk Actions Apply preset tab with a preview for two servers](../images/bulk-actions-apply-preset.png)

1. Choose a preset, then select the servers. A host checkbox selects all of its servers. Only servers on **Active** hosts can be selected.
2. **Keep each server's own value of** lists the cvars collected across the selected servers, with their sources. Each server keeps the cvars collected for it and any names you add. If a kept cvar has no line in that server’s `server.cfg`, the preset’s line is omitted. Clear a cvar’s checkbox to use the preset’s value. If a server’s list fails to load, use **Retry** before previewing. The preset controls `qlx_plugins`.
3. Click **Preview**. Review the plugin and hook changes, admin changes, 99k LAN rate, and file diffs for each server. QLSM skips rows marked **no changes**.
4. If the preset contains incompatible plugins, QLSM asks you to review them once per runtime. The dialog also lists plugins that will be dropped because no replacement exists. Cancelling leaves the affected servers unapplied.
5. Set **Restart servers to apply**, then click **Apply**. The restart setting starts off when **Defer restarts** is on or QLSM cannot read that setting. A 99k LAN rate change requires the restart option for servers that are still running. Hook changes, including reordering, can force a restart even with the option cleared. Review the restart count and click **Restart and apply** to confirm. Stopped servers stay stopped. If QLSM cannot read a server’s admin list, it skips the admin changes and reports this on the row.

Changing the preset, the ticked servers or the kept cvars discards the previews, so preview again before applying. Up to four servers are previewed or applied at a time.

Each server reports on its own row, and a failure on one does not stop the others: **queued** means the change was sent, **busy** means the server is already being changed, and **preview again** means the preset or the server changed after the preview, so no changes were made and **Apply** does not send it again. Run **Preview** again, then **Apply**. The dialog cannot be closed while an apply is running.

## Factories

The **Factories** tab controls factory files included in the deployment bundle.

- Only selected factory files are applied to the instance.
- If you edit a factory file here, the edited version is what gets applied.
- You can create, upload, rename, and delete flat `.factories` files.

![](../images/factories.png)


## Hooks

The **Hooks** tab manages LD_PRELOAD libraries — native `.so` files loaded into the QLDS process before it starts.

- **System hooks** are managed by QLSM and are read-only (e.g. `force_rate.so` when 99k LAN rate is on).
- **User hooks** are `.so` files you upload. You can enable/disable, reorder (drag), and delete them.

QLSM validates that uploaded files are ELF binaries. Non-ELF files are rejected at upload. If a hook binary is missing from the host, QLSM shows a warning row with an option to remove the stale entry.

Full guide: [LD_PRELOAD Hooks](../features/hooks.md)

## Related Pages

- [Deploy A New Instance](../getting-started/deploy-new-instance.md)
- [Instance Actions Menu](instance-actions-menu.md)
- [Presets And Default Config](../presets/overview.md)
- [99k LAN Rate](../features/99k-lan-rate.md)
- [LD_PRELOAD Hooks](../features/hooks.md)
