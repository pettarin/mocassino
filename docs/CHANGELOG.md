# Changelog

All notable changes to this project will be documented in this file.

> [!NOTE]
> The format is based on
> [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
> and this project adheres to
> [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.4] - To be released


## [1.0.3] - 2026-12-07

### Changed

- Publish both `sdist` and `wheel` to `pypi.org`


## [1.0.2] - 2026-12-04

### Fixed

- Absolute URLs for all the pictures referenced in the main `README.md`,
  so that they will be rendered properly by `pypi.org`


## [1.0.1] - 2026-12-04

### Changed

- Updated the classifiers in `pyproject.toml`


## [1.0.0] - 2026-12-02

### Added

- Document the configuration and state files

### Changed

- Version bump to `1.0.0` for the first public release
- Updated documentation


## [0.0.11] - 2026-11-30

### Fixed

- Absolute URLs for the pictures referenced in the main `README.md`,
  so that they will be rendered properly by `pypi.org`


## [0.0.10] - 2026-11-29

### Added

- Photographs of actual devices and screenshots of the display
  for the main screens/menus to the main `README.md` file
- The "GUI Usage" page to `docs/gui/INDEX.md`, containing screenshots
  of all available screens and menus

### Fixed

- A defect in the installer script that was not resolving
  the `$HOME` directory correctly, resulting in errors when saving screenshots


## [0.0.9] - 2026-11-28

### Added

- Section `screenshot` in the configuration file,
  and the corresponding logic to save screenshots of the display to file

### Changed

- The name of the running service is `mocassino`


## [0.0.8] - 2026-11-28

### Added

- Options `--no-install-apt-dependencies` and `--no-install-sudoers`
  to the install script, to bypass the newly added actions of installing
  `apt` dependencies and of adding a `sudoers` file
- Option `--uninstall-user` to the install script,
  to force removing the user added by the script itself when uninstalling
- The `ExecStartPre` command to play some silence before starting the service,
  to ensure the `Master` software volume control is present

### Changed

- The installer script runs the service as the `mocassino` user by default,
  instead of `pi`


## [0.0.7] - 2026-11-27

### Added

- The `About mocassino` menu in the top level menu
- The `version` command

### Changed

- Renamed the `--brightness` and `--orientation` options
  of the `configuration` command as the global options
  `--display-brightness` and `--display-orientation`


## [0.0.6] - 2026-11-27

### Added

- The `Library directory` item in the `Settings > Run` menu
- The `Restart service` item in the `System` menu

### Changed

- Reboot command in the example configuration file and in the documentation


## [0.0.5] - 2026-11-27

### Added

- The `install.sh` script

### Changed

- Default reboot command to `sudo systemctl reboot`


## [0.0.4] - 2026-11-21

### Added

- Global option `-s / --state-file-path` to set the path of the state file

### Removed

- The short form `-s` for the global option `--simulator`


## [0.0.3] - 2026-11-20

### Added

- Some additional improvements to the usuability of the service,
  not worth mentioning explicitly one by one


## [0.0.2] - 2026-11-20

### Added

- First actual implementation of the service


## [0.0.1] - 2026-11-18

### Added

- Initial release (just to reserve the package name in PyPI)
