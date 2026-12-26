# Kalidroid

Kalidroid uses the official Kali NetHunter Rootless environment in Termux. It
does not fake command output: shell, package manager, filesystem and process
commands run in the installed Kali userland.

## Install on Android

1. Install/open Termux from the official NetHunter Store or another supported
   Termux source.
2. Put this project in Termux storage, then run:

   ```sh
   bash install-termux.sh
   ```

3. Open a new Termux session and run:

   ```sh
   kalidroid setup
   ```

   This installs the prerequisites and runs Kali's official NetHunter Rootless
   installer. Follow its image selection prompts. The download and extraction
   need free storage.

4. Start the menu with `kalidroid`, or start a real shell with
   `kalidroid shell` / `nh`.

## Commands

- `kalidroid shell` — Kali user shell
- `kalidroid root` — root inside the PRoot userland
- `kalidroid files` — Kali shell for real file operations
- `kalidroid packages` — interactive APT search/install/remove/list page
- `kalidroid system` — live Kali release, kernel and filesystem information
- `kalidroid processes` — live Kali process list
- `kalidroid network` — live interfaces and routes
- `kalidroid update` — `apt update` and `apt full-upgrade`
- `kalidroid default` — install `kali-linux-default` after confirmation
- `kalidroid everything` — request `kali-linux-everything` after confirmation
- `kalidroid kex` / `kalidroid stop` — control the KeX service
- `kalidroid <command...>` — pass a command to NetHunter

The root shell is emulated by PRoot; it does not root Android. Android's kernel
and device restrictions still apply, so some Kali tools and hardware features
will not work. Package availability depends on the ARM architecture and Kali
repositories. Kali's `kali-linux-everything` is available through the explicit
`everything` command, but it can need tens of GB and some packages cannot run
on this device.

The pages are a Termux shell menu, not an in-browser terminal. A normal HTML
page cannot spawn an Android PTY or access Termux files directly. Use the
Termux terminal for real interactive shell I/O; NetHunter KeX is available for
a desktop session.

Official setup and usage reference: [Kali NetHunter Rootless](https://www.kali.org/docs/nethunter/nethunter-rootless/).
