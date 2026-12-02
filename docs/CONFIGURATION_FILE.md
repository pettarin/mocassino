# Configuration File

## Location

The permanent settings of `mocassino` are read from a YAML file:
the one given with `-c / --configuration-file-path` option on the command line,
or, if the option is not given and the file exists,
`~/.config/mocassino/configuration.yaml`.

## Default Configuration

The default configuration can be printed with the command

```bash
mocassino configuration --default
```

which produces the following output in YAML format:

```yaml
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

Every section and every key is optional:
what is missing takes its default value.
Unknown sections, unknown keys, and invalid values
are reported as errors.

> [!NOTE]
> `mocassino run` does not stop on a file that is not valid
> (e.g., not valid YAML, or with an unknown key or an invalid value),
> to avoid an infinite crashloop.
>
> Instead, it moves the invalid file to a backup next to it,
> named after the current time, for example
> `~/.config/mocassino/configuration.yaml.20261119153005.bak`,
> and writes a new file with the default values in its place,
> logs a warning, and starts the service.


## Keys

| Key                                     | Default                                     | Meaning |
|-----------------------------------------|---------------------------------------------|---------|
| `buttons.button_map`                    | see below                                   | The action of each button, in each mode |
| `buttons.long_press_time`               | `0.6`                                       | How long a button must be held for a long press, in seconds |
| `buttons.origin`                        | `pirateaudio`                               | Where the button events come from: `pirateaudio` (or its synonym `gpio`), `none`, or `simulator` |
| `buttons.repeat_hold_time`              | `0.3`                                       | How often the hold press of a held button repeats, in seconds |
| `display.brightness`                    | `1.0`                                       | The brightness of the display, between `0.0` (backlight off) and `1.0` (full brightness); it only applies to the Pirate Audio display, not to the simulator; it can be changed from the `Settings` menu |
| `display.colors.accented`               | `limegreen`                                 | The color of what is highlighted: the progress, playlist, and volume bars, the state icon, the title of the menus, and the selected menu item (see below for the colors) |
| `display.colors.background`             | `black`                                     | The color of the background, also used for the label of the selected menu item |
| `display.colors.muted`                  | `silver`                                    | The color of the secondary text (e.g., the album and the times), of the icons of the buttons, and of the scrollbar of the menus |
| `display.colors.normal`                 | `white`                                     | The color of the main text (e.g., the title of the track, and the menu items) |
| `display.colors.track`                  | `dimgray`                                   | The color of the background of the bars, of the title of the menus, and of the scrollbar |
| `display.font_file_path`                | `null`                                      | The TrueType font; if not set, the bundled Roboto Regular |
| `display.orientation`                   | `0`                                         | By how many degrees, clockwise, what is shown on the display is rotated: `0`, `90`, `180`, or `270`; it can be changed from the `Settings` menu |
| `display.target`                        | `pirateaudio`                               | Where the screen is drawn: `pirateaudio` (or its synonym `st7789`), `none`, or `simulator` |
| `display.timeout`                       | `60`                                        | After how many seconds without a button press the display is turned off: `0` (never), `5`, `10`, `15`, `20`, `30`, `60`, `120`, or `300`; the time counts from the start of the service, or from the last button press; any button turns the display on again, without doing anything else; it can be changed from the `Settings` menu |
| `display.ui_elements.right_timer_value` | `end_time`                                  | What the timer on the right shows in playback mode: `end_time` for the time at which the track ends (its length), or `remaining_time` for the time left until then (e.g., `-3:25`); it can be changed from the `Settings` menu |
| `display.ui_elements.show_playlist_bar` | `true`                                      | Whether the playlist bar is shown in playback mode, if `display.ui_elements.show_side_icons` is `true`; it can be changed from the `Settings` menu |
| `display.ui_elements.show_progress_bar` | `true`                                      | Whether the progress bar of the track is shown in playback mode (if not, the album takes its place, right above the times); it can be changed from the `Settings` menu |
| `display.ui_elements.show_side_icons`   | `true`                                      | Whether the icons of the buttons are shown in playback mode, with the playlist and volume bars next to them; it can be changed from the `Settings` menu |
| `display.ui_elements.show_timers`       | `true`                                      | Whether the times of the track and the icon of the state of the playback are shown in playback mode (if not, the progress bar and the album move down into their row); it can be changed from the `Settings` menu |
| `display.ui_elements.show_volume_bar`   | `true`                                      | Whether the volume bar is shown in playback mode, if `display.ui_elements.show_side_icons` is `true`; it can be changed from the `Settings` menu |
| `library.directory_path`                | `~`                                         | The music root directory; by default, the home directory of the user running the service (e.g., `/home/pi`) |
| `playback.seek_step`                    | `10`                                        | The amount of each seek, in seconds; it can be changed from the `Settings` menu |
| `playback.volume_default`               | `50`                                        | The default volume, between 0 and 100: the one set when the service starts if `startup.volume` is `use_default`, or if there is no saved volume; it can be changed from the `Settings` menu |
| `playback.volume_step`                  | `5`                                         | The amount of each volume change, between 1 and 100; it can be changed from the `Settings` menu |
| `run.moc_state_on_exit`                 | `do_nothing`                                | What the service does to MOC when it exits (e.g., when it is stopped, or when the host shuts down): `do_nothing`, `pause`, `stop`, or `quit` (which shuts the MOC server down); the state is saved before, so that the playback can be resumed on the next start; it can be changed from the `Settings` menu |
| `run.mode`                              | `background`                                | Whether the service runs in `background` or in `foreground` when neither `-b` nor `-f` is given |
| `run.refresh_delay`                     | `0.5`                                       | How long, in seconds, the main loop waits for a button press, at most, before each refresh, when it reads the MOC status, saves the state if needed, and updates the screen; a button press ends the wait at once, so it is not delayed. A smaller value keeps the screen closer to MOC, at the cost of running `mocp` more often. One of `0.25`, `0.5`, `0.75`, `1.0`, `1.5`, `2.0`, and `5.0`; it can be changed from the `Settings` menu |
| `run.save_state.on_exit`                | `true`                                      | Whether the state is saved to the state file when the service exits, or before the host is rebooted or shut down from the `System` menu; it can be changed from the `Settings` menu |
| `run.save_state.on_refresh`             | `false`                                     | Whether the state is saved to the state file at every refresh (see `run.refresh_delay`), that is, as the position in the track changes; it can be changed from the `Settings` menu |
| `run.save_state.on_startup`             | `true`                                      | Whether the state is saved to the state file when the service starts, once the playlist has been set up; it can be changed from the `Settings` menu |
| `run.save_state.on_state_change`        | `true`                                      | Whether the state is saved to the state file when the playback is paused, resumed, or stopped; it can be changed from the `Settings` menu |
| `run.save_state.on_track_change`        | `true`                                      | Whether the state is saved to the state file when the track changes; it can be changed from the `Settings` menu |
| `run.save_state.on_volume_change`       | `true`                                      | Whether the state is saved to the state file when the volume changes; it can be changed from the `Settings` menu |
| `screenshot.minimum_delay`              | `1.0`                                       | How long, in seconds, the running service waits, at least, between a screenshot and the next one: `0` (no wait) or more; within it, a single screenshot asked for is saved as soon as the wait is over, and the screenshots saved at each step skip the step |
| `screenshot.on_main_loop`               | `false`                                     | Whether the service saves a screenshot at each step of its main loop from when it starts, as if it had received the `screenshot.signals.start` signal; the `screenshot.signals.stop` signal stops it, if `screenshot.on_signal` is `true` |
| `screenshot.on_signal`                  | `true`                                      | Whether the running service saves screenshots when it receives the `screenshot.signals`; if `false`, it does nothing when it receives them |
| `screenshot.output_directory_path`      | `~/.screenshots`                            | The directory where the screenshots are saved; it is created when the first screenshot is saved; with the installer script, it is `/opt/mocassino/run/.screenshots` |
| `screenshot.signals.single`             | `USR1`                                      | The signal making the running service save a single screenshot |
| `screenshot.signals.start`              | `TTIN`                                      | The signal making the running service start saving a screenshot at each step of its main loop |
| `screenshot.signals.stop`               | `TTOU`                                      | The signal making the running service stop saving a screenshot at each step of its main loop |
| `startup.playlist`                      | `use_saved`                                 | What the service does about the playlist when it starts: `open_library`, `use_moc_state`, or `use_saved` (see below); it can be changed from the `Settings` menu |
| `startup.state`                         | `use_saved`                                 | What playback state the service sets when it starts: `pause`, `play`, `stop`, or `use_saved` (see below); it can be changed from the `Settings` menu |
| `startup.volume`                        | `use_saved`                                 | What volume the service sets when it starts: `use_default` (the one in `playback.volume_default`) or `use_saved` (the one saved in the state file); it can be changed from the `Settings` menu |
| `system.mocp_file_path`                 | `mocp`                                      | The `mocp` executable |
| `system.reboot_command`                 | `sudo systemctl reboot`                     | The command rebooting the host, as a string or as a list; it is never run when the simulator is used |
| `system.restart_service_command`        | `sudo systemctl restart mocassino.service`  | The command restarting the service, as a string or as a list; it is never run when the simulator is used |
| `system.shutdown_command`               | `sudo shutdown -h now`                      | The command shutting down the host, as a string or as a list; it is never run when the simulator is used |

The command line options take precedence over the configuration file:

| Option                          | Key                      |
|---------------------------------|--------------------------|
| `--buttons-origin`              | `buttons.origin`         |
| `--display-brightness`          | `display.brightness`     |
| `--display-orientation`         | `display.orientation`    |
| `--display-target`              | `display.target`         |
| `-l / --library-directory-path` | `library.directory_path` |

A setting changed from the `Settings` menu
is saved in the configuration file in use:
the one given with `-c / --configuration-file-path`, or the default one,
which is created if it does not exist.
The other values of the file are kept, but the file is written again
as a whole and the comments in it are lost.

For the details of the state file, see
[this document](STATE_FILE.md).

### Button Map

The four buttons of the Pirate Audio hat are
`A` (top-left), `B` (bottom-left), `X` (top-right), and `Y` (bottom-right).
Each of them can be pressed shortly or held,
which gives three kinds of press, for example for the `A` button:

| Press | Key      | When the event registers                                                                                    |
|-------|----------|-------------------------------------------------------------------------------------------------------------|
| Short | `A`      | When the button is released before `buttons.long_press_time`                                                |
| Long  | `A_long` | Once, as soon as the button has been held for `buttons.long_press_time`                                     |
| Hold  | `A_hold` | Together with the long press, and then again every `buttons.repeat_hold_time`, until the button is released |

The default button map is:

| Button   | Playback mode   | Menu mode     |
|----------|-----------------|---------------|
| `A`      | `play_pause`    | `menu_back`   |
| `A_long` | `open_menu`     | `null`        |
| `B`      | `next`          | `menu_select` |
| `B_long` | `previous`      | `null`        |
| `X`      | `volume_up`     | `menu_up`     |
| `X_long` | `null`          | `menu_select` |
| `X_hold` | `seek_forward`  | `null`        |
| `Y`      | `volume_down`   | `menu_down`   |
| `Y_long` | `null`          | `menu_select` |
| `Y_hold` | `seek_backward` | `null`        |

The actions are:

| Action          | Meaning                                                             |
|-----------------|---------------------------------------------------------------------|
| `menu_back`     | Go back one level; from the top level menu, go back to the playback |
| `menu_down`     | Select the next item of the menu                                    |
| `menu_select`   | Open the selected item, or perform its command                      |
| `menu_up`       | Select the previous item of the menu                                |
| `next`          | Play the next track                                                 |
| `open_menu`     | Show the top level menu                                             |
| `play_pause`    | Toggle between playing and paused; if stopped, play the playlist    |
| `previous`      | Play the previous track                                             |
| `seek_backward` | Seek backward in the current track, by `playback.seek_step` seconds |
| `seek_forward`  | Seek forward in the current track, by `playback.seek_step` seconds  |
| `volume_down`   | Turn the volume down                                                |
| `volume_up`     | Turn the volume up                                                  |

In the configuration file, set an action to `null`
to leave the corresponding button press without action.

With the default values, holding `X` in playback mode seeks 10 seconds forward
after 0.6 seconds, and then 10 more seconds every 0.3 seconds, until `X` is released.

### Display Font

The bundled Roboto Regular covers the Cyrillic, Greek and Latin scripts,
but not Arabic, Chinese, Hebrew, Japanese, or Korean (and others).
If your music library needs the latter ones,
set `display.font_file_path` to a font that has them.

### Display Orientation

The key `display.orientation` controls the rotation of the display,
clockwise by 0, 90, 180, or 270 degrees.

The buttons follow the rotation:
for the user who looks at the display the right way up,
the button at each corner keeps doing the same thing.
For example, with rotation `180` the device is used upside down,
and its `Y` button, which is then at the top-left,
does what `A` does at rotation `0`.

In the button map as defined in the configuration file,
`A` means "the top-left button",
`B` means "the bottom-left button",
`X` means "the top-right button", and
`Y` means "the bottom-right button",
which correspond to orientation `0`.

### Display Color Values

Each of the `display.colors` is either:

- an HTML code,
- `#RGB` or `#RRGGBB` (e.g., `#00F` or `#0000FF`), or
- a [CSS color name](https://developer.mozilla.org/en-US/docs/Web/CSS/named-color)
  (e.g., `orange`, `darkgray`, or `white`; the case does not matter).

The colors not set take their defaults.
They can also be changed from the `Settings` menu,
which only lists the named colors.

In the YAML file, the HTML codes have to be quoted,
as `#` starts a YAML comment:

```yaml
display:
  colors:
    accented: "#FFB000"
    muted: gray
```

### Signal Values

Each of the `screenshot.signals` is one of `TTIN`, `TTOU`, `USR1`, or `USR2`
(the name of the signal, without the `SIG` prefix), and they must all be different.
The running service does nothing when it receives one that is not configured.

