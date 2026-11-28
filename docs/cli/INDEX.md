# CLI Usage

The CLI tool `mocassino` is installed together with the package,
in the virtual environment where the package is installed.

```text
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
  configuration  Print the effective configuration, in YAML format.
  run            Run the service.
  version        Print the version and exit.
```

The options above are global: they go before the command, and are shared by all the commands
(e.g., `mocassino --verbose --simulator run --foreground`).
The options of a command go after it.


## Commands

### `mocassino run`

Run the service: handle the buttons, pilot the display,
and send the playback commands to MOC.

```text
Usage: mocassino run [OPTIONS]

  Run the service.

Options:
  -b, --background / -f, --foreground
                                  Run detached from the terminal or attached
                                  to it (run.mode). If neither is given, as
                                  the configuration says.
  --help                          Show this message and exit.
```

Before starting, the command checks that the configuration is valid,
that the music root directory exists, and that `mocp` can be found:
if not, it prints the error and exits.

When it starts, the service starts the MOC server, if it is not already running,
and sets the MOC volume to the one saved in the state file or, if there is none,
to `playback.volume_default`.

> [!NOTE]
> MOC does not report its volume to command line clients,
> so `mocassino` keeps track of the volume by itself,
> and saves it in its state file.

#### Background And Foreground

With `-b / --background`, the command prints the identifier of the process running the service, and returns:

```bash
$ mocassino run
mocassino is running in background (PID 15875)
```

The service keeps running, detached from the terminal.
Its log messages are sent to the system log, if available:

```bash
$ journalctl -t mocassino
```

To stop the service, send it the `SIGTERM` signal:

```bash
$ kill 15875
```

#### Saving A Screenshot

To save a screenshot of what the display shows, send the running service
the `SIGUSR1` signal (or the one set by `screenshot.signals.single`).
Its process is named `mocassino`, so `killall` finds it:

```bash
# when the service runs as your user
$ killall -USR1 mocassino

# when the service has been installed with the installer script
$ sudo killall -USR1 mocassino
```

The screenshot is saved within the refresh delay (`run.refresh_delay`),
or once `screenshot.minimum_delay` seconds have passed since the screenshot before it,
as a PNG file of 240 x 240 pixels, named after the current date and time,
in the directory set by `screenshot.output_directory_path`
(e.g., `~/.screenshots/20261128090507.mocassino.png`).
The path of the file is written to the log.

The screenshot is always upright, whatever the `display.orientation`,
and it is saved even while the display is turned off by the `display.timeout`,
showing what the display would show.

To save a screenshot at each step of the main loop of the service
(i.e., at every refresh, and whenever a button is pressed),
but for the steps within `screenshot.minimum_delay` seconds from the last screenshot,
send it the `SIGTTIN` signal (or the one set by `screenshot.signals.start`);
to stop, send it the `SIGTTOU` signal (or the one set by `screenshot.signals.stop`):

```bash
$ sudo killall -TTIN mocassino
# ... use the buttons ...
$ sudo killall -TTOU mocassino
```

These screenshots are also numbered, from 1, in the order they are saved,
as several of them can be saved in the same second
(e.g., `~/.screenshots/20261128090507.000001.mocassino.png`).
For example, with `screenshot.minimum_delay` set to `5`,
a screenshot is saved about every 5 seconds.
The log says when the service starts and stops saving them, and how many it saved;
the path of each file is only logged with `-v / --verbose`.
If one of them cannot be saved, the service stops saving them.

To make the service save a screenshot at each step from when it starts,
without sending it a signal, set `screenshot.on_main_loop` to `true`.

To make the service do nothing when it receives these signals,
set `screenshot.on_signal` to `false`.

> [!WARNING]
> With the default settings, about one screenshot is saved every second,
> until the service is told to stop, or it is stopped: mind the free space on the disk.

> [!WARNING]
> Do not use `systemctl kill --signal=SIGUSR1 mocassino` to send the signals:
> they also reach the MOC server, which can be terminated by them.

With `-f / --foreground`, the service stays attached to the terminal,
where it writes its log messages, until `Ctrl+C` is pressed.

When neither option is given, the `run.mode` setting of the configuration file decides.
It is `background` by default; on a PC, where the simulator is typically used,
it can be set to always run in foreground:

```yaml
run:
  mode: foreground
```

#### Running Without The Hardware

The buttons and the display can be replaced independently, with the global options:

| Option | Value | Meaning |
|---|---|---|
| `--buttons-origin` | `pirateaudio` | The buttons of the Pirate Audio hat (default) |
| `--buttons-origin` | `gpio` | Synonym of `pirateaudio` |
| `--buttons-origin` | `simulator` | The buttons of the simulator window |
| `--buttons-origin` | `none` | No buttons |
| `--display-target` | `pirateaudio` | The display of the Pirate Audio hat (default) |
| `--display-target` | `st7789` | Synonym of `pirateaudio` |
| `--display-target` | `simulator` | The simulator window |
| `--display-target` | `none` | No display: no draw action is performed |

The buttons of the Pirate Audio hat are on the GPIO pins 5 (`A`), 6 (`B`), 16 (`X`), and 24 (`Y`),
except that the boards made before 23 January 2020 have `Y` on pin 20.
As the board cannot tell which, `Y` is read on both pins: on the later boards,
pin 20 is used by the audio and cannot be read, so only pin 24 is;
on the earlier ones, pin 24 is not connected, so it never reports a press.
If `Y` cannot be read on either pin, the service stops with an error.

The `--simulator` option selects the simulator for both.
The simulator is a window showing the display, enlarged, and the four buttons:

```bash
$ mocassino --simulator --library-directory-path ~/music run --foreground
```

In the simulator window:

- click a button for a short press,
  or keep it pressed for a long press and for the hold presses, which repeat until it is released;
- alternatively, type `a`, `b`, `x`, or `y` for a short press,
  and `A`, `B`, `X`, or `Y` for a long press together with a single hold press;
- or use the arrow keys: left for `A`, right for `B`, up for `X`, and down for `Y`,
  for a short press; with `Shift`, for a long press together with a single hold press;
- close the window to stop the service.

With the simulator, `Reboot now` and `Shut down now` in the `System` menu never run
`system.reboot_command` and `system.shutdown_command`,
so that the development machine is not rebooted or shut down by mistake:
the command is only logged, and the window goes dark as the display would,
until the window is closed.
Likewise, `Restart now` never runs `system.restart_service_command`:
the command is only logged, with a warning, and nothing else happens.

The simulator requires Tk (the `tkinter` module of the Python standard library),
which is only loaded when the simulator is used.


### `mocassino configuration`

Print the effective configuration, in YAML format,
that is, the default values changed by the configuration file
and by the command line options.
The command uses the same global options of `mocassino run`,
so it can be used to check what the service would run with
(e.g., `mocassino --simulator configuration`).

```text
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

With `-o / --output-file-path`, the configuration is written to a file instead of being printed.
The value is optional: without it, the file is the default configuration file,
`~/.config/mocassino/configuration.yaml`.
If the file already exists, the command fails without touching it,
unless `-y / --yes` is given too:

```bash
$ # write the effective configuration, with the simulator selected, to a file
$ mocassino --simulator configuration -o /path/to/configuration.yaml
Configuration written to '/path/to/configuration.yaml'

$ # write the default values to the default configuration file, replacing it
$ mocassino configuration --default -o -y

$ # the same, with the simulator selected (e.g., on a PC)
$ mocassino --simulator configuration --default -o -y
```

With the `--display-orientation` global option, the configuration printed or written
has that `display.orientation`, whatever the configuration file says; it also applies with `--default`.
Together with `-o`, it sets the orientation of the display for the next runs:

```bash
$ # turn what is shown on the display upside down, keeping the rest of the configuration
$ mocassino --display-orientation 180 configuration -o -y
```

Likewise, with the `--display-brightness` global option, the configuration printed or written
has that `display.brightness`, a value between `0.0` and `1.0`, whatever the configuration file says;
it also applies with `--default`, and it can be given together with `--display-orientation`:

```bash
$ # dim the display to 60% for the next runs, keeping the rest of the configuration
$ mocassino --display-brightness 0.6 configuration -o -y
```

With `--default`, it prints the default values instead,
whatever the configuration file and the global options other than
`--display-brightness`, `--display-orientation`,
`-l / --library-directory-path`, and `--simulator` say.
It works even if the configuration file is not valid,
and its output can be used as a starting point for a configuration file:

```bash
$ mocassino configuration --default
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
  directory_path: /home/pi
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
  output_directory_path: /home/pi/.screenshots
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


### `mocassino version`

Print the version and exit, as the `-V / --version` global option does:

```bash
$ mocassino version
mocassino, version 0.0.7
```


## Configuration File

The permanent settings are read from a YAML file:
the one given with `-c / --configuration-file-path`, or,
if the option is not given and the file exists,
`~/.config/mocassino/configuration.yaml`.

The file has the same structure printed by `mocassino configuration`.
Every section and every key is optional:
what is missing takes its default value.
Unknown sections, unknown keys, and invalid values are reported as errors.

So that the service can always start, `mocassino run` does not stop on a file that is not valid
(e.g., not valid YAML, or with an unknown key or an invalid value):
it moves the file to a backup next to it, named after the time,
e.g., `~/.config/mocassino/configuration.yaml.20261119153005.bak`,
writes a new file with the default values in its place, logs a warning, and starts.
The older backups are kept.
As with `Reset all settings`, the new file keeps the simulator for the buttons and the display,
if the run uses it.
A file that cannot be read, or that is given with `-c` but does not exist,
is still reported as an error, and so is any file for `mocassino configuration`.

| Key | Default | Meaning |
|---|---|---|
| `buttons.button_map` | see below | The action of each button, in each mode |
| `buttons.long_press_time` | `0.6` | How long a button must be held for a long press, in seconds |
| `buttons.origin` | `pirateaudio` | Where the button events come from: `pirateaudio` (or its synonym `gpio`), `none`, or `simulator` |
| `buttons.repeat_hold_time` | `0.3` | How often the hold press of a held button repeats, in seconds |
| `display.brightness` | `1.0` | The brightness of the display, between `0.0` (backlight off) and `1.0` (full brightness); it only applies to the Pirate Audio display, not to the simulator; it can be changed from the `Settings` menu |
| `display.colors.accented` | `limegreen` | The color of what is highlighted: the progress, playlist, and volume bars, the state icon, the title of the menus, and the selected menu item (see below for the colors) |
| `display.colors.background` | `black` | The color of the background, also used for the label of the selected menu item |
| `display.colors.muted` | `silver` | The color of the secondary text (e.g., the album and the times), of the icons of the buttons, and of the scrollbar of the menus |
| `display.colors.normal` | `white` | The color of the main text (e.g., the title of the track, and the menu items) |
| `display.colors.track` | `dimgray` | The color of the background of the bars, of the title of the menus, and of the scrollbar |
| `display.font_file_path` | none | The TrueType font; if not set, the bundled Roboto Regular |
| `display.orientation` | `0` | By how many degrees, clockwise, what is shown on the display is rotated: `0`, `90`, `180`, or `270`; it can be changed from the `Settings` menu |
| `display.target` | `pirateaudio` | Where the screen is drawn: `pirateaudio` (or its synonym `st7789`), `none`, or `simulator` |
| `display.timeout` | `60` | After how many seconds without a button press the display is turned off: `0` (never), `5`, `10`, `15`, `20`, `30`, `60`, `120`, or `300`; the time counts from the start of the service, or from the last button press; any button turns the display on again, without doing anything else; it can be changed from the `Settings` menu |
| `display.ui_elements.right_timer_value` | `end_time` | What the timer on the right shows in playback mode: `end_time` for the time at which the track ends (its length), or `remaining_time` for the time left until then (e.g., `-3:25`); it can be changed from the `Settings` menu |
| `display.ui_elements.show_playlist_bar` | `true` | Whether the playlist bar is shown in playback mode, if `display.ui_elements.show_side_icons` is `true`; it can be changed from the `Settings` menu |
| `display.ui_elements.show_progress_bar` | `true` | Whether the progress bar of the track is shown in playback mode (if not, the album takes its place, right above the times); it can be changed from the `Settings` menu |
| `display.ui_elements.show_side_icons` | `true` | Whether the icons of the buttons are shown in playback mode, with the playlist and volume bars next to them; it can be changed from the `Settings` menu |
| `display.ui_elements.show_timers` | `true` | Whether the times of the track and the icon of the state of the playback are shown in playback mode (if not, the progress bar and the album move down into their row); it can be changed from the `Settings` menu |
| `display.ui_elements.show_volume_bar` | `true` | Whether the volume bar is shown in playback mode, if `display.ui_elements.show_side_icons` is `true`; it can be changed from the `Settings` menu |
| `library.directory_path` | `~` | The music root directory; by default, the home directory of the user running the service (e.g., `/home/pi`) |
| `playback.seek_step` | `10` | The amount of each seek, in seconds; it can be changed from the `Settings` menu |
| `playback.volume_default` | `50` | The default volume, between 0 and 100: the one set when the service starts if `startup.volume` is `use_default`, or if there is no saved volume; it can be changed from the `Settings` menu |
| `playback.volume_step` | `5` | The amount of each volume change, between 1 and 100; it can be changed from the `Settings` menu |
| `run.moc_state_on_exit` | `do_nothing` | What the service does to MOC when it exits (e.g., when it is stopped, or when the host shuts down): `do_nothing`, `pause`, `stop`, or `quit` (which shuts the MOC server down); the state is saved before, so that the playback can be resumed on the next start; it can be changed from the `Settings` menu |
| `run.mode` | `background` | Whether the service runs in `background` or in `foreground` when neither `-b` nor `-f` is given |
| `run.refresh_delay` | `0.5` | How long, in seconds, the main loop waits for a button press, at most, before each refresh, when it reads the MOC status, saves the state if needed, and updates the screen; a button press ends the wait at once, so it is not delayed. A smaller value keeps the screen closer to MOC, at the cost of running `mocp` more often. One of `0.25`, `0.5`, `0.75`, `1.0`, `1.5`, `2.0`, and `5.0`; it can be changed from the `Settings` menu |
| `run.save_state.on_exit` | `true` | Whether the state is saved to the state file when the service exits, or before the host is rebooted or shut down from the `System` menu; it can be changed from the `Settings` menu |
| `run.save_state.on_refresh` | `false` | Whether the state is saved to the state file at every refresh (see `run.refresh_delay`), that is, as the position in the track changes; it can be changed from the `Settings` menu |
| `run.save_state.on_startup` | `true` | Whether the state is saved to the state file when the service starts, once the playlist has been set up; it can be changed from the `Settings` menu |
| `run.save_state.on_state_change` | `true` | Whether the state is saved to the state file when the playback is paused, resumed, or stopped; it can be changed from the `Settings` menu |
| `run.save_state.on_track_change` | `true` | Whether the state is saved to the state file when the track changes; it can be changed from the `Settings` menu |
| `run.save_state.on_volume_change` | `true` | Whether the state is saved to the state file when the volume changes; it can be changed from the `Settings` menu |
| `screenshot.minimum_delay` | `1.0` | How long, in seconds, the running service waits, at least, between a screenshot and the next one: `0` (no wait) or more; within it, a single screenshot asked for is saved as soon as the wait is over, and the screenshots saved at each step skip the step |
| `screenshot.on_main_loop` | `false` | Whether the service saves a screenshot at each step of its main loop from when it starts, as if it had received the `screenshot.signals.start` signal; the `screenshot.signals.stop` signal stops it, if `screenshot.on_signal` is `true` |
| `screenshot.on_signal` | `true` | Whether the running service saves screenshots when it receives the `screenshot.signals`; if `false`, it does nothing when it receives them |
| `screenshot.output_directory_path` | `~/.screenshots` | The directory where the screenshots are saved (see [Saving A Screenshot](#saving-a-screenshot)); it is created when the first screenshot is saved; with the installer script, it is `/opt/mocassino/run/.screenshots` |
| `screenshot.signals.single` | `USR1` | The signal making the running service save a single screenshot |
| `screenshot.signals.start` | `TTIN` | The signal making the running service start saving a screenshot at each step of its main loop |
| `screenshot.signals.stop` | `TTOU` | The signal making the running service stop saving a screenshot at each step of its main loop |
| `startup.playlist` | `use_saved` | What the service does about the playlist when it starts: `open_library`, `use_moc_state`, or `use_saved` (see below); it can be changed from the `Settings` menu |
| `startup.state` | `use_saved` | What playback state the service sets when it starts: `pause`, `play`, `stop`, or `use_saved` (see below); it can be changed from the `Settings` menu |
| `startup.volume` | `use_saved` | What volume the service sets when it starts: `use_default` (the one in `playback.volume_default`) or `use_saved` (the one saved in the state file); it can be changed from the `Settings` menu |
| `system.mocp_file_path` | `mocp` | The `mocp` executable |
| `system.reboot_command` | `sudo systemctl reboot` | The command rebooting the host, as a string or as a list; it is never run when the simulator is used |
| `system.restart_service_command` | `sudo systemctl restart mocassino.service` | The command restarting the service, as a string or as a list; it is never run when the simulator is used |
| `system.shutdown_command` | `sudo shutdown -h now` | The command shutting down the host, as a string or as a list; it is never run when the simulator is used |

> [!NOTE]
> The bundled Roboto Regular covers the Latin (including Vietnamese), Greek, and Cyrillic
> alphabets, but not, e.g., Arabic, Chinese, Hebrew, Japanese, or Korean:
> the characters it lacks are drawn as empty boxes.
> If your music library needs them, set `display.font_file_path` to a font that has them.

Each of the `screenshot.signals` is one of `TTIN`, `TTOU`, `USR1`, or `USR2`
(the name of the signal, without the `SIG` prefix), and they must all be different.
The running service does nothing when it receives the one that is not used.

Each of the `display.colors` is either an HTML code, `#RGB` or `#RRGGBB` (e.g., `#00F` or `#0000FF`),
or a [CSS color name](https://developer.mozilla.org/en-US/docs/Web/CSS/named-color)
(e.g., `orange`, `darkgray`, or `white`; the case does not matter).
The colors not set take their defaults.
They can also be changed from the `Settings` menu, among the named colors (see below).
In the YAML file, the HTML codes have to be quoted, as `#` starts a comment:

```yaml
display:
  colors:
    accented: "#FFB000"
    muted: gray
```

The command line options take precedence over the configuration file:

| Option | Key |
|---|---|
| `--buttons-origin` | `buttons.origin` |
| `--display-brightness` | `display.brightness` |
| `--display-orientation` | `display.orientation` |
| `--display-target` | `display.target` |
| `-l / --library-directory-path` | `library.directory_path` |

> [!NOTE]
> A setting changed from the `Settings` menu is saved in the configuration file in use:
> the one given with `-c / --configuration-file-path`, or the default one,
> which is created if it does not exist.
> The other values of the file are kept, but the file is written again as a whole:
> the comments in it are lost.

An example of configuration file:

```yaml
display:
  font_file_path: /usr/share/fonts/truetype/dejavu/DejaVuSans.ttf
library:
  directory_path: /home/pi/music
playback:
  volume_default: 30
```

### State File

The player remembers its state from one run to the next
in a YAML file, which it writes by itself:
the one given with `-s / --state-file-path`, or,
if the option is not given, `~/.config/mocassino/state.yaml`.
The file does not need to exist: it is created when the state is first saved.

```bash
$ mocassino --state-file-path /path/to/state.yaml run
```

The file looks like this:

```yaml
playback:
  directory_path: /music/Artist/Album
  file_path: /music/Artist/Album/003_Track.flac
  seek: 95
  state: playing
  volume: 85
```

| Key | Meaning |
|---|---|
| `playback.directory_path` | What was being played from: the directory selected in the `Library` menu or, if a single file was selected, that file; when that is not known (e.g., the playback was not started from the `Library` menu), the directory of the track |
| `playback.file_path` | The track that was playing |
| `playback.seek` | The position in the track, in seconds |
| `playback.state` | `playing`, `paused`, or `stopped` |
| `playback.volume` | The volume, between 0 and 100 |

When nothing is playing, the directory and the file are `null`, the position is `0`,
and the state is `stopped`.

When the state is saved is set in `run.save_state` in the configuration file,
or from the `Run` > `Save state` menu of the `Settings`:

| Key | Default | The state is saved |
|---|---|---|
| `run.save_state.on_exit` | `true` | When the service is stopped, and before the host is rebooted or shut down from the `System` menu |
| `run.save_state.on_refresh` | `false` | At every refresh of the main loop (see `run.refresh_delay`) |
| `run.save_state.on_startup` | `true` | When the service starts, once the playlist has been set up (see below) |
| `run.save_state.on_state_change` | `true` | When the playback is paused, resumed, or stopped |
| `run.save_state.on_track_change` | `true` | When the track changes |
| `run.save_state.on_volume_change` | `true` | When the volume changes |

The changes of the track, of the playback state, and of the volume count from what is set up
when the service starts.
The position in the track is saved together with the rest, but by default its change alone does not
make the state be saved, so that the file is not written continuously (e.g., on an SD card):
set `run.save_state.on_refresh` to `true` to save it as it changes.
A change that is not saved (e.g., of the volume, with `run.save_state.on_volume_change` set to `false`)
is saved with the next one that is.
The file is only written when its content would change; with all six set to `false`, it is never written.

When the service starts:

- it restores the volume from the state file, if it has one
  and `startup.volume` is `use_saved`;
  otherwise, it applies `playback.volume_default` from the configuration file;
- it sets up the playlist as `startup.playlist` says:

  | Value | What happens |
  |---|---|
  | `open_library` | MOC is stopped, and the `Library` menu is shown, to select what to play |
  | `use_moc_state` | MOC is left as it is: the display shows whatever it is playing |
  | `use_saved` | MOC is stopped, and the playback saved in the state file is resumed |

- it sets the playback state as `startup.state` says,
  unless `startup.playlist` is `open_library`, in which case it has no effect:

  | Value | With `startup.playlist: use_saved` | With `startup.playlist: use_moc_state` |
  |---|---|---|
  | `pause` | The saved track is resumed at the saved position, paused | MOC is paused, if it is playing |
  | `play` | The saved track is resumed at the saved position, playing | MOC is made to play: resumed if paused, started from the first track of its playlist if stopped |
  | `stop` | The saved directory is given to MOC as its playlist, but nothing is played: play/pause then starts it from its first track | MOC is stopped |
  | `use_saved` | The saved track is resumed at the saved position, playing or paused as it was saved | MOC is left as it is |

To resume the saved playback, the service plays the saved directory from its first track
with the volume at zero, skips to the saved track, goes to the saved position,
pauses if the playback has to be paused, and only then sets the volume.
If the state file has the track but not the directory, the directory of the track is played.
If the saved playback cannot be resumed (e.g., the file no longer exists),
it plays nothing, and the directory, the file, and the position are blanked in the state file
when the state is saved (right away, with `run.save_state.on_startup` set to `true`).

> [!NOTE]
> Once the state file has a volume, `playback.volume_default` is no longer used,
> unless `startup.volume` is set to `use_default`.

> [!NOTE]
> The position is saved at the moments listed above, not continuously:
> if the device loses power while playing, the track is resumed from where it was
> when the state was last saved, which is usually its start.


### Button Map

The four buttons of the Pirate Audio hat are
`A` (top-left), `B` (bottom-left), `X` (top-right), and `Y` (bottom-right).
Each of them can be pressed shortly or held, which gives three kinds of press:

| Press | Key in the button map | When it happens |
|---|---|---|
| Short | `A` | When the button is released before `buttons.long_press_time` |
| Long | `A_long` | Once, as soon as the button has been held for `buttons.long_press_time` |
| Hold | `A_hold` | Together with the long press, and then again every `buttons.repeat_hold_time`, until the button is released |

Use the long press for the actions that must happen once (e.g., opening the menu),
and the hold press for those that must go on while the button is held (e.g., seeking).

The default button map is:

| Button | Playback mode | Menu mode |
|---|---|---|
| `A` | `play_pause` | `menu_back` |
| `A_long` | `open_menu` | |
| `B` | `next` | `menu_select` |
| `B_long` | `previous` | |
| `X` | `volume_up` | `menu_up` |
| `X_hold` | `seek_forward` | |
| `X_long` | | `menu_select` |
| `Y` | `volume_down` | `menu_down` |
| `Y_hold` | `seek_backward` | |
| `Y_long` | | `menu_select` |

The actions are:

| Action | Meaning |
|---|---|
| `menu_back` | Go back one level; from the top level menu, go back to the playback |
| `menu_down` | Select the next item of the menu |
| `menu_select` | Open the selected item, or perform its command |
| `menu_up` | Select the previous item of the menu |
| `next` | Play the next track |
| `open_menu` | Show the top level menu |
| `play_pause` | Toggle between playing and paused; if stopped, play the playlist |
| `previous` | Play the previous track |
| `seek_backward` | Seek backward in the current track, by `playback.seek_step` seconds |
| `seek_forward` | Seek forward in the current track, by `playback.seek_step` seconds |
| `volume_down` | Turn the volume down |
| `volume_up` | Turn the volume up |

In the configuration file, list only what differs from the default;
set an action to `null` to leave a button without action:

```yaml
buttons:
  button_map:
    playback:
      B: previous
      B_long: null
      X_long: next
```

With the default values, holding `X` in playback mode seeks 10 seconds forward
after 0.6 seconds, and then 10 more seconds every 0.3 seconds, until `X` is released.

### Button Icons

In playback mode, a band of 20 pixels on each side of the screen
shows the icons of the actions of the buttons:
those of `A` and `X` at the top, and those of `B` and `Y` at the bottom.
Each button has two icons: at the very top or bottom,
the icon of its long press or, if it has none, of its hold press;
next to it, towards the middle of the screen, the icon of its short press.

The icons follow the button map: a button without action,
or with an action that has no icon (the `menu_*` actions), shows no icon.

The volume is shown as a vertical bar in the band on the right, between the icons of `X` and `Y`:
with the default button map, between the icon turning the volume up, where the bar is full,
and the icon turning the volume down, where the bar is empty.

How far the playback has advanced through the playlist is shown as a vertical bar
in the band on the left, between the icons of `A` and `B`, as high as the volume bar:
it is filled from the top, and the track being played counts as done,
so the bar is full while the last track is played.
MOC does not tell where the current track is in its playlist,
so the playlist is rebuilt as MOC builds it from what it was given to play:
the audio files under the directory selected in the `Library` menu, recursively,
sorted by their full path (or the single file selected);
when the playback was not started from the `Library` menu, the directory of the current track.
The bar is empty when nothing is playing, or when a network stream is.

Set `display.ui_elements.show_playlist_bar` to `false` to hide the playlist bar,
and `display.ui_elements.show_volume_bar` to `false` to hide the volume bar.
Set `display.ui_elements.show_side_icons` to `false` to hide the icons, and with them both bars,
whatever `display.ui_elements.show_playlist_bar` and `display.ui_elements.show_volume_bar` say:
the two bands are then used by the playback information.
Set `display.ui_elements.show_progress_bar` to `false` to hide the progress bar:
the album takes its place, right above the times and the state of the playback.
Set `display.ui_elements.show_timers` to `false` to hide the times and the icon of the state
of the playback: the progress bar and the album move down into their row.
Set `display.ui_elements.right_timer_value` to `remaining_time` to have the timer on the right
show the time left until the end of the track (e.g., `-3:25`), instead of the end, its length.
Both times are written in the shortest form fitting the length of the track,
padded with zeros to it, so that the two have the same form:

| Length of the track | Form | Example (at 5:03, end time and remaining time) |
|---|---|---|
| Less than 10 minutes | `M:SS` | `5:03`, `9:59`, `-4:56` |
| Less than an hour | `MM:SS` | `05:03`, `12:34`, `-07:31` |
| Less than 10 hours | `H:MM:SS` | `0:05:03`, `1:02:05`, `-0:57:02` |
| 10 hours or more | `HH:MM:SS` | `00:05:03`, `10:00:00`, `-09:54:57` |

The five can also be shown or hidden, and the timer on the right changed, while the service runs,
from the `UI elements` menu of the `Display` settings.


### Orientation

With `display.orientation`, what is shown on the display is rotated clockwise by
90, 180, or 270 degrees, for a device that is mounted or held turned
the other way by the same angle.

The buttons follow the rotation: for who looks at the display the right way up,
the button at each corner keeps doing the same thing.
For example, with `180` the device is used upside down, and its `Y` button,
which is then at the top-left, does what `A` does at `0`.
In the button map, the names of the buttons are then those of the corners
(`A` top-left, `B` bottom-left, `X` top-right, `Y` bottom-right), not those printed on the hat.

| Orientation | `A` does what is mapped to | `B` | `X` | `Y` |
|---|---|---|---|---|
| `0` | `A` | `B` | `X` | `Y` |
| `90` | `B` | `Y` | `A` | `X` |
| `180` | `Y` | `X` | `B` | `A` |
| `270` | `X` | `A` | `Y` | `B` |

With `90` and `270` the buttons of the hat end up above and below the display,
not at its sides: the icons of the buttons are still drawn in the bands at the sides,
near the corner of each button.


## Menus

The top level menu has the following items:

- `Library`: browse the music root directory.
  Each directory lists `Play this folder`, its subdirectories,
  and its audio files (FLAC, MP3, OGG, and WAV).
  Selecting `Play this folder` or an audio file
  replaces the MOC playlist with it, and plays it.
- `Settings`: change the settings of the running service.
  A setting that is either on or off has a square on the right of its row:
  solid when it is on, empty when it is off. Selecting the item changes it.
  The new value is also saved in the configuration file,
  so that it is kept when the service is started again.
  - `Display`: the settings of the display.
    - `Brightness (%)` (`display.brightness`): a menu with the brightnesses from `0` to `100`,
      in steps of 5; the current one has the solid square.
      The change is immediate; it is saved as a value between `0.0` and `1.0`.
      At `0` the backlight is off, and the display is dark:
      the brightness can be raised again from the same menu, without seeing it,
      or by editing the configuration file.
    - `Colors`: a menu with `Accented`, `Background`, `Muted`, `Normal`, `Track`, and `Reset all colors`;
      the first five (`display.colors.accented`, etc.) are each a menu with the
      [140 color names of CSS3](https://www.w3.org/TR/css-color-3/#svg-color),
      ordered by hue (black, the grays, the whites, then reds, oranges, yellows, greens,
      blues, purples, and pinks), with the `gray` spelling only (e.g., `darkgray`, not `darkgrey`).
      Each name has a square filled with its color, with a black border, on the right;
      the current one has `[X]` after its name.
      A current color with no name (an HTML code, e.g., `#123456`) is shown first,
      and it cannot be selected; a name spelled with `grey`, or an HTML code
      with the color of a name (e.g., `#696969`), counts as that name (e.g., `dimgray`).
      The change is immediate.
      The last item, `Reset all colors`, asks for confirmation,
      then sets the five colors back to their defaults, leaving the other settings as they are.
    - `Orientation` (`display.orientation`): a menu with the four choices
      `0`, `90`, `180`, and `270`; the current one has the solid square.
      The change is immediate (see below).
    - `Timeout (s)` (`display.timeout`): a menu with the choices `No timeout` (`0`),
      `5`, `10`, `15`, `20`, `30`, `60`, `120`, and `300` seconds; the current one has the solid square.
      The display is turned off when no button has been pressed for that long
      (counting from the start of the service, at first), and not while the host shuts down.
      A button press then only turns the display on again: the next one does what it does.
      While the display is off, nothing is drawn, but MOC is still followed and the state saved.
      The change is immediate.
    - `UI elements`: what is shown in playback mode.
      - `Right timer value` (`display.ui_elements.right_timer_value`): a menu with the choices
        `End time` (`end_time`) and `Remaining time` (`remaining_time`);
        the current one has the solid square.
      - `Show playlist bar` (`display.ui_elements.show_playlist_bar`):
        whether the playlist bar is shown, if the side icons are.
      - `Show progress bar` (`display.ui_elements.show_progress_bar`):
        whether the progress bar of the track is shown.
      - `Show side icons` (`display.ui_elements.show_side_icons`):
        whether the icons of the buttons are shown,
        with the playlist and volume bars next to them.
      - `Show timers` (`display.ui_elements.show_timers`):
        whether the times of the track and the icon of the state of the playback are shown.
      - `Show volume bar` (`display.ui_elements.show_volume_bar`):
        whether the volume bar is shown, if the side icons are.
  - `Playback`: the amount of each seek, the default volume, and the amount of each volume change.
    The steps take effect immediately;
    the default volume, the next time the service starts and uses it.
    - `Seek step (s)` (`playback.seek_step`): a menu with the choices
      `1`, `2`, `5`, `10`, `30`, and `60` seconds.
    - `Volume default (%)` (`playback.volume_default`): a menu with the volumes from `0` to `100`,
      in steps of 5; the current one has the solid square.
    - `Volume step (%)` (`playback.volume_step`): a menu with the choices
      `1`, `2`, `4`, `5`, and `10`.
  - `Run`: the music root directory, what is done to MOC on exit,
    how long the main loop waits before each refresh, and when the state is saved.
    - `Library directory` (`library.directory_path`): choose the music root directory
      among the directories of the host.
      A menu is shown for the current music root directory, with `Use this folder` followed by
      its subdirectories (or by `(no folders)`, if it has none); the hidden ones are not listed.
      Select a subdirectory to open it, or go back one level to go up to the parent directory,
      up to the root of the host (`/`), and then back to the `Run` menu.
      `Use this folder` makes the directory being shown the music root directory,
      without asking for confirmation: the `Library` menu shows it at once,
      what is being played is left as it is, and the `Run` menu is shown again.
      If the service is started with `-l / --library-directory-path`,
      that option still takes precedence the next time the service starts.
    - `MOC state on exit` (`run.moc_state_on_exit`): a menu with the four choices
      `Do nothing`, `Pause`, `Quit`, and `Stop`; the current one has the solid square.
      The choice applies when the service exits, after its state has been saved.
    - `Refresh delay (s)` (`run.refresh_delay`): a menu with the choices
      `0.25`, `0.5`, `0.75`, `1.0`, `1.5`, `2.0`, and `5.0` seconds;
      the current one has the solid square. The change is immediate.
    - `Save state`: when the state is saved to the state file; the changes are immediate.
      - `On exit` (`run.save_state.on_exit`): whether it is saved when the service exits,
        and before the host is rebooted or shut down.
      - `On refresh` (`run.save_state.on_refresh`): whether it is saved at every refresh.
        Turning it on asks for a confirmation (`Save on refresh?`, which says that enabling it
        will write to disk/card a lot and it is not recommended, followed by `Cancel` and `Confirm`),
        as the state file is then written about once a second during the playback
        (e.g., on an SD card); turning it off does not.
      - `On startup` (`run.save_state.on_startup`): whether it is saved when the service starts.
      - `On state change` (`run.save_state.on_state_change`):
        whether it is saved when the playback is paused, resumed, or stopped.
      - `On track change` (`run.save_state.on_track_change`):
        whether it is saved when the track changes.
      - `On volume change` (`run.save_state.on_volume_change`):
        whether it is saved when the volume changes.
  - `Startup`: the settings of what the service does when it starts.
    They take effect the next time the service starts.
    - `Playlist` (`startup.playlist`): a menu with the three choices
      `Open library`, `Use MOC state`, and `Use saved`; the current one has the solid square.
    - `State` (`startup.state`): a menu with the four choices
      `Pause`, `Play`, `Stop`, and `Use saved`; the current one has the solid square.
    - `Volume` (`startup.volume`): a menu with the two choices
      `Use default` and `Use saved`; the current one has the solid square.
  - `Reset all settings`: asks for confirmation, then replaces the configuration file
    with one holding all the default values, as `mocassino configuration --default` prints them;
    the defaults of the settings take effect at once, the other values the next time
    the service starts.
    All the values are reset, not only those of the `Settings` menu
    (e.g., `library.directory_path`, `system.reboot_command`, and `system.shutdown_command` too),
    except that the simulator is kept for the buttons and for the display, if it is in use.
- `System`: `Restart service`, `Reboot`, and `Shut down`.
  `Restart service` asks for confirmation before running `system.restart_service_command`,
  which restarts the service (by default, the `mocassino.service` unit of `systemd`):
  the service exits as when it is stopped, saving the state if the settings say so.
  If the command fails, the error is logged, and the player carries on.
  `Reboot` and `Shut down` ask for confirmation
  before running `system.reboot_command` and `system.shutdown_command`, respectively.
  The display is turned off before the command is run,
  and turned on again if the command fails.
  With the simulator, the command is only logged, and never run.
- `About mocassino`: show the version of the service (e.g., `mocassino 0.0.7`),
  followed by three menus about what it runs on. Their items only show information.
  - `Host`: the name (`Name`) and the IP address (`IP`) of the host;
    if the host has no IP address, `IP: not available` is shown.
  - `OS`: the release of the kernel of the host (`Kernel`), as `uname -r` prints it
    (e.g., `Kernel: 6.12.47+rpt-rpi-v8`), the type of the machine (e.g., `Machine: aarch64`),
    and the name of the system (e.g., `System: Linux`).
  - `Python`: the version of Python running the service (e.g., `Python 3.13.1`),
    followed by the packages installed in its environment, each with its version
    (e.g., `pillow 13.0.0`), in alphabetical order, ignoring the case.

To leave the top level menu and go back to the playback, press the back button
(`A`, with the default button map).
