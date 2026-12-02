# State File

The `mocassino` player remembers its state from one run to the next
in a YAML file, which it writes by itself:
the one given with `-s / --state-file-path`, or,
if the option is not given, `~/.config/mocassino/state.yaml`.
The file does not need to exist: it is created when the state is first saved.

```bash
mocassino --state-file-path /path/to/state.yaml run
```

The state file is a YAML file that looks as follows:

```yaml
playback:
  directory_path: /music/Artist/Album
  file_path: /music/Artist/Album/003_Track.flac
  seek: 95
  state: playing
  volume: 85
```

## Keys

| Key                       | Meaning                                                                                                               |
|---------------------------|-----------------------------------------------------------------------------------------------------------------------|
| `playback.directory_path` | The path of the directory selected in the `Library` menu for playback or, if a single file was selected, of that file |
| `playback.file_path`      | The path of the file (track) that was playing                                                                         |
| `playback.seek`           | The position in the track that was playing, in seconds                                                                |
| `playback.state`          | `playing`, `paused`, or `stopped`                                                                                     |
| `playback.volume`         | The volume, between 0 and 100                                                                                         |

When nothing is playing, the state is `stopped`,
the directory and the file are `null`, and the position is `0`.

## When The State Is Saved

When the state is saved is set in `run.save_state` in the configuration file
(see [this document](CONFIGURATION_FILE.md)),
or from the `Run` > `Save state` menu of the `Settings`:

| Key                               | Default | The state is saved                                                                               |
|-----------------------------------|---------|--------------------------------------------------------------------------------------------------|
| `run.save_state.on_exit`          | `true`  | When the service is stopped, and before the host is rebooted or shut down from the `System` menu |
| `run.save_state.on_refresh`       | `false` | At every refresh of the main loop (see `run.refresh_delay`)                                      |
| `run.save_state.on_startup`       | `true`  | When the service starts, once the playlist has been set up                                       |
| `run.save_state.on_state_change`  | `true`  | When the playback is paused, resumed, or stopped                                                 |
| `run.save_state.on_track_change`  | `true`  | When the track changes                                                                           |
| `run.save_state.on_volume_change` | `true`  | When the volume changes                                                                          |

The position in the track is saved together with the rest,
but by default its change alone does not make the state be saved,
so that the file is not written continuously (e.g., on an SD card):
set `run.save_state.on_refresh` to `true` to save it as it changes.
The file is only written when its content would change;
with all six set to `false`, it is never written.

## Startup Behavior

When the service starts:

- it restores the volume from the state file, if it has one
  and `startup.volume` is `use_saved`;
  otherwise, it applies `playback.volume_default` from the configuration file;
- it sets up the playlist as `startup.playlist` says:

  | Value           | What happens                                                            |
  |-----------------|-------------------------------------------------------------------------|
  | `open_library`  | MOC is stopped, and the `Library` menu is shown, to select what to play |
  | `use_moc_state` | MOC is left as it is: the display shows whatever it is playing          |
  | `use_saved`     | MOC is stopped, and the playback saved in the state file is resumed     |

- it sets the playback state as `startup.state` says,
  unless `startup.playlist` is `open_library`,
  in which case it has no effect:

  | Value       | With `startup.playlist: use_saved`                                                                                         | With `startup.playlist: use_moc_state`                                                          |
  |-------------|----------------------------------------------------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------------|
  | `pause`     | The saved track is resumed at the saved position, paused                                                                   | MOC is paused, if it is playing                                                                 |
  | `play`      | The saved track is resumed at the saved position, playing                                                                  | MOC is made to play: resumed if paused, started from the first track of its playlist if stopped |
  | `stop`      | The saved directory is given to MOC as its playlist, but nothing is played: play/pause then starts it from its first track | MOC is stopped                                                                                  |
  | `use_saved` | The saved track is resumed at the saved position, playing or paused as it was saved                                        | MOC is left as it is                                                                            |

