# Changelog

All notable changes to this project will be documented in this file.

> [!NOTE]
> The format is based on
> [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
> and this project adheres to
> [Semantic Versioning](https://semver.org/spec/v2.0.0.html).


## [0.0.9] - To be released

### Added

- Saving a screenshot of the display to a PNG file
  when the service receives the `SIGUSR1` signal (e.g., `killall -USR1 mocassino`)
- Saving a screenshot of the display at each step of the main loop,
  from when the service receives the `SIGTTIN` signal
  until it receives the `SIGTTOU` signal
- The `screenshot` section of the configuration file, with the settings
  `screenshot.minimum_delay`, defaulting to `1.0`,
  `screenshot.on_main_loop`, defaulting to `false`,
  `screenshot.on_signal`, defaulting to `true`,
  `screenshot.output_directory_path`, defaulting to `~/.screenshots`,
  and `screenshot.signals.single`, `screenshot.signals.start`,
  and `screenshot.signals.stop`, defaulting to `USR1`, `TTIN`, and `TTOU`

### Changed

- The process of the running service is named `mocassino`,
  instead of after the Python interpreter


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
