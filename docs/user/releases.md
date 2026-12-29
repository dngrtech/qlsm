# Release Notes

QLSM uses `v<major>.<minor>.<patch>` tags. Every merged pull request is listed as an individual release entry.

<div id="releases-table" markdown="1">

| Version | Date | PR | Changes |
| --- | --- | --- | --- |
| `v1.66.1` | 2026-12-28 | [#288](https://github.com/dngrtech/qlsm/pull/288) | The trash buttons for cvars and commands in the plugin manifest editor now have a tooltip and a screen reader name: **Remove cvar** and **Remove command**. |
| `v1.66.0` | 2026-12-17 | [#285](https://github.com/dngrtech/qlsm/pull/285) | The new `match_demos` plugin for minqlxtended v1.1.1 keeps about ten seconds of the final scoreboard in match demos. |
| `v1.65.0` | 2026-11-25 | [#284](https://github.com/dngrtech/qlsm/pull/284) | **Bulk actions** on the Servers page update plugins on every Active host, or apply one preset to many servers with a preview per server, in one dialog. Restarts are confirmed first, including the ones a hook change forces. |
| `v1.64.0` | 2026-11-25 | [#283](https://github.com/dngrtech/qlsm/pull/283) | Loading a preset into a server now goes through a server-side preview: per-server cvars (an addon's, or a plugin's marked `per_server`) and the hostname are kept, the admin list is compared with the server's instead of replaced, and an apply refuses when the preset or the server changed since the preview. |
| `v1.63.1` | 2026-11-25 | [#282](https://github.com/dngrtech/qlsm/pull/282) | Documentation deployments now retry once after a failure and use a unique upload for each workflow attempt. |
| `v1.63.0` | 2026-11-25 | [#278](https://github.com/dngrtech/qlsm/pull/278) | Saving a config or updating plugins without a restart now records what changed: click the **Updated** badge to review the pending files and settings, then restart. A new **Defer restarts** setting makes **Restart after saving** and **Restart to apply** start off by default; hook and 99k LAN rate changes still restart. |
| `v1.62.0` | 2026-11-25 | [#277](https://github.com/dngrtech/qlsm/pull/277) | Tasks no longer hold the database write lock while Ansible runs, so other actions stop failing with "database is locked" during a long deploy or restart. A task that still cannot save its result now leaves the instance or host in **Error** instead of stuck in a busy state, and restarts queued by plugin and Workshop updates are protected the same way as a manual restart. |
| `v1.61.0` | 2026-11-25 | [#279](https://github.com/dngrtech/qlsm/pull/279) | Enabled addons can add their own tabs to the Add Instance form, with host-specific options whose defaults are sent even when a tab stays unopened, and prepare the new instance before its first deploy. |
| `v1.60.0` | 2026-11-25 | [#280](https://github.com/dngrtech/qlsm/pull/280) | **Check for Updates** now also covers user presets, including the helper files of package-style plugins, from a **Plugin Updates** button on each preset. The host check reads the plugin pool over plain SSH, which is much faster than before. |
| `v1.59.0` | 2026-11-20 | [#281](https://github.com/dngrtech/qlsm/pull/281) | Custom runtime hosts can now be updated to another approved release, or rolled back, from the host. Removing or disabling an addon that a host's runtime depends on is refused, and backups now include add-on settings. |
| `v1.58.0` | 2026-11-17 | [#276](https://github.com/dngrtech/qlsm/pull/276) | New standalone hosts can use a **Custom** runtime supplied by an enabled addon. QLSM pins the selected build on the host and uses the provider's plugin API to choose compatible presets and plugins. |
| `v1.57.1` | 2026-11-11 | [#275](https://github.com/dngrtech/qlsm/pull/275) | Fixed self-host SSH failing on installs made with `git clone`, where `~/.qlsm-ssh` ended up owned by root. Existing installs are repaired on the next `docker compose up`. |
| `v1.57.0` | 2026-11-11 | [#272](https://github.com/dngrtech/qlsm/pull/272) | Edit and export addons alongside plugins in the repository manifest editor, while preserving plugin version, hash, dependency, and package metadata. |
| `v1.56.0` | 2026-11-11 | [#274](https://github.com/dngrtech/qlsm/pull/274) | The watchdog now also restarts an instance that crashed without exiting, with a new **Crash Check Wait** setting, and is turned on automatically for new hosts. |
| `v1.55.0` | 2026-11-10 | [#273](https://github.com/dngrtech/qlsm/pull/273) | In the Upgrade to minqlxtended dialog, you can now upload your own minqlxtended-compatible version of a plugin that would otherwise be switched off. |
| `v1.54.1` | 2026-11-09 | [#271](https://github.com/dngrtech/qlsm/pull/271) | In the Upgrade to minqlxtended dialog, plugins an instance doesn't have enabled are now marked **Not enabled**, greyed out, and listed after enabled ones, so they no longer look like they'd break a running server. |
| `v1.54.0` | 2026-11-08 | [#269](https://github.com/dngrtech/qlsm/pull/269) | minqlxtended hosts are now built with server-side demo capture (minqlxtended PR #8, with a one-line fix) applied on top of the pinned minqlxtended release, plus a guard that stops the server crashing when a bot sends a command while a match restarts. Hosts pick it up the next time they are set up or rebuilt. |
| `v1.53.0` | 2026-11-07 | [#268](https://github.com/dngrtech/qlsm/pull/268) | New minqlx hosts on Vultr are now deployed on Ubuntu 24.04, so they can be upgraded to minqlxtended. |
| `v1.52.0` | 2026-11-04 | [#267](https://github.com/dngrtech/qlsm/pull/267) | Existing minqlx hosts on Ubuntu 24.04 or newer can now be upgraded to minqlxtended from the host actions menu, with automatic rollback if anything fails. |
| `v1.51.2` | 2026-11-03 | [#266](https://github.com/dngrtech/qlsm/pull/266) | Hosts created before v1.51.0 now show their OS version too. Self deployments get it after updating with `qlsm-install.sh --update`. |
| `v1.51.1` | 2026-11-03 | [#265](https://github.com/dngrtech/qlsm/pull/265) | Pull request reviews now run several specialised Claude reviewers in parallel, and a verifier checks their findings before anything is posted. This is a development-only change with no effect on the running app. |
| `v1.51.0` | 2026-11-01 | [#264](https://github.com/dngrtech/qlsm/pull/264) | The host drawer now shows **OS** with the version (for example Ubuntu 24.04) instead of **OS Type**. Hosts created before this release show the distribution only. |
| `v1.50.4` | 2026-10-25 | [#262](https://github.com/dngrtech/qlsm/pull/262) | `setup-worktree.sh` now lists the default plugin repositories on new worktrees. |
| `v1.50.3` | 2026-10-23 | [#261](https://github.com/dngrtech/qlsm/pull/261) | Fixed the `lgacc` plugin's accuracy messages leaving players stuck or glitching after a death, and its numbers going wrong when `reset_acc` auto-reset is on. |
| `v1.50.2` | 2026-10-23 | [#256](https://github.com/dngrtech/qlsm/pull/256) | Loading a preset keeps the server hostname. |
| `v1.50.1` | 2026-10-22 | [#260](https://github.com/dngrtech/qlsm/pull/260) | Fixed `setup-worktree.sh` failing on macOS and picking an unsupported Python version. |
| `v1.50.0` | 2026-10-22 | [#259](https://github.com/dngrtech/qlsm/pull/259) | New installs also list the **ark-ql Plugins Repository** plugin repository under **Settings → Plugin Repositories**. |
| `v1.49.0` | 2026-10-22 | [#258](https://github.com/dngrtech/qlsm/pull/258) | Added the `lgacc` plugin: after each kill or death, shows you your lightning gun accuracy for that life and your opponent's, visible only to you. `!lgacc` toggles it and `!lgacc enemy` toggles the enemy line. |
| `v1.48.5` | 2026-10-22 | [#255](https://github.com/dngrtech/qlsm/pull/255) | Instances no longer stay stuck or flip to Error when a worker restart interrupts a job; the real server state is now detected. |
| `v1.48.4` | 2026-10-22 | [#257](https://github.com/dngrtech/qlsm/pull/257) | Save is now held while any file upload is in progress on the Configuration Files, Plugins and Factories tabs. |
| `v1.48.3` | 2026-10-21 | [#254](https://github.com/dngrtech/qlsm/pull/254) | Fixed Save not waiting for in-progress plugin uploads, which could leave uploaded files out of the deployment. |
| `v1.48.2` | 2026-10-21 | [#253](https://github.com/dngrtech/qlsm/pull/253) | Fixed nickname lifecycle bugs in the names plugin for both minqlx and minqlxtended. |
| `v1.48.1` | 2026-10-21 | [#252](https://github.com/dngrtech/qlsm/pull/252) | Autokick now rejects players whose nickname matches the regex patterns when they connect. |
| `v1.48.0` | 2026-10-20 | [#251](https://github.com/dngrtech/qlsm/pull/251) | Added stored notifications, a navbar bell, and addon hooks, navigation, and menu status extensions; improved standalone host onboarding, setup error handling, and plugin helper-package updates. |
| `v1.47.9` | 2026-10-13 | [#250](https://github.com/dngrtech/qlsm/pull/250) | Increased and made configurable the web request-thread pool so open Socket.IO connections do not exhaust the previous 12-thread capacity and stall the Servers page. |
| `v1.47.8` | 2026-10-13 | [#247](https://github.com/dngrtech/qlsm/pull/247) | Fixed live status and player counts not showing for game hosts running Python 3.14. |
| `v1.47.7` | 2026-10-12 | [#249](https://github.com/dngrtech/qlsm/pull/249) | Fixed the **Restart QLSM** reminder disappearing after dismissing the prompt or reinstalling an addon at the same version; a **Restart QLSM** button now stays in the top bar until QLSM restarts. |
| `v1.47.6` | 2026-10-12 | [#248](https://github.com/dngrtech/qlsm/pull/248) | Addon payload sync now reaches standalone and self hosts. |
| `v1.47.5` | 2026-10-12 | [#245](https://github.com/dngrtech/qlsm/pull/245) | Fixed addon playbooks failing to run when pushing an addon's host configuration. |
| `v1.47.4` | 2026-10-10 | [#246](https://github.com/dngrtech/qlsm/pull/246) | Added a hosted **Repository Manifest Editor** so anyone can build a `qlsm-repository.json` for their plugin repository without running QLSM. |
| `v1.47.3` | 2026-10-07 | [#243](https://github.com/dngrtech/qlsm/pull/243) | Fixed **Restart QLSM** sometimes staying on "Restarting…" forever, and reloading the page before the restarted QLSM was actually serving. |
| `v1.47.2` | 2026-10-07 | [#242](https://github.com/dngrtech/qlsm/pull/242) | Bug fixes and improvements. |
| `v1.47.1` | 2026-10-03 | [#241](https://github.com/dngrtech/qlsm/pull/241) | Bug fixes and improvements. |
| `v1.47.0` | 2026-10-03 | [#240](https://github.com/dngrtech/qlsm/pull/240) | Addon setup hooks now apply to standalone and self hosts. |
| `v1.46.2` | 2026-10-02 | [#239](https://github.com/dngrtech/qlsm/pull/239) | Bug fixes and improvements. |
| `v1.46.1` | 2026-10-01 | [#238](https://github.com/dngrtech/qlsm/pull/238) | Bug fixes and improvements. |
| `v1.46.0` | 2026-10-01 | [#237](https://github.com/dngrtech/qlsm/pull/237) | Addons can add their own columns to the **Live Status** player table, such as a player rating. |
| `v1.45.1` | 2026-09-29 | — | Bug fixes and improvements. |
| `v1.45.0` | 2026-09-25 | [#235](https://github.com/dngrtech/qlsm/pull/235) | Suggest console commands and cvar names as you type in the **RCON Console** and **Global RCON**. |
| `v1.44.0` | 2026-09-22 | [#234](https://github.com/dngrtech/qlsm/pull/234) | Restart QLSM from the UI to activate addons installed at runtime. |
| `v1.43.0` | 2026-09-22 | [#233](https://github.com/dngrtech/qlsm/pull/233) | Install and update addons straight from a plugin repository, and let a plugin ship extra files in a subfolder via `package_files`. |
| `v1.42.0` | 2026-09-21 | [#230](https://github.com/dngrtech/qlsm/pull/230) | Add an addon system for extending QLSM with installable packages, contributing their own UI panels, settings, and API endpoints. |
| `v1.41.1` | 2026-09-21 | [#231](https://github.com/dngrtech/qlsm/pull/231) | Add a pill-shaped drag handle to the file-list splitter in the config/plugins/factories editor. |
| `v1.41.0` | 2026-09-21 | [#225](https://github.com/dngrtech/qlsm/pull/225) | Edit a plugin repository's `qlsm-plugins.json` under **Settings → Plugin Repositories** — reorder its plugins, edit their cvars and commands, see what QLSM would drop from the file, and download the result to commit to the repository. |
| `v1.40.6` | 2026-09-21 | [#229](https://github.com/dngrtech/qlsm/pull/229) | Bug fixes and improvements. |
| `v1.40.5` | 2026-09-18 | [#227](https://github.com/dngrtech/qlsm/pull/227) | Bug fixes and improvements. |
| `v1.40.4` | 2026-09-18 | [#226](https://github.com/dngrtech/qlsm/pull/226) | Server actions now wait while a backup export or restore is running, so they can't change files or data mid-restore. |
| `v1.40.3` | 2026-09-17 | [#224](https://github.com/dngrtech/qlsm/pull/224) | Drop Source Engine query floods before they reach Quake Live servers. |
| `v1.40.2` | 2026-09-17 | — | Bug fixes and improvements. |
| `v1.40.1` | 2026-09-17 | [#223](https://github.com/dngrtech/qlsm/pull/223) | Bug fixes and improvements. |
| `v1.40.0` | 2026-09-17 | [#222](https://github.com/dngrtech/qlsm/pull/222) | Hover over a Workshop item ID in `workshop.txt` to preview its thumbnail, title and description from Steam. |
| `v1.39.2` | 2026-09-17 | [#221](https://github.com/dngrtech/qlsm/pull/221) | Bug fixes and improvements. |
| `v1.39.1` | 2026-09-17 | [#220](https://github.com/dngrtech/qlsm/pull/220) | List every plugin by filename in the **Plugins** tab (a plugin's friendly name now shows in its info tooltip), and show the filename next to each plugin's name under **Settings → Plugin Repositories**. |
| `v1.39.0` | 2026-09-17 | [#219](https://github.com/dngrtech/qlsm/pull/219) | New installs list the **Doomsday's Plugins Repository** plugin repository under **Settings → Plugin Repositories** out of the box. |
| `v1.38.0` | 2026-09-17 | [#218](https://github.com/dngrtech/qlsm/pull/218) | Push a downloaded plugin to every active host of its runtime automatically, and mark shared plugins the host does not have yet with a **not on host** badge and a push button in the **Plugins** tab. |
| `v1.37.1` | 2026-09-16 | [#217](https://github.com/dngrtech/qlsm/pull/217) | Store plugins downloaded from a plugin repository in `data/shared-plugins/<runtime>/` so they reach your hosts and survive updates. Plugins downloaded before this version must be downloaded again. |
| `v1.37.0` | 2026-09-16 | [#215](https://github.com/dngrtech/qlsm/pull/215) | Pick per file what to overwrite when a plugin download finds an existing file, and compare the server's copy with the repository's side by side first. Also fixes the "502 Bad gateway" error shown behind Cloudflare instead of the overwrite prompt. |
| `v1.36.0` | 2026-09-16 | [#214](https://github.com/dngrtech/qlsm/pull/214) | Describe every plugin's cvars and commands inline in a repository's single `qlsm-plugins.json` instead of one manifest file per plugin. |
| `v1.35.0` | 2026-09-15 | [#207](https://github.com/dngrtech/qlsm/pull/207) | Add plugin manifests with editable plugin cvars in the **Plugins** tab, external plugin repositories, and cvar/command autocomplete in the config editor. |
| `v1.34.2` | 2026-09-14 | [#213](https://github.com/dngrtech/qlsm/pull/213) | Count only admins shown in a level card in the **Server Admins** badge. |
| `v1.34.1` | 2026-09-14 | [#212](https://github.com/dngrtech/qlsm/pull/212) | Group admins by level in the **Owner & Admins** tab. |
| `v1.34.0` | 2026-09-14 | [#211](https://github.com/dngrtech/qlsm/pull/211) | Show each admin's in-game name in the **Owner & Admins** tab and prefill it in **Add to operators**. |
| `v1.33.0` | 2026-09-13 | [#203](https://github.com/dngrtech/qlsm/pull/203) | Add a **Check for Updates** host action that shows which plugin files are out of date and updates the ones you pick. |
| `v1.32.1` | 2026-09-13 | [#210](https://github.com/dngrtech/qlsm/pull/210) | Update minqlxtended to v1.1.0 for new and rebuilt minqlxtended hosts. |
| `v1.32.0` | 2026-09-12 | [#209](https://github.com/dngrtech/qlsm/pull/209) | Make Redis the only source of truth for minqlx admin levels, and remove **Adopt** from the **Owner & Admins** tab. |
| `v1.31.1` | 2026-09-11 | [#208](https://github.com/dngrtech/qlsm/pull/208) | Move **Owner & Admins** out of the Configuration Files tab into its own tab next to **Hooks**, in both Edit Config and Add Instance. |
| `v1.31.0` | 2026-09-11 | [#204](https://github.com/dngrtech/qlsm/pull/204) | Add an **Operators** directory and an **Owner & Admins** panel for assigning server owners and admins from a list instead of typing SteamIDs. Admin levels are applied in-game when the config is saved. |
| `v1.30.0` | 2026-09-10 | [#202](https://github.com/dngrtech/qlsm/pull/202) | Add a Host Logs page and a View Logs action on each host, for reading a host's provisioning and setup output. |
| `v1.29.0` | 2026-09-09 | [#201](https://github.com/dngrtech/qlsm/pull/201) | Add the **ql-watchdog** add-on: opt-in per-host detection and automatic restart of a QLDS instance whose game loop has frozen. |
| `v1.28.5` | 2026-08-27 | [#200](https://github.com/dngrtech/qlsm/pull/200) | Bug fixes and improvements. |
| `v1.28.4` | 2026-08-27 | [#199](https://github.com/dngrtech/qlsm/pull/199) | Bug fixes and improvements. |
| `v1.28.3` | 2026-08-27 | [#198](https://github.com/dngrtech/qlsm/pull/198) | Bug fixes and improvements. |
| `v1.28.2` | 2026-08-26 | [#197](https://github.com/dngrtech/qlsm/pull/197) | Bug fixes and improvements. |
| `v1.28.1` | 2026-08-26 | [#196](https://github.com/dngrtech/qlsm/pull/196) | Pin pnpm to v10 in the Docker build so the image builds reproducibly. |
| `v1.28.0` | 2026-08-26 | [#193](https://github.com/dngrtech/qlsm/pull/193) | Add **minqlxtended** as a server runtime available for selection when creating a host.  |
| `v1.27.4` | 2026-08-24 | [#195](https://github.com/dngrtech/qlsm/pull/195) | Bug fixes and improvements. |
| `v1.27.3` | 2026-08-21 | [#191](https://github.com/dngrtech/qlsm/pull/191) | Bug fixes and improvements. |
| `v1.27.2` | 2026-08-20 | [#187](https://github.com/dngrtech/qlsm/pull/187) | Bug fixes and improvements. |
| `v1.27.1` | 2026-08-20 | [#185](https://github.com/dngrtech/qlsm/pull/185) | Fix the RCON command field not taking keyboard focus in the console modal. |
| `v1.27.0` | 2026-08-17 | [#179](https://github.com/dngrtech/qlsm/pull/179) | Set ZMQ stats and RCON passwords manually when creating an instance. |
| `v1.26.4` | 2026-08-14 | [#178](https://github.com/dngrtech/qlsm/pull/178) | Bug fixes and improvements. |
| `v1.26.3` | 2026-08-14 | [#176](https://github.com/dngrtech/qlsm/pull/176) | Fix redis-py version incompatibilities in the bundled `kickban`, `player_info`, `silence`, and `voteban` plugins. On hosts with a newer bundled redis-py, `!ban` could kick a player without recording the ban, and `!unsilence`/`!voteunban` silently failed to clear the silence or vote ban. |
| `v1.26.2` | 2026-08-12 | [#175](https://github.com/dngrtech/qlsm/pull/175) | Fixed a stale LAN-rate NAT rule that could black-hole all inbound game traffic on standalone/self-hosted servers using the hook-based rate method; legacy-rule cleanup now runs regardless of firewall mode, and the NAT helper script enables `route_localnet` on the real network interface, not just `all`/`default`/`lo`. |
| `v1.26.1` | 2026-08-11 | [#174](https://github.com/dngrtech/qlsm/pull/174) | Clear an instance's `UPDATED` status after QLSM confirms that its service restarted and resumed live status, including scheduled host auto-restarts. |
| `v1.26.0` | 2026-08-09 | [#173](https://github.com/dngrtech/qlsm/pull/173) | Add a "Live events" checkbox to Global RCON to suppress unsolicited console output. |
| `v1.25.2` | 2026-08-08 | [#171](https://github.com/dngrtech/qlsm/pull/171) | Fix a second backup-restore crash on Docker deployments. |
| `v1.25.1` | 2026-08-07 | [#170](https://github.com/dngrtech/qlsm/pull/170) | Bug fixes and improvements. |
| `v1.25.0` | 2026-08-07 | [#169](https://github.com/dngrtech/qlsm/pull/169) | Add Global Backup & Restore — export and restore a QLSM instance's full state to migrate to a new host. |
| `v1.24.0` | 2026-08-06 | [#166](https://github.com/dngrtech/qlsm/pull/166) | Choose the Redis database for a new instance in the Add Instance modal. |
| `v1.23.0` | 2026-08-07 | [#168](https://github.com/dngrtech/qlsm/pull/168) | Add a "Keep me signed in" login option and stop sessions from ending on browser close. |
| `v1.22.1` | 2026-08-07 | [#167](https://github.com/dngrtech/qlsm/pull/167) | Bug fixes and improvements. |
| `v1.22.0` | 2026-08-05 | [#165](https://github.com/dngrtech/qlsm/pull/165) | Presets now capture and restore the 99k LAN Rate toggle state. |
| `v1.21.1` | 2026-08-05 | — | Bug fixes and improvements. |
| `v1.21.0` | 2026-08-04 | [#164](https://github.com/dngrtech/qlsm/pull/164) | Restrict plugin selection to top-level plugins; files in subfolders and `__init__.py` can no longer be enabled. |
| `v1.20.0` | 2026-07-30 | [#163](https://github.com/dngrtech/qlsm/pull/163) | Add validated upload, preset round-tripping, and download/replace UI for font assets used by Quake Live plugins. |
| `v1.19.3` | 2026-07-30 | [#162](https://github.com/dngrtech/qlsm/pull/162) | Fix a crash when saving a preset after clearing its name, and prevent an in-flight name validation from saving a stale name. |
| `v1.19.2` | 2026-07-30 | [#161](https://github.com/dngrtech/qlsm/pull/161) | Import presets from re-zipped exports that nest every entry under a single top-level folder. |
| `v1.19.1` | 2026-07-29 | [#160](https://github.com/dngrtech/qlsm/pull/160) | Keep unexpected server-log archive controller errors in application logs instead of exposing internal details through API responses. |
| `v1.19.0` | 2026-07-29 | [#159](https://github.com/dngrtech/qlsm/pull/159) | Add bounded per-instance server-log archiving and a month-grouped LIVE/ARCHIVED browser while preserving live journald line and time views. |
| `v1.18.0` | 2026-07-29 | [#158](https://github.com/dngrtech/qlsm/pull/158) | Allow folders nested up to 3 levels deep in the Configuration Files and Plugins tabs, with a New Folder action in the folder menu. |
| `v1.17.0` | 2026-07-25 | [#157](https://github.com/dngrtech/qlsm/pull/157) | Raise the maximum number of QLDS instances per host from 4 to 8. |
| `v1.16.1` | 2026-07-25 | [#156](https://github.com/dngrtech/qlsm/pull/156) | Collapse a whole Global RCON command run from its header, and expand individual target output in the ALL view. |
| `v1.16.0` | 2026-07-24 | [#155](https://github.com/dngrtech/qlsm/pull/155) | Upload and delete user hooks (`.so`) directly in the Add Instance modal. |
| `v1.15.2` | 2026-07-23 | [#154](https://github.com/dngrtech/qlsm/pull/154) | Upload multiple files at once from the Configuration Files, Plugins, and Factories tabs. |
| `v1.15.1` | 2026-07-23 | [#153](https://github.com/dngrtech/qlsm/pull/153) | Fix replacing a hook binary via the Hooks tab's "..." actions menu not flagging the instance for restart. |
| `v1.15.0` | 2026-07-22 | [#152](https://github.com/dngrtech/qlsm/pull/152) | Add a Global RCON page for sending one command to many instances, with persistent target selection, per-target readiness, and grouped per-target output. |
| `v1.14.10` | 2026-07-16 | [#151](https://github.com/dngrtech/qlsm/pull/151) | Bug fixes and improvements. |
| `v1.14.9` | 2026-07-15 | [#150](https://github.com/dngrtech/qlsm/pull/150) | Bug fixes and improvements. |
| `v1.14.8` | 2026-07-15 | [#149](https://github.com/dngrtech/qlsm/pull/149) | Mirror the whole shared MinQLX build into instances on restart, and restart running instances on standalone Re-run Host Setup. |
| `v1.14.7` | 2026-07-11 | [#147](https://github.com/dngrtech/qlsm/pull/147) | Skip the LD_PRELOAD hooks sync when the instance has no `user-hooks/` directory yet, instead of failing the whole config sync. |
| `v1.14.6` | 2026-07-11 | — | Fix the auto-reset accuracy/stats timer getting stuck after repeated kills or deaths, and simplify `!autoresetacc`/`!autoresetstats` to a plain on/off toggle. |
| `v1.14.5` | 2026-07-10 | [#146](https://github.com/dngrtech/qlsm/pull/146) | Ensure Ansible config and hook syncs use their inventory SSH key. |
| `v1.14.4` | 2026-07-10 | [#144](https://github.com/dngrtech/qlsm/pull/144) | Fix standalone hosts defaulting to the destructive full-table firewall mode meant for freshly-provisioned cloud VMs; standalone and self hosts now use the non-destructive helper firewall mode (and skip static network hardening) across the full host lifecycle, so pre-existing Docker workloads on a standalone host are no longer at risk. |
| `v1.14.3` | 2026-07-10 | [#145](https://github.com/dngrtech/qlsm/pull/145) | Pin the minqlx build to a fixed upstream commit instead of a floating branch, and add a patch backporting the `damage` event/dispatcher. |
| `v1.14.2` | 2026-07-09 | [#143](https://github.com/dngrtech/qlsm/pull/143) | Add installer and Docker Compose support for custom public Caddy HTTP/HTTPS ports via `PUBLIC_HTTP_PORT` and `PUBLIC_HTTPS_PORT`, including one-line install examples for URLs such as `https://qlsm.example.com:444`. |
| `v1.14.1` | 2026-07-09 | [#142](https://github.com/dngrtech/qlsm/pull/142) | Added MinQLX log viewing from instance actions, including rotated `minqlx.log.N` files, Last N Lines/All filters, and syntax highlighting. |
| `v1.13.12` | 2026-07-08 | [#141](https://github.com/dngrtech/qlsm/pull/141) | Give the Chat Logs modal the same Filter By controls as the Instance Logs modal (Last N Lines, Time Range, All), applied via Apply; add `filter_mode`/`since` support to chat-log fetching with a hardened, injection-safe time-range filter. |
| `v1.13.10` | 2026-07-07 | [#139](https://github.com/dngrtech/qlsm/pull/139) | Make QLDS restarts intentionally fast-kill `qzeroded` instead of waiting for the old 10 second stop timeout, while preserving failure detection for unexpected external kills. |
| `v1.13.9` | 2026-07-07 | [#138](https://github.com/dngrtech/qlsm/pull/138) | Exclude generated Python cache files (`__pycache__` and `*.pyc`) when saving presets from draft scripts, keeping saved preset directories free of interpreter cruft. |
| `v1.13.8` | 2026-07-07 | [#137](https://github.com/dngrtech/qlsm/pull/137) | Add Load Preset and Save Preset buttons to the Hooks tab; Save Preset captures the current hook draft (enablement and order) instead of re-fetching persisted hooks. |
| `v1.13.7` | 2026-07-05 | [#137](https://github.com/dngrtech/qlsm/pull/137) | Fold LD_PRELOAD hook enablement and order into the normal Save Configuration flow, sync `user-hooks/` during config save, remove the separate Apply & Restart hook path, force restarts for running instances when hooks change, and keep stopped instances stopped. |
| `v1.13.6` | 2026-07-03 | [#136](https://github.com/dngrtech/qlsm/pull/136) | Fix presets losing their LD_PRELOAD hook files when loaded onto an instance, and make presets remember which hooks were enabled. |
| `v1.13.5` | 2026-07-03 | [#135](https://github.com/dngrtech/qlsm/pull/135) | Fix preset ZIP import rejecting `.so` plugin scripts, and surface `.so` scripts correctly in the preset API instead of silently dropping them. |
| `v1.13.4` | 2026-07-02 | — | Bug fixes and improvements. |
| `v1.13.3` | 2026-07-02 | [#133](https://github.com/dngrtech/qlsm/pull/133) | Add preset ZIP import: upload a previously exported preset archive from the Preset Manager Load tab. Archives are validated before anything is written, and name conflicts offer overwrite or rename. Built-in presets can no longer be downloaded. |
| `v1.13.2` | 2026-06-29 | [#131](https://github.com/dngrtech/qlsm/pull/131) | Replace the separate Load, Save, and Update preset dialogs with a unified two-tab Preset Manager. |
| `v1.13.1` | 2026-06-27 | [#130](https://github.com/dngrtech/qlsm/pull/130) | Add preset ZIP export. Download Preset is available both after saving a preset (Preset Manager Save tab) and for any selected preset in the Preset Manager Load tab; the archive includes the full preset directory, including custom config files, factories, scripts, user hooks, checked selections, and export metadata. |
| `v1.12.13` | 2026-06-26 | [#129](https://github.com/dngrtech/qlsm/pull/129) | Keep `STOPPED` instances stopped across host reboots: stopping an instance now disables its systemd unit (and starting/restarting re-enables it), so the auto-restart reboot no longer brings stopped servers back up and leaves the panel showing the wrong status. Adds `flask reconcile-service-enablement` to backfill already-stopped instances. |
| `v1.12.12` | 2026-06-24 | [#128](https://github.com/dngrtech/qlsm/pull/128) | Add retry handling to `force_rate.so` so the LD_PRELOAD hook waits briefly for qzeroded's target text page before giving up on the LAN-rate patch. |
| `v1.12.11` | 2026-06-23 | [#127](https://github.com/dngrtech/qlsm/pull/127) | Apply static network hardening to all hosts, not just non-standalone hosts. |
| `v1.12.10` | 2026-06-23 | [#126](https://github.com/dngrtech/qlsm/pull/126) | Auto-recover hosts after reboot timeouts: failed restart playbooks now probe for post-reboot reachability before marking ERROR, and the status poller can restore stale ERROR hosts to ACTIVE when live instance status is available. |
| `v1.12.9` | 2026-06-22 | [#125](https://github.com/dngrtech/qlsm/pull/125) | Fix the Test Connection button staying disabled for standalone hosts in the Add Host modal. |
| `v1.12.8` | 2026-06-21 | [#123](https://github.com/dngrtech/qlsm/pull/123) | Hide the `user-hooks/` directory from the Configuration Files tab. |
| `v1.12.7` | 2026-06-20 | [#122](https://github.com/dngrtech/qlsm/pull/122) | Add `qlx_brandingMapCredit` cvar to `branding.py` (default `0`). When `0`, the map's baked-in author credit is dropped from the loading screen and only the configured `qlx_serverBrandTopField` / `qlx_serverBrandBottomField` brand text is shown; set to `1` to restore the original behaviour of prepending the map credit. |
| `v1.12.6` | 2026-06-19 | — | Fix factory file upload in Edit Instance Config failing with "Failed to read file". |
| `v1.12.5` | 2026-06-18 | — | Fix `commlink.py` calling `minqlx.unload_plugin("commlink")` from `__init__` — this raised `PluginUnloadError` (plugin not yet registered), cascading into a Python runtime `SystemError` that broke all plugin commands including `!ban`. |
| `v1.12.4` | 2026-06-18 | — | Fix `zadd_compat` in ban.py catching only `TypeError` — redis-py 2.x raises `RedisError` when a dict is passed as positional args, so `!ban` always threw instead of falling back to the old API. |
| `v1.12.3` | 2026-06-14 | [#119](https://github.com/dngrtech/qlsm/pull/119) | Fix `zadd_compat` in ban.py (both trees) catching `Exception` instead of `TypeError`, which could silently mask unrelated runtime errors in the argument expressions. |
| `v1.12.2` | 2026-06-14 | [#118](https://github.com/dngrtech/qlsm/pull/118) | Fix three Hooks tab UX bugs: uploading a hook no longer blanks the tab (silent reload); replacing an existing hook now enables "Apply & Restart" since the server must reload the binary; description save button was invisible (undefined CSS variable `--accent-success`) and is now correctly styled with the accent colour. |
| `v1.12.0` | 2026-06-14 | [#117](https://github.com/dngrtech/qlsm/pull/117) | Expanded user documentation: new LD_PRELOAD Hooks page, Hooks tab coverage in Edit Configs, plugin requirements.txt auto-install docs, Re-run Host Setup availability and downtime behavior corrected, legacy 99k LAN Rate migration notes removed, nav index expanded. |
| `v1.11.9` | 2026-06-14 | [#116](https://github.com/dngrtech/qlsm/pull/116) | Fix standalone host IP address field pre-filling with the self-host IP when switching providers in the Add Host modal. |
| `v1.11.8` | 2026-06-13 | [#115](https://github.com/dngrtech/qlsm/pull/115) | Removed "99k LAN rate is not compatible with Ubuntu" warning from the add-host form and connection test response — Ubuntu hosts have supported 99k LAN rate via the LD_PRELOAD hook since v1.10.0. |
| `v1.11.7` | 2026-06-13 | [#113](https://github.com/dngrtech/qlsm/pull/113) | Fix 7 critical specqueue plugin bugs: thread leak on plugin reload (AFK poll thread had no stop condition), TOCTOU race on ELO fetch flag, `!afk <id>` crash on unknown player, self-crashing exception handler in `add_spectators` (malformed format string), unconditional `traceback` import, missing `ENABLE_LOG` guard in `queue_message`, and dead `elo_dict` code. Applied to both `configs/presets/` and `ql-assets/` copies. |
| `v1.11.6` | 2026-06-13 | [#112](https://github.com/dngrtech/qlsm/pull/112) | Create `user-hooks/` directory on instance creation so the Ansible deploy playbook rsync has a valid source and does not fail with "No such file or directory". |
| `v1.11.5` | 2026-06-11 | [#111](https://github.com/dngrtech/qlsm/pull/111) | Fix `qlsm-rcon` container crash-loop caused by redis-py 8.0.0 changing the default `socket_timeout` from `None` to 5 seconds. Pubsub `listen()` now raises `TimeoutError` after 5 idle seconds and exits. Explicitly set `socket_timeout=None` to restore the previous behaviour for pubsub listeners. |
| `v1.11.4` | 2026-06-11 | [#110](https://github.com/dngrtech/qlsm/pull/110) | Prevent `needrestart` from restarting `systemd-networkd` and `systemd-udevd` after package upgrades. On OVH VPS hosts, restarting these services disrupts the /32 DHCP routing setup and causes the VM to become unreachable for incoming connections until rebooted. |
| `v1.11.3` | 2026-06-11 | [#109](https://github.com/dngrtech/qlsm/pull/109) | Added `reset_acc` minqlx plugin with `!resetstats` (resets accuracy, K/D, and score) and `!resetacc` (resets accuracy only, K/D unchanged). Both commands are silent — not broadcast to other players. Requires a minqlx C patch that adds `reset_player_stats()` and `reset_player_accuracy()` bindings; patch is applied automatically on re-run host setup. Fixed `sync_instance_configs_and_restart.yml` to copy the rebuilt minqlx binary from the shared location to each instance directory, so re-runs now actually deploy the new binary. Removed `spec_switch_guard` plugin (replaced by a hook). |
| `v1.11.2` | 2026-06-10 | [#107](https://github.com/dngrtech/qlsm/pull/107) | Ensure `ssh.service` is enabled on boot during host setup. On Ubuntu 24.04, `unattended-upgrades` can upgrade systemd packages and trigger `daemon-reexec`, which drops the `ssh.socket` listener and leaves the host unreachable. Enabling `ssh.service` makes sshd run as a persistent daemon that owns its own socket, immune to socket-activation cycling. |
| `v1.11.1` | 2026-06-05 | [#105](https://github.com/dngrtech/qlsm/pull/105) | Pinned host-level minqlx Python deps to `ql-assets/data/minqlx-plugins/requirements.txt` (was an unpinned `pip install redis, pyzmq, discord.py`, drifting to redis-py 5.x on fresh hosts and breaking the serverchecker Unix-socket connection). Added `discord.py` to the common requirements so bundled `mydiscordbot` / `discord_extensions/*` plugins work without a manual `pip install`. |
| `v1.11.0` | 2026-06-05 | [#93](https://github.com/dngrtech/qlsm/pull/93) | Hook manager: dedicated `user-hooks/` directory with full CRUD — upload, download, replace, rename, delete, and per-file descriptions — plus inline editing and a delete confirmation modal in the Hooks tab. |
| `v1.10.12` | 2026-06-04 | [#104](https://github.com/dngrtech/qlsm/pull/104) | Auto-install minqlx plugin Python dependencies from `requirements.txt` on every deploy, apply-config, and restart. pip failures are non-blocking and logged to the instance log. |
| `v1.10.11` | 2026-06-02 | [#103](https://github.com/dngrtech/qlsm/pull/103) | Allow re-running host setup when host is in ERROR status, not just ACTIVE. |
| `v1.10.10` | 2026-06-02 | [#102](https://github.com/dngrtech/qlsm/pull/102) | Reverted redundant QLSM-LANRATE chain cleanup task from `setup_host.yml` — `iptables-restore` already removes custom chains not present in the rules file. |
| `v1.10.9` | 2026-06-02 | [#101](https://github.com/dngrtech/qlsm/pull/101) | Fixed 127.0.0.1 showing as client IP on hosts with stale `QLSM-LANRATE-*` iptables chains from a pre-release version. Instance restart or hook sync now removes the chains automatically. |
| `v1.10.8` | 2026-06-02 | [#100](https://github.com/dngrtech/qlsm/pull/100) | Removed `sv_serverType` from qlds startup args — the `force_rate.so` hook makes it unnecessary and keeping the default (`2`) shows real client IPs in `rcon status`. |
| `v1.10.7` | 2026-06-01 | [#98](https://github.com/dngrtech/qlsm/pull/98) | Fixed DHCP lease expiry on systemd-networkd hosts (OVH/standalone) by allowing DHCP responses in the iptables firewall template. |
| `v1.10.6` | 2026-05-27 | [#97](https://github.com/dngrtech/qlsm/pull/97) | Auto-transitions REBOOTING hosts to ACTIVE on web container startup, fixing the self-hosted reboot recovery bug. |
| `v1.10.5` | 2026-05-26 | [#94](https://github.com/dngrtech/qlsm/pull/94) | Normalized local SSH key ownership during standalone and self-host setup so reruns do not fail on root-owned private keys. |
| `v1.10.4` | 2026-05-26 | [#92](https://github.com/dngrtech/qlsm/pull/92) | Hooks tab now shows registered hooks whose binary is missing on disk, with a warning and the ability to remove them. |
| `v1.10.3` | 2026-05-26 | [#91](https://github.com/dngrtech/qlsm/pull/91) | Config apply now self-heals root-owned files in minqlx-plugins before rsync, enabling UI-only recovery from permission-related ERROR states. |
| `v1.10.2` | 2026-05-26 | [#90](https://github.com/dngrtech/qlsm/pull/90) | Fixed system hooks rsync running as root, preventing permission errors on subsequent config apply. |
| `v1.10.1` | 2026-05-26 | [#89](https://github.com/dngrtech/qlsm/pull/89) | Re-run Host Setup action now available from ERROR state, enabling recovery without a full host restart. |
| `v1.10.0` | 2026-05-25 | [#88](https://github.com/dngrtech/qlsm/pull/88) | Migrated 99k LAN Rate to LD_PRELOAD hook path, eliminating iptables NAT dependency. |
| `v1.9.0` | 2026-05-24 | [#87](https://github.com/dngrtech/qlsm/pull/87) | Added the app version footer, update-available link, latest-version manifest, and full release notes history. |
| `v1.8.5` | 2026-05-24 | [#86](https://github.com/dngrtech/qlsm/pull/86) | Bug fixes and performance improvements. |
| `v1.8.4` | 2026-05-24 | [#85](https://github.com/dngrtech/qlsm/pull/85) | Added per-instance LD_PRELOAD hook management with UI, API, and apply flow. |
| `v1.8.3` | 2026-05-23 | [#84](https://github.com/dngrtech/qlsm/pull/84) | Added Redis Unix socket support and a re-run host setup action. |
| `v1.8.2` | 2026-05-22 | [#83](https://github.com/dngrtech/qlsm/pull/83) | Restored operator control of `qlx_serverBrandName`. |
| `v1.8.1` | 2026-05-21 | [#82](https://github.com/dngrtech/qlsm/pull/82) | Bug fixes and performance improvements. |
| `v1.8.0` | 2026-05-17 | [#81](https://github.com/dngrtech/qlsm/pull/81) | Added secured CommLink plugin hardening and player command cooldowns. |
| `v1.7.7` | 2026-05-17 | [#79](https://github.com/dngrtech/qlsm/pull/79) | Added `qlsm-uninstall.sh` for clean uninstall and optional purge. |
| `v1.7.6` | 2026-05-17 | [#78](https://github.com/dngrtech/qlsm/pull/78) | Added the first-party `kickban` minqlx plugin. |
| `v1.7.5` | 2026-05-16 | [#77](https://github.com/dngrtech/qlsm/pull/77) | Added QLSM self-host detection during standalone host setup. |
| `v1.7.4` | 2026-05-15 | [#76](https://github.com/dngrtech/qlsm/pull/76) | Added performance and QL capacity chips to plan selection and host details. |
| `v1.7.3` | 2026-05-14 | [#75](https://github.com/dngrtech/qlsm/pull/75) | Bug fixes and performance improvements. |
| `v1.7.2` | 2026-05-14 | [#74](https://github.com/dngrtech/qlsm/pull/74) | Added `WORKER_REPLICAS` for configurable background worker count. |
| `v1.7.1` | 2026-05-14 | [#73](https://github.com/dngrtech/qlsm/pull/73) | Added self-host IP autofill from the browser hostname. |
| `v1.7.0` | 2026-05-14 | [#72](https://github.com/dngrtech/qlsm/pull/72) | Improved host setup recovery for slow SteamCMD/CDN downloads. |
| `v1.6.6` | 2026-05-14 | [#71](https://github.com/dngrtech/qlsm/pull/71) | Added the LG-ANTILAG built-in preset. |
| `v1.6.5` | 2026-05-12 | [#70](https://github.com/dngrtech/qlsm/pull/70) | Bug fixes and performance improvements. |
| `v1.6.4` | 2026-05-11 | [#69](https://github.com/dngrtech/qlsm/pull/69) | Bug fixes and performance improvements. |
| `v1.6.3` | 2026-05-10 | [#68](https://github.com/dngrtech/qlsm/pull/68) | Added CodeMirror highlighting and diagnostics for `.ent` files. |
| `v1.6.2` | 2026-05-10 | [#67](https://github.com/dngrtech/qlsm/pull/67) | Bug fixes and performance improvements. |
| `v1.6.1` | 2026-05-09 | [#66](https://github.com/dngrtech/qlsm/pull/66) | Bug fixes and performance improvements. |
| `v1.6.0` | 2026-05-10 | [#65](https://github.com/dngrtech/qlsm/pull/65) | Added config folders, nested `.ent` files, folder CRUD, and row actions. |
| `v1.5.19` | 2026-05-08 | [#64](https://github.com/dngrtech/qlsm/pull/64) | Bug fixes and performance improvements. |
| `v1.5.18` | 2026-05-08 | [#63](https://github.com/dngrtech/qlsm/pull/63) | Bug fixes and performance improvements. |
| `v1.5.17` | 2026-05-08 | [#62](https://github.com/dngrtech/qlsm/pull/62) | Bug fixes and performance improvements. |
| `v1.5.16` | 2026-05-07 | [#61](https://github.com/dngrtech/qlsm/pull/61) | Bug fixes and performance improvements. |
| `v1.5.15` | 2026-05-07 | [#60](https://github.com/dngrtech/qlsm/pull/60) | Deployment and maintenance improvements. |
| `v1.5.14` | 2026-05-07 | [#59](https://github.com/dngrtech/qlsm/pull/59) | Bug fixes and performance improvements. |
| `v1.5.13` | 2026-05-07 | [#58](https://github.com/dngrtech/qlsm/pull/58) | Bug fixes and performance improvements. |
| `v1.5.12` | 2026-05-07 | [#57](https://github.com/dngrtech/qlsm/pull/57) | Bug fixes and performance improvements. |
| `v1.5.11` | 2026-05-07 | [#56](https://github.com/dngrtech/qlsm/pull/56) | Added a unified file manager for configs, plugins, and factories. |
| `v1.5.10` | 2026-05-03 | [#55](https://github.com/dngrtech/qlsm/pull/55) | Bug fixes and performance improvements. |
| `v1.5.9` | 2026-05-01 | [#54](https://github.com/dngrtech/qlsm/pull/54) | Bug fixes and performance improvements. |
| `v1.5.8` | 2026-05-01 | [#53](https://github.com/dngrtech/qlsm/pull/53) | Added automatic CPU affinity assignment for QLDS instances. |
| `v1.5.7` | 2026-04-30 | [#52](https://github.com/dngrtech/qlsm/pull/52) | Added a recommended plan badge for Vultr host creation. |
| `v1.5.6` | 2026-04-30 | [#51](https://github.com/dngrtech/qlsm/pull/51) | Added Vultr host plan resizing. |
| `v1.5.5` | 2026-04-29 | [#50](https://github.com/dngrtech/qlsm/pull/50) | Improved binary description editing. |
| `v1.5.4` | 2026-04-29 | [#49](https://github.com/dngrtech/qlsm/pull/49) | Added an All option to the server logs filter. |
| `v1.5.3` | 2026-04-29 | [#48](https://github.com/dngrtech/qlsm/pull/48) | Added built-in preset seeding for binary plugin descriptions. |
| `v1.5.2` | 2026-04-29 | [#47](https://github.com/dngrtech/qlsm/pull/47) | Added expanded server log viewing. |
| `v1.5.1` | 2026-04-29 | [#46](https://github.com/dngrtech/qlsm/pull/46) | Bug fixes and performance improvements. |
| `v1.5.0` | 2026-04-28 | [#45](https://github.com/dngrtech/qlsm/pull/45) | Added editable descriptions for `.so` plugin binaries. |
| `v1.4.13` | 2026-04-28 | [#44](https://github.com/dngrtech/qlsm/pull/44) | Deployment and maintenance improvements. |
| `v1.4.12` | 2026-04-28 | [#43](https://github.com/dngrtech/qlsm/pull/43) | Bug fixes and performance improvements. |
| `v1.4.11` | 2026-04-28 | [#42](https://github.com/dngrtech/qlsm/pull/42) | Bug fixes and performance improvements. |
| `v1.4.10` | 2026-04-27 | [#41](https://github.com/dngrtech/qlsm/pull/41) | Added confirmation before QLFilter uninstall. |
| `v1.4.9` | 2026-04-27 | [#40](https://github.com/dngrtech/qlsm/pull/40) | Bug fixes and performance improvements. |
| `v1.4.8` | 2026-04-27 | [#39](https://github.com/dngrtech/qlsm/pull/39) | Bug fixes and performance improvements. |
| `v1.4.7` | 2026-04-27 | [#38](https://github.com/dngrtech/qlsm/pull/38) | Bug fixes and performance improvements. |
| `v1.4.6` | 2026-04-27 | [#37](https://github.com/dngrtech/qlsm/pull/37) | Bug fixes and performance improvements. |
| `v1.4.5` | 2026-04-27 | [#36](https://github.com/dngrtech/qlsm/pull/36) | Added a downtime warning before QLFilter install. |
| `v1.4.4` | 2026-04-27 | [#35](https://github.com/dngrtech/qlsm/pull/35) | Bug fixes and performance improvements. |
| `v1.4.3` | 2026-04-27 | [#34](https://github.com/dngrtech/qlsm/pull/34) | Added QLFilter status indicators to host lists. |
| `v1.4.2` | 2026-04-27 | [#33](https://github.com/dngrtech/qlsm/pull/33) | Bug fixes and performance improvements. |
| `v1.4.1` | 2026-04-27 | [#32](https://github.com/dngrtech/qlsm/pull/32) | Bug fixes and performance improvements. |
| `v1.4.0` | 2026-04-27 | [#31](https://github.com/dngrtech/qlsm/pull/31) | Bug fixes and performance improvements. |
| `v1.3.8` | 2026-04-25 | [#30](https://github.com/dngrtech/qlsm/pull/30) | Added immutable built-in default config presets. |
| `v1.3.7` | 2026-04-23 | [#29](https://github.com/dngrtech/qlsm/pull/29) | Improved GitHub Pages docs design and content. |
| `v1.3.6` | 2026-04-23 | [#28](https://github.com/dngrtech/qlsm/pull/28) | Published user documentation through GitHub Pages. |
| `v1.3.5` | 2026-04-21 | [#26](https://github.com/dngrtech/qlsm/pull/26) | Bug fixes and performance improvements. |
| `v1.3.4` | 2026-04-21 | [#25](https://github.com/dngrtech/qlsm/pull/25) | Bug fixes and performance improvements. |
| `v1.3.3` | 2026-04-22 | [#24](https://github.com/dngrtech/qlsm/pull/24) | Added the in-app documentation viewer. |
| `v1.3.2` | 2026-04-19 | [#23](https://github.com/dngrtech/qlsm/pull/23) | Bug fixes and performance improvements. |
| `v1.3.1` | 2026-04-19 | [#22](https://github.com/dngrtech/qlsm/pull/22) | Added self-host OS auto-detection with Ubuntu LAN-rate warnings. |
| `v1.3.0` | 2026-04-19 | [#21](https://github.com/dngrtech/qlsm/pull/21) | Bug fixes and performance improvements. |
| `v1.2.9` | 2026-04-19 | [#20](https://github.com/dngrtech/qlsm/pull/20) | Development and maintenance improvements. |
| `v1.2.8` | 2026-04-17 | [#19](https://github.com/dngrtech/qlsm/pull/19) | Bug fixes and performance improvements. |
| `v1.2.7` | 2026-04-17 | [#18](https://github.com/dngrtech/qlsm/pull/18) | Bug fixes and performance improvements. |
| `v1.2.6` | 2026-04-17 | [#17](https://github.com/dngrtech/qlsm/pull/17) | Bug fixes and performance improvements. |
| `v1.2.5` | 2026-04-17 | [#16](https://github.com/dngrtech/qlsm/pull/16) | Bug fixes and performance improvements. |
| `v1.2.4` | 2026-04-17 | [#15](https://github.com/dngrtech/qlsm/pull/15) | Documented cron-based auto-update setup. |
| `v1.2.3` | 2026-04-17 | [#14](https://github.com/dngrtech/qlsm/pull/14) | Bug fixes and performance improvements. |
| `v1.2.2` | 2026-04-17 | [#13](https://github.com/dngrtech/qlsm/pull/13) | Bug fixes and performance improvements. |
| `v1.2.1` | 2026-04-17 | [#12](https://github.com/dngrtech/qlsm/pull/12) | Bug fixes and performance improvements. |
| `v1.2.0` | 2026-04-17 | [#11](https://github.com/dngrtech/qlsm/pull/11) | Added expanded editor support for plugin files and fixed editor theme consistency. |
| `v1.1.8` | 2026-04-16 | [#10](https://github.com/dngrtech/qlsm/pull/10) | Bug fixes and performance improvements. |
| `v1.1.7` | 2026-04-14 | [#9](https://github.com/dngrtech/qlsm/pull/9) | Synced the GitHub Pages landing page with README content. |
| `v1.1.6` | 2026-04-12 | [#8](https://github.com/dngrtech/qlsm/pull/8) | Auto-opens Add Host after the first password change. |
| `v1.1.5` | 2026-04-14 | [#7](https://github.com/dngrtech/qlsm/pull/7) | Added the self-host deployment provider. |
| `v1.1.4` | 2026-04-08 | [#5](https://github.com/dngrtech/qlsm/pull/5) | Bug fixes and performance improvements. |
| `v1.1.3` | 2026-04-07 | [#4](https://github.com/dngrtech/qlsm/pull/4) | Bug fixes and performance improvements. |
| `v1.1.2` | 2026-04-07 | [#3](https://github.com/dngrtech/qlsm/pull/3) | Added bundled QL assets, minqlx plugins, and QLFilter sources to version control. |
| `v1.1.1` | 2026-04-07 | [#2](https://github.com/dngrtech/qlsm/pull/2) | Bug fixes and performance improvements. |
| `v1.1.0` | 2026-04-07 | [#1](https://github.com/dngrtech/qlsm/pull/1) | Bug fixes and performance improvements. |
| `v1.0.0` | Before 2026-04-07 | — | Initial QLSM baseline before tracked pull request history. |

</div>
