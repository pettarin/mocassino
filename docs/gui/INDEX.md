# GUI Usage

The installation script installs `mocassino` as a `systemd` service,
which is started automatically when the device boots up
(and immediately after its installation).

The MOC server is started automatically by `mocassino`,
if it is not already running.

By default, on startup `mocassino` restores
both the playback state and volume as they were saved
the last time the service ran,
but this behavior can be changed in the `Settings > Startup` menu,
for instance always opening the music library browser,
pausing the playback, and setting a default volume level on startup.
See below for details.

## Buttons

With the default display orientation `0`,
the four buttons are located as described in the following table:

| Button Label | Location     |
|--------------|--------------|
| `A`          | Top Left     |
| `B`          | Bottom Left  |
| `X`          | Top Right    |
| `Y`          | Bottom Right |

![Mocassino with display with rotation 0 (audio jack on the left)](../../imgs/device_rotation_0.png)

When a different orientation is selected, the actions
are attached to the location of the button with respect to the display.
For instance, when orientation `180` is selected,
the following mapping takes place:

| Button Label | Location     | Acts As Button ... In Orientation `0` |
|--------------|--------------|---------------------------------------|
| `Y`          | Top Left     | `A`                                   |
| `X`          | Bottom Left  | `B`                                   |
| `B`          | Top Right    | `X`                                   |
| `A`          | Bottom Right | `Y`                                   |

![Mocassino with display with rotation 180 (audio jack on the right)](../../imgs/device_rotation_180.png)

Similarly for orientation `90`:

| Button Label | Location     | Acts As Button ... In Orientation `0` |
|--------------|--------------|---------------------------------------|
| `X`          | Top Left     | `A`                                   |
| `A`          | Bottom Left  | `B`                                   |
| `Y`          | Top Right    | `X`                                   |
| `B`          | Bottom Right | `Y`                                   |

and orientation `270`:

| Button Label | Location     | Acts As Button ... In Orientation `0` |
|--------------|--------------|---------------------------------------|
| `B`          | Top Left     | `A`                                   |
| `Y`          | Bottom Left  | `B`                                   |
| `A`          | Top Right    | `X`                                   |
| `X`          | Bottom Right | `Y`                                   |

### Playback Screen

The first time the service runs, immediately after its installation,
it shows the following "Playback Screen":

![Playback screen after setup](../../imgs/playback_screen_after_setup.png)

After selecting a directory or file to play
(see Section "Library Menu" below for the details),
the "Playback Screen" will be similar to the following:

![Playback screen after open](../../imgs/playback_screen_after_open.png)

The elements of the UI are:

- on each of the four corners of the display
  the icon of the action triggered by the corresponding button
  (short press inwards, long/hold press outwards);
- on the left side of the display, the playlist progress bar;
- on the right side of the display, the volume bar;
- in the central part of the display, top to bottom,
  the author, title, and album of the current audio file;
- on the bottom part of the display:
  - a playback progress bar of the current audio file;
  - the elapsed and total time
    (or the remaining time, depending on the current settings)
    of the current audio file;
  - a play/pause/stop icon representing the current playback state.

In the `Settings > Display > UI Elements` menu
it is possible to select what UI elements are shown or hidden.
For example, the side icons at the corners, the playlist progress bar
on the left, and the volume bar on the right can be hidden:

![Playback screen without side icons](../../imgs/playback_screen_no_side_icons.png)

> [!NOTE]
> The author, title and album cannot be hidden
> in the current implementation.

> [!NOTE]
> When the side icons are hidden, also the playlist progress bar
> and the volume bar are automatically hidden.
>
> On the other hand, the playlist progress bar and/or the volume bar
> can be hidden while the side icons are still shown.

#### Buttons

The default actions for the four buttons of the hat
while the "Playback Screen" is displayed are:

| Button Location | Short Press  | Long/Hold Press |
|-----------------|--------------|-----------------|
| Top left        | Play/pause   | Open the menu   |
| Bottom left     | Next track   | Previous track  |
| Top right       | Volume up    | Seek forward    |
| Bottom right    | Volume down  | Seek backward   |

### Menu Screen

The "Main" menu screen is as shown by the next screenshot:

![Main menu](../../imgs/main_menu.png)

Pressing the Top Left button will go back to the "Playback Screen".
In general, the Top Left button acts
as a "back one level" or "cancel" button,
no matter the nesting level of the menu currently displayed.

Pressing the Top or Bottom Right buttons will cycle through
the various menu items upwards or downwards
(with wrap-around at top and bottom),
highlighting the current item.

Menu items with a `>` on the right can be highlighted
(with Top/Bottom Right buttons, as explained in the previous paragraph)
and then selected by pressing the Bottom Left button:
the corresponding submenu or choices will be displayed.

Menu items with a square box on the right represent a boolean value
(`■` for `true`, `☐` for `false`):
highlighting it (Top/Bottom Right buttons)
and selecting it (Bottom Left button)
will toggle the corresponding boolean value.

#### Library Menu

Selecting the "Library" submenu in the "Main" menu enters
the browser of the music library directory,
showing all directories and files that are direct children
of the it:

![Library menu 1](../../imgs/library_menu_1.png)

A directory can be highlighted and selected to enter it:

![Library menu 2](../../imgs/library_menu_2.png)
![Library menu 3](../../imgs/library_menu_3.png)
![Library menu 4](../../imgs/library_menu_4.png)

Selecting the "Play this folder" item
(or a selecting a single file)
regenerates the current playlist, adding the appropriate file(s),
possibly recursively inspecting subdirectories of the selected directory,
and returns to the "Playback Screen" view, starting the playback.

The above screenshots show a music library organized
in a hierarchical tree by author (`Francesco_De_Gregori`) and album (`Titanic`).

#### Settings Menu

The `Settings` menu has the following submenus:

![Settings menu](../../imgs/settings_menu.png)

`Settings > Display` submenus:

![Settings > Display menu](../../imgs/display_menu.png)
![Settings > Display > Brightness menu](../../imgs/brightness_menu.png)
![Settings > Display > Colors menu](../../imgs/colors_menu.png)
![Settings > Display > Colors > Accented menu](../../imgs/accented_menu.png)
![Settings > Display > Colors > Background menu](../../imgs/background_menu.png)
![Settings > Display > Colors > Muted menu](../../imgs/muted_menu.png)
![Settings > Display > Colors > Normal menu](../../imgs/normal_menu.png)
![Settings > Display > Colors > Track menu](../../imgs/track_menu.png)
![Settings > Display > Colors > Reset all colors menu](../../imgs/reset_all_colors_menu_confirmation.png)
![Settings > Display > Orientation menu](../../imgs/orientation_menu.png)
![Settings > Display > Timeout menu](../../imgs/timeout_menu.png)
![Settings > Display > UI elements menu](../../imgs/ui_elements_menu.png)
![Settings > Display > UI elements > Right timer value menu](../../imgs/right_timer_value_menu.png)

Examples of different UI elements shown/hidden:

![Settings > Display > UI elements menu with all elements shown](../../imgs/ui_elements_menu_all.png)
![Settings > Display > UI elements menu with all elements shown, corresponding screen](../../imgs/ui_elements_menu_all_screen.png)

![Settings > Display > UI elements menu with no side bars shown](../../imgs/ui_elements_menu_no_side_bars.png)
![Settings > Display > UI elements menu with no side bars shown, corresponding screen](../../imgs/ui_elements_menu_no_side_bars_screen.png)

![Settings > Display > UI elements menu with no side bars nor timers shown](../../imgs/ui_elements_menu_no_side_bars_no_timers.png)
![Settings > Display > UI elements menu with no side bars nor timers shown, corresponding screen](../../imgs/ui_elements_menu_no_side_bars_no_timers_screen.png)

![Settings > Display > UI elements menu with only timers shown](../../imgs/ui_elements_menu_only_timers.png)
![Settings > Display > UI elements menu with only timers shown, corresponding screen](../../imgs/ui_elements_menu_only_timers_screen.png)

`Settings > Playback` submenus:

![Settings > Playback menu](../../imgs/playback_menu.png)
![Settings > Playback > Seek step menu](../../imgs/seek_step_menu.png)
![Settings > Playback > Volume default menu](../../imgs/volume_default_menu.png)
![Settings > Playback > Volume step menu](../../imgs/volume_step_menu.png)

`Settings > Run` submenus:

![Settings > Run menu](../../imgs/run_menu.png)
![Settings > Run > Library menu 1](../../imgs/run_library_menu_1.png)
![Settings > Run > Library menu 2](../../imgs/run_library_menu_2.png)
![Settings > Run > Library menu 3](../../imgs/run_library_menu_3.png)
![Settings > Run > MOC state on exit menu](../../imgs/moc_state_on_exit_menu.png)
![Settings > Run > Refresh delay menu](../../imgs/refresh_delay_menu.png)
![Settings > Run > Save state menu](../../imgs/save_state_menu.png)

`Settings > Startup` submenus:

![Settings > Startup menu](../../imgs/startup_menu.png)
![Settings > Startup > Playlist menu](../../imgs/startup_playlist_menu.png)
![Settings > Startup > State menu](../../imgs/startup_state_menu.png)
![Settings > Startup > Volume menu](../../imgs/startup_volume_menu.png)

`Settings > Reset all settings` submenus:

![Settings > Reset all settings menu](../../imgs/reset_all_settings_menu_confirmation.png)

#### System Menu

The `System` menu has the following submenus:

![System menu](../../imgs/system_menu.png)

Submenus:

![System > Restart service menu](../../imgs/restart_service_menu_confirmation.png)
![System > Reboot menu](../../imgs/reboot_menu_confirmation.png)
![System > Shutdown menu](../../imgs/shutdown_menu_confirmation.png)

#### About Mocassino Menu

The `About Mocassino` menu has the following items and submenus:

![About mocassino menu](../../imgs/about_mocassino_menu.png)

Submenus:

![About mocassino > Host menu](../../imgs/host_menu.png)
![About mocassino > OS menu](../../imgs/os_menu.png)
![About mocassino > Python menu](../../imgs/python_menu.png)

> [!TIP]
> The submenus in the `About Mocassino` menu are all read-only.

#### Buttons

The default actions for the four buttons of the hat
while the "Menu Screen" is displayed are:

| Button Location | Short Press    | Long/Hold Press |
|-----------------|----------------|-----------------|
| Top left        | Back one level | (None)          |
| Bottom left     | Select         | (None)          |
| Top right       | Up             | Select          |
| Bottom right    | Down           | Select          |

