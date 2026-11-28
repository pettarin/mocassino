"""Tests for the configuration module.

:copyright: Copyright (C) 2026 Alberto Pettarin
:license: GNU General Public License v3.0 (see the LICENSE file for details)
"""

from datetime import datetime
from pathlib import Path

import pytest
import yaml

from mocassino.configuration import (
    ButtonsConfiguration,
    ColorsConfiguration,
    Configuration,
    ConfigurationError,
    DisplayConfiguration,
    LibraryConfiguration,
    PlaybackConfiguration,
    RunConfiguration,
    SaveStateConfiguration,
    ScreenshotConfiguration,
    ScreenshotSignalsConfiguration,
    StartupConfiguration,
    SystemConfiguration,
    UiElementsConfiguration,
    load_configuration,
    replace_invalid_configuration_file,
    simulated_defaults,
    update_configuration_file,
    write_configuration_file,
)
from mocassino.defaults import DEFAULT_BUTTON_MAP


@pytest.fixture(autouse=True)
def home(tmp_path, monkeypatch):
    """Point the home directory to a temporary one, so the user's files are never read."""
    monkeypatch.setenv("HOME", str(tmp_path))
    return tmp_path


def write_yaml(directory: Path, content: str) -> Path:
    """Write a YAML configuration file and return its path."""
    path = directory / "custom.yaml"
    path.write_text(content, encoding="utf-8")
    return path


class TestConfiguration:
    """Tests for the Configuration class"""

    def test_defaults(self, home):
        configuration = Configuration()
        assert configuration.buttons == ButtonsConfiguration(
            long_press_time=0.6, origin="pirateaudio", repeat_hold_time=0.3
        )
        assert configuration.display == DisplayConfiguration(
            font_file_path=None,
            orientation=0,
            target="pirateaudio",
        )
        assert configuration.display.ui_elements == UiElementsConfiguration(
            right_timer_value="end_time",
            show_playlist_bar=True,
            show_progress_bar=True,
            show_side_icons=True,
            show_timers=True,
            show_volume_bar=True,
        )
        assert configuration.library == LibraryConfiguration(directory_path=home)
        assert configuration.playback == PlaybackConfiguration(
            seek_step=10, volume_default=50, volume_step=5
        )
        assert configuration.run == RunConfiguration(
            moc_state_on_exit="do_nothing",
            mode="background",
            refresh_delay=0.5,
            save_state=SaveStateConfiguration(
                on_exit=True,
                on_refresh=False,
                on_startup=True,
                on_state_change=True,
                on_track_change=True,
                on_volume_change=True,
            ),
        )
        assert configuration.screenshot == ScreenshotConfiguration(
            minimum_delay=1.0,
            on_main_loop=False,
            on_signal=True,
            output_directory_path=home / ".screenshots",
            signals=ScreenshotSignalsConfiguration(single="USR1", start="TTIN", stop="TTOU"),
        )
        assert configuration.startup == StartupConfiguration(
            playlist="use_saved", state="use_saved", volume="use_saved"
        )
        assert configuration.system == SystemConfiguration(
            mocp_file_path="mocp",
            reboot_command=("sudo", "systemctl", "reboot"),
            restart_service_command=("sudo", "systemctl", "restart", "mocassino.service"),
            shutdown_command=("sudo", "shutdown", "-h", "now"),
        )

    def test_to_dict(self, home):
        assert Configuration().to_dict() == {
            "buttons": {
                "button_map": DEFAULT_BUTTON_MAP,
                "long_press_time": 0.6,
                "origin": "pirateaudio",
                "repeat_hold_time": 0.3,
            },
            "display": {
                "brightness": 1.0,
                "colors": {
                    "accented": "limegreen",
                    "background": "black",
                    "muted": "silver",
                    "normal": "white",
                    "track": "dimgray",
                },
                "font_file_path": None,
                "orientation": 0,
                "target": "pirateaudio",
                "timeout": 60,
                "ui_elements": {
                    "right_timer_value": "end_time",
                    "show_playlist_bar": True,
                    "show_progress_bar": True,
                    "show_side_icons": True,
                    "show_timers": True,
                    "show_volume_bar": True,
                },
            },
            "library": {"directory_path": str(home)},
            "playback": {"seek_step": 10, "volume_default": 50, "volume_step": 5},
            "run": {
                "moc_state_on_exit": "do_nothing",
                "mode": "background",
                "refresh_delay": 0.5,
                "save_state": {
                    "on_exit": True,
                    "on_refresh": False,
                    "on_startup": True,
                    "on_state_change": True,
                    "on_track_change": True,
                    "on_volume_change": True,
                },
            },
            "screenshot": {
                "minimum_delay": 1.0,
                "on_main_loop": False,
                "on_signal": True,
                "output_directory_path": str(home / ".screenshots"),
                "signals": {"single": "USR1", "start": "TTIN", "stop": "TTOU"},
            },
            "startup": {
                "playlist": "use_saved",
                "state": "use_saved",
                "volume": "use_saved",
            },
            "system": {
                "mocp_file_path": "mocp",
                "reboot_command": ["sudo", "systemctl", "reboot"],
                "restart_service_command": ["sudo", "systemctl", "restart", "mocassino.service"],
                "shutdown_command": ["sudo", "shutdown", "-h", "now"],
            },
        }

    def test_to_dict_with_font_file_path(self):
        configuration = Configuration(
            display=DisplayConfiguration(font_file_path=Path("/fonts/a.ttf"))
        )
        assert configuration.to_dict()["display"]["font_file_path"] == "/fonts/a.ttf"


class TestLoadConfiguration:
    """Tests for the load_configuration function"""

    def test_button_map(self, tmp_path):
        path = write_yaml(
            tmp_path,
            "buttons:\n  button_map:\n    playback:\n      B: previous\n      B_long: null\n",
        )
        button_map = load_configuration(path).buttons.button_map
        assert button_map["menu"] == DEFAULT_BUTTON_MAP["menu"]
        assert button_map["playback"] == {
            "A": "play_pause",
            "A_long": "open_menu",
            "B": "previous",
            "X": "volume_up",
            "X_hold": "seek_forward",
            "Y": "volume_down",
            "Y_hold": "seek_backward",
        }

    def test_default_file_is_read(self, home):
        directory = home / ".config" / "mocassino"
        directory.mkdir(parents=True)
        (directory / "configuration.yaml").write_text(
            "playback:\n  volume_default: 30\n",
            encoding="utf-8",
        )
        assert load_configuration().playback.volume_default == 30

    def test_empty_file(self, tmp_path):
        assert load_configuration(write_yaml(tmp_path, "")) == Configuration()

    def test_empty_section(self, tmp_path):
        assert (
            load_configuration(write_yaml(tmp_path, "buttons:\nplayback: {}\n")) == Configuration()
        )

    def test_explicit_file(self, tmp_path):
        path = write_yaml(
            tmp_path,
            "buttons:\n"
            "  long_press_time: 2\n"
            "  origin: none\n"
            "  repeat_hold_time: 0.5\n"
            "display:\n"
            "  brightness: 0.5\n"
            "  font_file_path: ~/font.ttf\n"
            "  target: simulator\n"
            "  ui_elements:\n"
            "    show_side_icons: false\n"
            "library:\n"
            "  directory_path: /srv/music\n"
            "playback:\n"
            "  seek_step: 30\n"
            "  volume_default: 70\n"
            "  volume_step: 10\n"
            "run:\n"
            "  moc_state_on_exit: quit\n"
            "  mode: foreground\n"
            "  refresh_delay: 0.25\n"
            "  save_state:\n"
            "    on_refresh: true\n"
            "screenshot:\n"
            "  minimum_delay: 5\n"
            "  on_main_loop: true\n"
            "  on_signal: false\n"
            "  output_directory_path: ~/shots\n"
            "  signals:\n"
            "    single: USR2\n"
            "startup:\n"
            "  volume: use_default\n"
            "system:\n"
            "  mocp_file_path: /usr/bin/mocp\n"
            "  shutdown_command: [systemctl, poweroff]\n",
        )
        assert load_configuration(path) == Configuration(
            buttons=ButtonsConfiguration(long_press_time=2.0, origin="none", repeat_hold_time=0.5),
            display=DisplayConfiguration(
                brightness=0.5,
                font_file_path=tmp_path / "font.ttf",
                target="simulator",
                ui_elements=UiElementsConfiguration(show_side_icons=False),
            ),
            library=LibraryConfiguration(directory_path=Path("/srv/music")),
            playback=PlaybackConfiguration(seek_step=30, volume_default=70, volume_step=10),
            run=RunConfiguration(
                moc_state_on_exit="quit",
                mode="foreground",
                refresh_delay=0.25,
                save_state=SaveStateConfiguration(on_refresh=True),
            ),
            screenshot=ScreenshotConfiguration(
                minimum_delay=5.0,
                on_main_loop=True,
                on_signal=False,
                output_directory_path=tmp_path / "shots",
                signals=ScreenshotSignalsConfiguration(single="USR2"),
            ),
            startup=StartupConfiguration(volume="use_default"),
            system=SystemConfiguration(
                mocp_file_path="/usr/bin/mocp",
                shutdown_command=("systemctl", "poweroff"),
            ),
        )

    def test_explicit_file_missing(self, tmp_path):
        with pytest.raises(ConfigurationError, match="Cannot read configuration file"):
            load_configuration(tmp_path / "missing.yaml")

    @pytest.mark.parametrize(
        ("section", "key", "value"),
        [
            ("buttons", "button_map", "A"),
            ("buttons", "button_map", {"menu": {"A": "rewind"}}),
            ("buttons", "long_press_time", 0),
            ("buttons", "long_press_time", "long"),
            ("buttons", "long_press_time", True),
            ("buttons", "origin", "keyboard"),
            ("buttons", "origin", 5),
            ("buttons", "repeat_hold_time", 0),
            ("buttons", "repeat_hold_time", "fast"),
            ("display", "brightness", -0.1),
            ("display", "brightness", 1.1),
            ("display", "brightness", 2),
            ("display", "brightness", "bright"),
            ("display", "brightness", True),
            ("display", "font_file_path", 5),
            ("display", "orientation", 45),
            ("display", "orientation", 360),
            ("display", "orientation", -90),
            ("display", "orientation", "90"),
            ("display", "orientation", True),
            ("display", "target", "hdmi"),
            ("display", "timeout", 7),
            ("display", "timeout", -5),
            ("display", "timeout", "60"),
            ("display", "timeout", 60.0),
            ("display", "timeout", True),
            ("library", "directory_path", 5),
            ("playback", "volume_default", -1),
            ("playback", "volume_default", 101),
            ("playback", "volume_default", 50.5),
            ("playback", "volume_default", True),
            ("playback", "seek_step", 0),
            ("playback", "seek_step", "far"),
            ("playback", "volume_step", 0),
            ("playback", "volume_step", 101),
            ("run", "mode", "window"),
            ("run", "mode", "Foreground"),
            ("run", "mode", True),
            ("run", "moc_state_on_exit", "exit"),
            ("run", "moc_state_on_exit", "Do nothing"),
            ("run", "moc_state_on_exit", True),
            ("run", "refresh_delay", 0),
            ("run", "refresh_delay", -0.5),
            ("run", "refresh_delay", 0.1),
            ("run", "refresh_delay", 3),
            ("run", "refresh_delay", "0.5"),
            ("screenshot", "minimum_delay", -1),
            ("screenshot", "minimum_delay", "1"),
            ("screenshot", "minimum_delay", True),
            ("screenshot", "on_main_loop", "yes"),
            ("screenshot", "on_main_loop", 1),
            ("screenshot", "on_signal", "no"),
            ("screenshot", "on_signal", 0),
            ("screenshot", "output_directory_path", 5),
            ("startup", "playlist", "shuffle"),
            ("startup", "playlist", "saved"),
            ("startup", "playlist", "Use saved"),
            ("startup", "playlist", 5),
            ("startup", "state", "paused"),
            ("startup", "state", "use saved"),
            ("startup", "state", True),
            ("startup", "volume", "use_fallback"),
            ("startup", "volume", "Use saved"),
            ("startup", "volume", True),
            ("system", "mocp_file_path", ["mocp"]),
            ("system", "reboot_command", 5),
            ("system", "restart_service_command", 5),
            ("system", "shutdown_command", "'unbalanced"),
            ("system", "shutdown_command", ""),
            ("system", "shutdown_command", ["shutdown", 0]),
            ("system", "shutdown_command", 5),
        ],
    )
    def test_invalid_value(self, section, key, value):
        with pytest.raises(ConfigurationError, match=f"Invalid value for '{section}.{key}'"):
            load_configuration(overrides={section: {key: value}})

    @pytest.mark.parametrize("timeout", [0, 5, 10, 15, 20, 30, 60, 120, 300])
    def test_display_timeouts(self, timeout):
        configuration = load_configuration(overrides={"display": {"timeout": timeout}})
        assert configuration.display.timeout == timeout

    @pytest.mark.parametrize("origin", ["gpio", "none", "pirateaudio", "simulator"])
    def test_buttons_origins(self, origin):
        configuration = load_configuration(overrides={"buttons": {"origin": origin}})
        assert configuration.buttons.origin == origin

    @pytest.mark.parametrize("refresh_delay", [0.25, 0.5, 0.75, 1, 1.0, 1.5, 2, 5.0])
    def test_refresh_delays(self, tmp_path, refresh_delay):
        path = write_yaml(tmp_path, f"run:\n  refresh_delay: {refresh_delay}\n")
        assert load_configuration(path).run.refresh_delay == refresh_delay

    @pytest.mark.parametrize("target", ["none", "pirateaudio", "simulator", "st7789"])
    def test_display_targets(self, target):
        configuration = load_configuration(overrides={"display": {"target": target}})
        assert configuration.display.target == target

    def test_save_state(self, tmp_path):
        path = write_yaml(
            tmp_path, "run:\n  save_state:\n    on_exit: false\n    on_refresh: true\n"
        )
        assert load_configuration(path).run.save_state == SaveStateConfiguration(
            on_exit=False, on_refresh=True
        )

    def test_save_state_partial_or_empty(self, tmp_path):
        path = write_yaml(tmp_path, "run:\n  save_state:\n    on_exit:\n")
        assert load_configuration(path).run.save_state == SaveStateConfiguration()
        path = write_yaml(tmp_path, "run:\n  save_state:\n")
        assert load_configuration(path).run.save_state == SaveStateConfiguration()

    def test_save_state_not_a_mapping(self):
        with pytest.raises(ConfigurationError, match="Invalid value for 'run.save_state'"):
            load_configuration(overrides={"run": {"save_state": True}})

    @pytest.mark.parametrize(
        "key",
        [
            "on_exit",
            "on_refresh",
            "on_startup",
            "on_state_change",
            "on_track_change",
            "on_volume_change",
        ],
    )
    def test_save_state_not_valid(self, key):
        with pytest.raises(
            ConfigurationError, match=f"Invalid value for 'run.save_state.{key}': 'no'"
        ):
            load_configuration(overrides={"run": {"save_state": {key: "no"}}})

    def test_save_state_unknown(self):
        with pytest.raises(
            ConfigurationError, match="Unknown configuration keys: run.save_state.on_pause"
        ):
            load_configuration(overrides={"run": {"save_state": {"on_pause": True}}})

    @pytest.mark.parametrize(
        ("content", "key"),
        [
            ("save_state:\n  on_exit: false\n", "save_state"),
            ("system:\n  moc_state_on_exit: quit\n", "system.moc_state_on_exit"),
        ],
    )
    def test_save_state_and_moc_state_on_exit_old_keys_are_unknown(self, tmp_path, content, key):
        path = write_yaml(tmp_path, content)
        with pytest.raises(ConfigurationError, match=f"Unknown configuration keys: {key}$"):
            load_configuration(path)

    @pytest.mark.parametrize(
        ("single", "start", "stop"),
        [("USR2", "USR1", "TTIN"), ("TTOU", "USR2", "USR1"), ("TTIN", "TTOU", "USR2")],
    )
    def test_screenshot_signals(self, tmp_path, single, start, stop):
        path = write_yaml(
            tmp_path,
            f"screenshot:\n  signals:\n    single: {single}\n    start: {start}\n"
            f"    stop: {stop}\n",
        )
        assert load_configuration(path).screenshot.signals == ScreenshotSignalsConfiguration(
            single=single, start=start, stop=stop
        )

    @pytest.mark.parametrize("delay", [0, 0.25, 1, 5, 3600])
    def test_screenshot_minimum_delays(self, tmp_path, delay):
        path = write_yaml(tmp_path, f"screenshot:\n  minimum_delay: {delay}\n")
        assert load_configuration(path).screenshot.minimum_delay == delay

    def test_screenshot_signals_one_only(self, tmp_path):
        path = write_yaml(tmp_path, "screenshot:\n  signals:\n    single: USR2\n")
        assert load_configuration(path).screenshot.signals == ScreenshotSignalsConfiguration(
            single="USR2", start="TTIN", stop="TTOU"
        )

    @pytest.mark.parametrize(
        "signals",
        [
            {"single": "TTIN"},
            {"single": "TTOU"},
            {"start": "USR1"},
            {"start": "USR2", "stop": "USR2"},
            {"single": "USR2", "start": "USR2", "stop": "USR2"},
        ],
    )
    def test_screenshot_signals_not_different(self, signals):
        with pytest.raises(
            ConfigurationError,
            match=r"Invalid value for 'screenshot.signals': .* \(the signals must all differ\)",
        ):
            load_configuration(overrides={"screenshot": {"signals": signals}})

    def test_screenshot_signals_partial_or_empty(self, tmp_path):
        path = write_yaml(tmp_path, "screenshot:\n  signals:\n    single:\n")
        assert load_configuration(path).screenshot.signals == ScreenshotSignalsConfiguration()
        path = write_yaml(tmp_path, "screenshot:\n  signals:\n")
        assert load_configuration(path).screenshot.signals == ScreenshotSignalsConfiguration()

    def test_screenshot_signals_not_a_mapping(self):
        with pytest.raises(ConfigurationError, match="Invalid value for 'screenshot.signals'"):
            load_configuration(overrides={"screenshot": {"signals": "USR1"}})

    @pytest.mark.parametrize("key", ["single", "start", "stop"])
    @pytest.mark.parametrize("value", ["HUP", "INT", "KILL", "SIGUSR1", "TERM", "usr1", 10])
    def test_screenshot_signals_not_valid(self, key, value):
        with pytest.raises(
            ConfigurationError, match=f"Invalid value for 'screenshot.signals.{key}': {value!r}"
        ):
            load_configuration(overrides={"screenshot": {"signals": {key: value}}})

    def test_screenshot_signals_unknown(self):
        with pytest.raises(
            ConfigurationError, match="Unknown configuration keys: screenshot.signals.double"
        ):
            load_configuration(overrides={"screenshot": {"signals": {"double": "USR2"}}})

    def test_screenshot_signal_single_old_key_is_unknown(self, tmp_path):
        path = write_yaml(tmp_path, "screenshot:\n  signal_single: USR1\n")
        with pytest.raises(
            ConfigurationError, match="Unknown configuration keys: screenshot.signal_single"
        ):
            load_configuration(path)

    @pytest.mark.parametrize("playlist", ["open_library", "use_moc_state", "use_saved"])
    def test_startup_playlists(self, tmp_path, playlist):
        path = write_yaml(tmp_path, f"startup:\n  playlist: {playlist}\n")
        assert load_configuration(path).startup.playlist == playlist

    @pytest.mark.parametrize("state", ["pause", "play", "stop", "use_saved"])
    def test_startup_states(self, tmp_path, state):
        path = write_yaml(tmp_path, f"startup:\n  state: {state}\n")
        assert load_configuration(path).startup.state == state

    @pytest.mark.parametrize("volume", ["use_default", "use_saved"])
    def test_startup_volumes(self, tmp_path, volume):
        path = write_yaml(tmp_path, f"startup:\n  volume: {volume}\n")
        assert load_configuration(path).startup.volume == volume

    def test_startup_use_saved_volume_is_no_longer_a_key(self, tmp_path):
        path = write_yaml(tmp_path, "startup:\n  use_saved_volume: true\n")
        with pytest.raises(ConfigurationError, match="startup.use_saved_volume"):
            load_configuration(path)

    @pytest.mark.parametrize("orientation", [0, 90, 180, 270])
    def test_display_orientations(self, tmp_path, orientation):
        path = write_yaml(tmp_path, f"display:\n  orientation: {orientation}\n")
        assert load_configuration(path).display.orientation == orientation

    def test_ui_elements(self, tmp_path):
        path = write_yaml(
            tmp_path,
            "display:\n  ui_elements:\n    right_timer_value: remaining_time\n"
            "    show_progress_bar: false\n    show_timers: false\n",
        )
        assert load_configuration(path).display.ui_elements == UiElementsConfiguration(
            right_timer_value="remaining_time", show_progress_bar=False, show_timers=False
        )

    def test_ui_elements_partial_or_empty(self, tmp_path):
        path = write_yaml(tmp_path, "display:\n  ui_elements:\n    show_side_icons:\n")
        assert load_configuration(path).display.ui_elements == UiElementsConfiguration()
        path = write_yaml(tmp_path, "display:\n  ui_elements:\n")
        assert load_configuration(path).display.ui_elements == UiElementsConfiguration()

    @pytest.mark.parametrize(
        ("key", "value"),
        [
            ("right_timer_value", "elapsed_time"),
            ("right_timer_value", 1),
            ("show_playlist_bar", "no"),
            ("show_progress_bar", "yes"),
            ("show_side_icons", 1),
            ("show_timers", "off"),
            ("show_volume_bar", 0),
        ],
    )
    def test_ui_elements_not_valid(self, key, value):
        with pytest.raises(
            ConfigurationError, match=f"Invalid value for 'display.ui_elements.{key}': {value!r}"
        ):
            load_configuration(overrides={"display": {"ui_elements": {key: value}}})

    def test_ui_elements_unknown(self):
        with pytest.raises(
            ConfigurationError, match="Unknown configuration keys: display.ui_elements.show_clock"
        ):
            load_configuration(overrides={"display": {"ui_elements": {"show_clock": True}}})

    def test_ui_elements_not_a_mapping(self):
        with pytest.raises(ConfigurationError, match="Invalid value for 'display.ui_elements'"):
            load_configuration(overrides={"display": {"ui_elements": True}})

    def test_display_tick_is_unknown(self, tmp_path):
        path = write_yaml(tmp_path, "display:\n  tick: 0.5\n")
        with pytest.raises(ConfigurationError, match="Unknown configuration keys: display.tick"):
            load_configuration(path)

    @pytest.mark.parametrize(
        "key",
        [
            "right_timer_value",
            "show_playlist_bar",
            "show_progress_bar",
            "show_side_icons",
            "show_timers",
            "show_volume_bar",
        ],
    )
    def test_ui_elements_old_keys_are_unknown(self, tmp_path, key):
        path = write_yaml(tmp_path, f"display:\n  {key}: false\n")
        with pytest.raises(ConfigurationError, match=f"Unknown configuration keys: display.{key}"):
            load_configuration(path)

    def test_invalid_yaml(self, tmp_path):
        with pytest.raises(ConfigurationError, match="is not valid YAML"):
            load_configuration(write_yaml(tmp_path, "library: [unclosed\n"))

    def test_no_file(self):
        assert load_configuration() == Configuration()

    def test_none_values_are_ignored(self, tmp_path):
        path = write_yaml(
            tmp_path,
            "display:\n  font_file_path: null\nplayback:\n  volume_default: 30\n",
        )
        overrides = {"run": {"refresh_delay": None}, "playback": {"volume_default": None}}
        assert load_configuration(path, overrides) == Configuration(
            playback=PlaybackConfiguration(volume_default=30),
        )

    def test_not_a_mapping(self, tmp_path):
        with pytest.raises(ConfigurationError, match="must contain a mapping"):
            load_configuration(write_yaml(tmp_path, "- a\n- b\n"))

    def test_overrides_are_merged_per_section(self, tmp_path):
        path = write_yaml(
            tmp_path,
            "buttons:\n  long_press_time: 2\nplayback:\n  seek_step: 30\n  volume_step: 3\n",
        )
        overrides = {
            "library": {"directory_path": Path("/other")},
            "playback": {"seek_step": 40},
        }
        assert load_configuration(path, overrides) == Configuration(
            buttons=ButtonsConfiguration(long_press_time=2.0),
            library=LibraryConfiguration(directory_path=Path("/other")),
            playback=PlaybackConfiguration(seek_step=40, volume_step=3),
        )

    def test_colors(self, tmp_path):
        path = write_yaml(
            tmp_path,
            "display:\n"
            "  colors:\n"
            "    accented: '#00F'\n"
            "    background: '#FFFFFF'\n"
            "    muted: DarkGray\n"
            "    normal: black\n"
            "    track: silver\n",
        )
        assert load_configuration(path).display.colors == ColorsConfiguration(
            accented="#00F",
            background="#FFFFFF",
            muted="DarkGray",
            normal="black",
            track="silver",
        )

    def test_colors_partial(self, tmp_path):
        path = write_yaml(tmp_path, "display:\n  colors:\n    accented: orange\n    muted:\n")
        assert load_configuration(path).display.colors == ColorsConfiguration(accented="orange")

    def test_colors_empty(self, tmp_path):
        path = write_yaml(tmp_path, "display:\n  colors:\n")
        assert load_configuration(path).display.colors == ColorsConfiguration()

    def test_colors_are_written_back(self, tmp_path):
        configuration = Configuration(
            display=DisplayConfiguration(colors=ColorsConfiguration(track="#333"))
        )
        path = write_yaml(tmp_path, yaml.safe_dump(configuration.to_dict()))
        assert "track: '#333'" in path.read_text(encoding="utf-8")
        assert load_configuration(path) == configuration

    @pytest.mark.parametrize(
        ("role", "spec"),
        [("accented", "blurple"), ("background", "#12345"), ("track", 5), ("muted", True)],
    )
    def test_colors_not_valid(self, tmp_path, role, spec):
        path = write_yaml(tmp_path, yaml.safe_dump({"display": {"colors": {role: spec}}}))
        with pytest.raises(
            ConfigurationError,
            match=f"Invalid value for 'display.colors.{role}': {spec!r}",
        ):
            load_configuration(path)

    def test_colors_unknown(self, tmp_path):
        path = write_yaml(tmp_path, "display:\n  colors:\n    shadow: gray\n    glow: red\n")
        with pytest.raises(
            ConfigurationError,
            match="Unknown configuration keys: display.colors.glow, display.colors.shadow",
        ):
            load_configuration(path)

    def test_colors_not_a_mapping(self, tmp_path):
        path = write_yaml(tmp_path, "display:\n  colors: red\n")
        with pytest.raises(
            ConfigurationError,
            match="Invalid value for 'display.colors': 'red' \\(expected a mapping\\)",
        ):
            load_configuration(path)

    def test_partial_section(self, tmp_path):
        path = write_yaml(tmp_path, "playback:\n  volume_default: 30\n")
        assert load_configuration(path) == Configuration(
            playback=PlaybackConfiguration(volume_default=30)
        )

    def test_section_not_a_mapping(self, tmp_path):
        with pytest.raises(ConfigurationError, match="Section 'buttons' must be a mapping"):
            load_configuration(write_yaml(tmp_path, "buttons: gpio\n"))

    def test_restart_service_command_as_string(self):
        overrides = {"system": {"restart_service_command": "systemctl restart 'player.service'"}}
        configuration = load_configuration(overrides=overrides)
        assert configuration.system.restart_service_command == (
            "systemctl",
            "restart",
            "player.service",
        )

    def test_shutdown_command_as_string(self):
        overrides = {"system": {"shutdown_command": "sudo shutdown -h 'now'"}}
        configuration = load_configuration(overrides=overrides)
        assert configuration.system.shutdown_command == ("sudo", "shutdown", "-h", "now")

    def test_unknown_keys(self, tmp_path):
        path = write_yaml(tmp_path, "buttons:\n  zoom: 2\ncolour: red\nextras:\n  a: 1\n")
        with pytest.raises(
            ConfigurationError,
            match="Unknown configuration keys: buttons.zoom, colour, extras",
        ):
            load_configuration(path)


class TestReplaceInvalidConfigurationFile:
    """Tests for the replace_invalid_configuration_file function"""

    NOW = datetime(2026, 11, 19, 15, 30, 5)

    def test_backup_and_defaults(self, tmp_path):
        path = write_yaml(tmp_path, "display: [unclosed\n")
        backup = replace_invalid_configuration_file(path, Configuration(), self.NOW)
        assert backup == tmp_path / "custom.yaml.20261119153005.bak"
        assert backup.read_text(encoding="utf-8") == "display: [unclosed\n"
        assert load_configuration(path) == Configuration()

    def test_older_backups_are_kept(self, tmp_path):
        path = write_yaml(tmp_path, "first: 1\n")
        first = replace_invalid_configuration_file(path, Configuration(), self.NOW)
        path.write_text("second: 2\n", encoding="utf-8")
        second = replace_invalid_configuration_file(path, Configuration(), self.NOW)
        path.write_text("third: 3\n", encoding="utf-8")
        third = replace_invalid_configuration_file(path, Configuration(), self.NOW)
        assert [first.name, second.name, third.name] == [
            "custom.yaml.20261119153005.bak",
            "custom.yaml.20261119153005-1.bak",
            "custom.yaml.20261119153005-2.bak",
        ]
        assert [backup.read_text(encoding="utf-8") for backup in (first, second, third)] == [
            "first: 1\n",
            "second: 2\n",
            "third: 3\n",
        ]

    def test_current_time(self, tmp_path):
        path = write_yaml(tmp_path, "first: 1\n")
        before = datetime.now().strftime("%Y%m%d%H%M%S")
        backup = replace_invalid_configuration_file(path, Configuration())
        after = datetime.now().strftime("%Y%m%d%H%M%S")
        stamp = backup.name.removeprefix("custom.yaml.").removesuffix(".bak")
        assert before <= stamp <= after

    def test_default_file(self, home):
        path = home / ".config" / "mocassino" / "configuration.yaml"
        path.parent.mkdir(parents=True)
        path.write_text("first: 1\n", encoding="utf-8")
        defaults = Configuration(display=DisplayConfiguration(target="simulator"))
        backup = replace_invalid_configuration_file(None, defaults, self.NOW)
        assert backup == path.parent / "configuration.yaml.20261119153005.bak"
        assert load_configuration() == defaults

    def test_file_cannot_be_moved(self, tmp_path):
        with pytest.raises(ConfigurationError, match="Cannot move configuration file"):
            replace_invalid_configuration_file(tmp_path / "missing.yaml", Configuration())


class TestSimulatedDefaults:
    """Tests for the simulated_defaults function"""

    @pytest.mark.parametrize(
        ("buttons", "display", "origin", "target"),
        [
            (False, False, "pirateaudio", "pirateaudio"),
            (True, False, "simulator", "pirateaudio"),
            (False, True, "pirateaudio", "simulator"),
            (True, True, "simulator", "simulator"),
        ],
    )
    def test_simulated_defaults(self, buttons, display, origin, target):
        defaults = simulated_defaults(buttons=buttons, display=display)
        assert defaults.buttons.origin == origin
        assert defaults.display.target == target
        assert defaults.library == Configuration().library


class TestUpdateConfigurationFile:
    """Tests for the update_configuration_file function"""

    def test_default_file_is_created(self, home):
        path = update_configuration_file(None, {"display": {"orientation": 90}})
        assert path == home / ".config" / "mocassino" / "configuration.yaml"
        assert path.read_text(encoding="utf-8") == "display:\n  orientation: 90\n"
        assert load_configuration().display.orientation == 90

    def test_existing_file_is_updated(self, tmp_path):
        path = write_yaml(
            tmp_path,
            "# my settings\n"
            "playback:\n"
            "  volume_step: 3\n"
            "display:\n"
            "  timeout: 30\n"
            "  orientation: 0\n"
            "library:\n"
            "  directory_path: /srv/musica/Andrè\n",
        )
        assert update_configuration_file(path, {"display": {"orientation": 90}}) == path
        assert path.read_text(encoding="utf-8") == (
            "playback:\n"
            "  volume_step: 3\n"
            "display:\n"
            "  timeout: 30\n"
            "  orientation: 90\n"
            "library:\n"
            "  directory_path: /srv/musica/Andrè\n"
        )
        assert list(tmp_path.iterdir()) == [path]

    def test_file_cannot_be_written(self, tmp_path):
        blocker = tmp_path / "blocker"
        blocker.touch()
        with pytest.raises(ConfigurationError, match="Cannot write configuration file"):
            update_configuration_file(blocker / "configuration.yaml", {"display": {}})

    def test_file_not_valid(self, tmp_path):
        path = write_yaml(tmp_path, "display: [unclosed\n")
        with pytest.raises(ConfigurationError, match="is not valid YAML"):
            update_configuration_file(path, {"display": {"orientation": 90}})
        assert path.read_text(encoding="utf-8") == "display: [unclosed\n"

    def test_section_empty_or_missing(self, tmp_path):
        path = write_yaml(tmp_path, "display:\n")
        update_configuration_file(path, {"buttons": {"origin": "none"}, "display": {"timeout": 30}})
        assert load_configuration(path) == Configuration(
            buttons=ButtonsConfiguration(origin="none"),
            display=DisplayConfiguration(timeout=30),
        )

    def test_section_not_a_mapping(self, tmp_path):
        path = write_yaml(tmp_path, "display: st7789\n")
        with pytest.raises(ConfigurationError, match="Section 'display' must be a mapping"):
            update_configuration_file(path, {"display": {"orientation": 90}})
        assert path.read_text(encoding="utf-8") == "display: st7789\n"


class TestWriteConfigurationFile:
    """Tests for the write_configuration_file function"""

    def test_default_file_is_created(self, home):
        path = write_configuration_file(None, Configuration())
        assert path == home / ".config" / "mocassino" / "configuration.yaml"
        assert load_configuration() == Configuration()

    def test_existing_file_is_replaced(self, tmp_path):
        path = write_yaml(
            tmp_path,
            "# my settings\n"
            "display:\n"
            "  orientation: 90\n"
            "library:\n"
            "  directory_path: /srv/musica/Andrè\n",
        )
        configuration = Configuration(display=DisplayConfiguration(target="simulator"))
        assert write_configuration_file(path, configuration) == path
        content = path.read_text(encoding="utf-8")
        assert "# my settings" not in content
        assert "Andrè" not in content
        assert load_configuration(path) == configuration
        assert list(tmp_path.iterdir()) == [path]

    def test_keys_are_sorted(self, tmp_path):
        path = write_configuration_file(tmp_path / "configuration.yaml", Configuration())
        lines = path.read_text(encoding="utf-8").splitlines()
        sections = [line for line in lines if not line.startswith(" ")]
        assert sections == sorted(sections)

    def test_file_cannot_be_written(self, tmp_path):
        blocker = tmp_path / "blocker"
        blocker.touch()
        with pytest.raises(ConfigurationError, match="Cannot write configuration file"):
            write_configuration_file(blocker / "configuration.yaml", Configuration())
