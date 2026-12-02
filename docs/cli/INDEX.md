# CLI Usage

The CLI tool `mocassino` is installed together with the package,
in the virtual environment where the package is installed.

```bash
mocassino --help
Usage: mocassino [OPTIONS] COMMAND [ARGS]...

  Lightweight audio player based on MOC for Pirate Audio hats.

  The options go before the command, and are shared by all the commands.

Options:
  --buttons-origin [gpio|none|pirateaudio|simulator]
                                  Where the button events come from
                                  (buttons.origin).
  -c, --configuration-file-path FILE
                                  YAML configuration file.
  --display-brightness FLOAT RANGE
                                  Brightness of the display
                                  (display.brightness), between 0.0 and 1.0.
                                  [0.0<=x<=1.0]
  --display-orientation [0|90|180|270]
                                  Orientation of the display
                                  (display.orientation), in degrees clockwise.
  --display-target [none|pirateaudio|simulator|st7789]
                                  Where the screen is drawn (display.target).
  -l, --library-directory-path DIRECTORY
                                  Music root directory
                                  (library.directory_path).
  --simulator                     Shortcut for '--buttons-origin simulator
                                  --display-target simulator'.
  -s, --state-file-path FILE      YAML state file.
  -v, --verbose                   Log debug messages.
  -V, --version                   Show the version and exit.
  --help                          Show this message and exit.

Commands:
  configuration  Print the effective configuration, in YAML format, or...
  run            Run the service.
  version        Print the version and exit.
```

The options above are global: they go before the command,
and are shared by all the commands
(e.g., `mocassino --verbose --simulator run --foreground`).
The options of a command go after it.


## Commands

### `mocassino configuration`

Print the effective configuration, in YAML format,
that is, the default values changed by the configuration file
and by the command line options.

```bash
mocassino configuration --help

Usage: mocassino configuration [OPTIONS]

  Print the effective configuration, in YAML format, or write it to a file.

Options:
  --default                    Print the default values, ignoring the
                               configuration file and the global options
                               (except --display-brightness, --display-
                               orientation, -l / --library-directory-path, and
                               --simulator).
  -o, --output-file-path FILE  Write the configuration to this file instead of
                               printing it; without a value, to the default
                               configuration file.
  -y, --yes                    Write the output file even if it already
                               exists.
  --help                       Show this message and exit.
```

The option `--default` prints the default values
instead of reading the actual configuration file
located at `~/.config/mocassino/configuration.yaml`.
It works even if the configuration file is not valid,
and its output can be used as a starting point for a configuration file:

```bash
mocassino configuration --default
buttons:
  button_map:
    menu:
      A: menu_back
      B: menu_select
      X: menu_up
      X_long: menu_select
      Y: menu_down
      Y_long: menu_select
    playback:
      A: play_pause
      A_long: open_menu
      B: next
      B_long: previous
      X: volume_up
      X_hold: seek_forward
      Y: volume_down
      Y_hold: seek_backward
  long_press_time: 0.6
  origin: pirateaudio
  repeat_hold_time: 0.3
display:
  brightness: 1.0
  colors:
    accented: limegreen
    background: black
    muted: silver
    normal: white
    track: dimgray
  font_file_path: null
  orientation: 0
  target: pirateaudio
  timeout: 60
  ui_elements:
    right_timer_value: end_time
    show_playlist_bar: true
    show_progress_bar: true
    show_side_icons: true
    show_timers: true
    show_volume_bar: true
library:
  directory_path: /home/mocassino
playback:
  seek_step: 10
  volume_default: 50
  volume_step: 5
run:
  moc_state_on_exit: do_nothing
  mode: background
  refresh_delay: 0.5
  save_state:
    on_exit: true
    on_refresh: false
    on_startup: true
    on_state_change: true
    on_track_change: true
    on_volume_change: true
screenshot:
  minimum_delay: 1.0
  on_main_loop: false
  on_signal: true
  output_directory_path: /home/mocassino/.screenshots
  signals:
    single: USR1
    start: TTIN
    stop: TTOU
startup:
  playlist: use_saved
  state: use_saved
  volume: use_saved
system:
  mocp_file_path: mocp
  reboot_command:
  - sudo
  - systemctl
  - reboot
  restart_service_command:
  - sudo
  - systemctl
  - restart
  - mocassino.service
  shutdown_command:
  - sudo
  - shutdown
  - -h
  - now
```

See
[this document](../CONFIGURATION_FILE.md)
for a detailed explanation of the semantics of each key.

The `-o / --output-file-path` option writes to file instead of printing
to the standard output.
The value is optional: without it, the file is the default configuration file
located at `~/.config/mocassino/configuration.yaml`.
If the file already exists, the command fails without changing it,
unless the confirmation option `-y / --yes` is given too:

```bash
# write the effective configuration, with the simulator selected, to a file
mocassino --simulator configuration -o /path/to/configuration.yaml
Configuration written to '/path/to/configuration.yaml'

# write the default values to the default configuration file, replacing it
mocassino configuration --default -o -y
```

The global options `--display-brightness`,
`--display-orientation`, `--library-directory-path`,
`--simulator` can be combined with `--default` to override
the value of the corresponding keys while keeping the default values
for the remaining keys:

```bash
# write the default values to the default configuration file, replacing it,
# but set "simulator" value for the keys "buttons.origin" and "display.target"
# and "/music" value for the key "library.directory_path"
mocassino --simulator configuration --library-directory-path /music  --default -o -y
```

### `mocassino run`

Run the service: handle the buttons, pilot the display,
and send the playback commands to MOC.

```bash
mocassino run --help

Usage: mocassino run [OPTIONS]

  Run the service.

  A configuration file that is not valid is moved to a backup next to it, and
  replaced with one with the default values, so that the service can start.

  The SIGINT and SIGTERM signals stop the service. The signals in the
  configuration make it save a screenshot of the display (by default, SIGUSR1:
  e.g., "killall -USR1 mocassino"), and start and stop saving one at each step
  of its main loop (by default, SIGTTIN and SIGTTOU). The other signals that
  can be configured for that (by default, SIGUSR2) do nothing; none of them
  does anything, if the configuration says not to save screenshots on signals.

Options:
  -b, --background / -f, --foreground
                                  Run detached from the terminal or attached
                                  to it (run.mode). If neither is given, as
                                  the configuration says.
  --help                          Show this message and exit.
```

Before starting, the command checks that the configuration is valid,
that the music root directory exists, and that `mocp` can be found:
if not, it prints an error and exits.

When it starts, the service starts the MOC server, if it is not already running,
and sets the playback state and volume depending on the configuration settings
`startup.state` and `startup.volume` (see below).
If there is not state file saved, `playback.volume_default` is used.

#### Background And Foreground

With `-b / --background`, the command prints the identifier of the process
running the service, and returns:

```bash
mocassino run
mocassino is running in background (PID 15875)
```

The service keeps running, detached from the terminal.
Its log messages are sent to the system log, if available:

```bash
journalctl -t mocassino
```

To stop the service, send it the `SIGTERM` signal:

```bash
kill 15875
```

With `-f / --foreground`, the service stays attached to the terminal,
where it writes its log messages, until `Ctrl+C` is pressed.

When neither option is given,
the `run.mode` setting of the configuration file decides:
it is `background` by default; but on a PC, where the simulator is typically used,
it can be set to `foreground` to always run in foreground.

#### Running Without The Hardware

The buttons and the display can be replaced independently, with the global options:

| Option             | Value         | Meaning                                       |
|--------------------|---------------|-----------------------------------------------|
| `--buttons-origin` | `pirateaudio` | The buttons of the Pirate Audio hat (default) |
| `--buttons-origin` | `gpio`        | Synonym of `pirateaudio`                      |
| `--buttons-origin` | `simulator`   | The buttons of the simulator window           |
| `--buttons-origin` | `none`        | No buttons                                    |
| `--display-target` | `pirateaudio` | The display of the Pirate Audio hat (default) |
| `--display-target` | `st7789`      | Synonym of `pirateaudio`                      |
| `--display-target` | `simulator`   | The simulator window                          |
| `--display-target` | `none`        | No display: no draw action is performed       |

The buttons of the Pirate Audio hat are on the GPIO pins:

- `A`: 5,
- `B`: 6,
- `X`: 16, and
- `Y`: 24.

> [!WARNING]
> Boards made before 23 January 2020 have `Y` on pin 20.
> As the board cannot tell which, `Y` is read on both pins: on the later boards,
> pin 20 is used by the audio and cannot be read, so only pin 24 is;
> on the earlier ones, pin 24 is not connected, so it never reports a press.
> If `Y` cannot be read on either pin, the service stops with an error.

The `--simulator` option selects the `simulator` value
for both options `--buttons-origin` and `--display-target`.
For instance:

```bash
mocassino --simulator --library-directory-path ~/music run --foreground
```

will show the Tk-based simulator,
a window showing the display (magnified) and the four buttons:

![Simulator](../../imgs/simulator.png)

In the simulator window:

- click a button for a short press,
  or keep it pressed for a long press and for the hold presses,
  which repeat until it is released;
- alternatively, type `a`, `b`, `x`, or `y` for a short press,
  and `A`, `B`, `X`, or `Y` for a long press;
- or use the arrow keys: left for `A`, right for `B`, up for `X`,
  and down for `Y`, for a short press, and together with `Shift`
  for a long press;
- close the window to stop the service.

> [!NOTE]
> When running in the simulator, certain commands have no effect
> and a log message is printed instead: they are
> `Restart Service`, `Reboot` and `Shut down`.

#### Saving A Screenshot

To save a screenshot of what the display shows, send the running service
the `SIGUSR1` signal (or the one set by `screenshot.signals.single`).
Its process is named `mocassino`, so `killall` finds it:

```bash
# when the service runs as your user
killall -USR1 mocassino

# when the service has been installed with the installer script
sudo killall -u mocassino -USR1 mocassino
```

The screenshot is saved within the refresh delay (`run.refresh_delay`),
or once `screenshot.minimum_delay` seconds have passed
since the screenshot before it,
as a PNG file of 240 x 240 pixels, named after the current date and time,
in the directory set by `screenshot.output_directory_path`
(e.g., `~/.screenshots/20261128090507.mocassino.png`).
The path of the file is written to the log.

The screenshot is always upright, whatever the `display.orientation`,
and it is saved even while the display is turned off by the `display.timeout`,
showing what the display would show if not turned off.

To save a screenshot at each step of the main loop of the service
(i.e., at every refresh, and whenever a button is pressed),
but for the steps within `screenshot.minimum_delay` seconds from the last screenshot,
send it the `SIGTTIN` signal (or the one set by `screenshot.signals.start`);
to stop, send it the `SIGTTOU` signal (or the one set by `screenshot.signals.stop`):

```bash
killall -TTIN mocassino
# ... use the buttons ...
killall -TTOU mocassino
```

These screenshots are also numbered, from 1, in the order they are saved,
as several of them can be saved in the same second
(e.g., `~/.screenshots/20261128090507.000001.mocassino.png`).
For example, with `screenshot.minimum_delay` set to `5`,
a screenshot is saved about every 5 seconds.
The log says when the service starts and stops saving them,
and how many it saved;
the path of each file is only logged with `-v / --verbose`.
If one of them cannot be saved (e.g., because the device ran out of space),
the service stops saving them.

To make the service save a screenshot at each step from when it starts,
without sending it a signal, set `screenshot.on_main_loop` to `true`.

> [!WARNING]
> Be careful about the space on the device when activating the
> `screenshot.on_main_loop` option or when sending
> the `screenshot.signal.start` signal!

To make the service do nothing when it receives these signals,
set `screenshot.on_signal` to `false`.

> [!WARNING]
> Do not use `systemctl kill --signal=SIG... mocassino` to send the signals:
> they also reach the MOC server, which will be terminated.

### `mocassino version`

Print the version and exit, as the `-V / --version` global option does:

```bash
mocassino version
mocassino, version 1.0.0
```
