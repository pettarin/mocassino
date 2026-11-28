"""Tests for the command line interface.

:copyright: Copyright (C) 2026 Alberto Pettarin
:license: GNU General Public License v3.0 (see the LICENSE file for details)
"""

import logging
import os
import signal
import threading
from pathlib import Path

import pytest
import yaml
from click.testing import CliRunner

import mocassino
from mocassino.app import App
from mocassino.cli import (
    SERVICE_PROCESS_NAME,
    _daemonize,
    _recover_configuration_file,
    _run_with_simulator,
    _set_process_name,
    main,
)
from mocassino.configuration import (
    Configuration,
    ConfigurationError,
    ConfigurationReadError,
    load_configuration,
    simulated_defaults,
)
from mocassino.model.moc import MocError
from mocassino.simulator.tk import TkSimulator

NULL_DESCRIPTOR = 9999


@pytest.fixture(autouse=True)
def home(tmp_path, monkeypatch):
    """Point the home directory to a temporary one, so the user's files are never read."""
    monkeypatch.setenv("HOME", str(tmp_path))
    return tmp_path


@pytest.fixture
def runner():
    return CliRunner()


class TestConfigurationCommand:
    """Tests for the configuration command"""

    def test_default(self, runner, home):
        directory = home / ".config" / "mocassino"
        directory.mkdir(parents=True)
        (directory / "configuration.yaml").write_text(
            "playback:\n  volume_default: 30\n",
            encoding="utf-8",
        )
        result = runner.invoke(main, ["configuration"])
        assert yaml.safe_load(result.output)["playback"]["volume_default"] == 30
        result = runner.invoke(main, ["configuration", "--default"])
        assert result.exit_code == 0
        assert yaml.safe_load(result.output) == Configuration().to_dict()

    def test_default_ignores_a_broken_configuration_file(self, runner, tmp_path):
        path = tmp_path / "custom.yaml"
        path.write_text("zoom: 2\n", encoding="utf-8")
        result = runner.invoke(main, ["-c", str(path), "configuration", "--default"])
        assert result.exit_code == 0
        assert yaml.safe_load(result.output) == Configuration().to_dict()

    def test_default_ignores_the_other_options(self, runner):
        arguments = ["--buttons-origin", "none", "--display-target", "none", "configuration"]
        result = runner.invoke(main, [*arguments, "--default"])
        assert result.exit_code == 0
        assert yaml.safe_load(result.output) == Configuration().to_dict()

    def test_default_ignores_the_other_options_but_library_and_simulator(self, runner):
        arguments = ["--simulator", "-l", "/srv/music", "--display-target", "none", "configuration"]
        result = runner.invoke(main, [*arguments, "--default"])
        assert result.exit_code == 0
        expected = Configuration().to_dict()
        expected["buttons"]["origin"] = "simulator"
        expected["display"]["target"] = "simulator"
        expected["library"]["directory_path"] = "/srv/music"
        assert yaml.safe_load(result.output) == expected

    def test_library_directory_path_with_default(self, runner, home):
        directory = home / ".config" / "mocassino"
        directory.mkdir(parents=True)
        (directory / "configuration.yaml").write_text(
            "run:\n  refresh_delay: 0.25\n",
            encoding="utf-8",
        )
        result = runner.invoke(main, ["-l", "~/music", "configuration", "--default"])
        assert result.exit_code == 0
        expected = Configuration().to_dict()
        expected["library"]["directory_path"] = str(home / "music")
        assert yaml.safe_load(result.output) == expected

    def test_configuration_file(self, runner, tmp_path):
        path = tmp_path / "custom.yaml"
        path.write_text("playback:\n  volume_default: 30\n", encoding="utf-8")
        result = runner.invoke(main, ["--configuration-file-path", str(path), "configuration"])
        assert result.exit_code == 0
        assert yaml.safe_load(result.output)["playback"]["volume_default"] == 30

    def test_configuration_file_invalid(self, runner, tmp_path):
        path = tmp_path / "custom.yaml"
        path.write_text("zoom: 2\n", encoding="utf-8")
        result = runner.invoke(main, ["--configuration-file-path", str(path), "configuration"])
        assert result.exit_code == 1
        assert "Error: Unknown configuration keys: zoom" in result.output

    def test_defaults(self, runner):
        result = runner.invoke(main, ["configuration"])
        assert result.exit_code == 0
        assert yaml.safe_load(result.output) == Configuration().to_dict()

    @pytest.mark.parametrize(("brightness", "value"), [("0", 0.0), ("0.35", 0.35), ("1", 1.0)])
    def test_brightness(self, runner, brightness, value):
        result = runner.invoke(main, ["--display-brightness", brightness, "configuration"])
        assert result.exit_code == 0
        output = yaml.safe_load(result.output)
        assert output["display"]["brightness"] == value
        expected = Configuration().to_dict()
        expected["display"]["brightness"] = value
        assert output == expected

    @pytest.mark.parametrize("brightness", ["-0.1", "1.5", "50", "bright"])
    def test_brightness_not_valid(self, runner, brightness):
        result = runner.invoke(main, ["--display-brightness", brightness, "configuration"])
        assert result.exit_code == 2
        assert "Invalid value for '--display-brightness'" in result.output

    def test_brightness_overrides_the_configuration_file(self, runner, tmp_path):
        path = tmp_path / "custom.yaml"
        path.write_text(
            "display:\n  brightness: 0.8\nrun:\n  refresh_delay: 0.25\n", encoding="utf-8"
        )
        result = runner.invoke(main, ["-c", str(path), "configuration"])
        assert yaml.safe_load(result.output)["display"]["brightness"] == 0.8
        result = runner.invoke(
            main, ["-c", str(path), "--display-brightness", "0.2", "configuration"]
        )
        assert result.exit_code == 0
        output = yaml.safe_load(result.output)
        assert output["display"]["brightness"] == 0.2
        assert output["run"]["refresh_delay"] == 0.25

    def test_brightness_with_default(self, runner, home):
        directory = home / ".config" / "mocassino"
        directory.mkdir(parents=True)
        (directory / "configuration.yaml").write_text(
            "run:\n  refresh_delay: 0.25\n",
            encoding="utf-8",
        )
        result = runner.invoke(main, ["--display-brightness", "0.6", "configuration", "--default"])
        assert result.exit_code == 0
        output = yaml.safe_load(result.output)
        assert output["display"]["brightness"] == 0.6
        assert output["run"]["refresh_delay"] == 0.5

    def test_brightness_is_written_to_the_output_file(self, runner, tmp_path):
        path = tmp_path / "written.yaml"
        arguments = ["--simulator", "--display-brightness", "0.7", "configuration", "-o", str(path)]
        result = runner.invoke(main, arguments)
        assert result.exit_code == 0
        written = load_configuration(path)
        assert written.display.brightness == 0.7
        assert written.display.target == "simulator"

    def test_brightness_and_orientation(self, runner):
        arguments = ["--display-brightness", "0.5", "--display-orientation", "90", "configuration"]
        result = runner.invoke(main, arguments)
        assert result.exit_code == 0
        output = yaml.safe_load(result.output)
        assert (output["display"]["brightness"], output["display"]["orientation"]) == (0.5, 90)

    @pytest.mark.parametrize("orientation", ["0", "90", "180", "270"])
    def test_orientation(self, runner, orientation):
        result = runner.invoke(main, ["--display-orientation", orientation, "configuration"])
        assert result.exit_code == 0
        output = yaml.safe_load(result.output)
        assert output["display"]["orientation"] == int(orientation)
        expected = Configuration().to_dict()
        expected["display"]["orientation"] = int(orientation)
        assert output == expected

    @pytest.mark.parametrize("orientation", ["45", "360", "-90", "up"])
    def test_orientation_not_valid(self, runner, orientation):
        result = runner.invoke(main, ["--display-orientation", orientation, "configuration"])
        assert result.exit_code == 2
        assert "Invalid value for '--display-orientation'" in result.output

    def test_orientation_overrides_the_configuration_file(self, runner, tmp_path):
        path = tmp_path / "custom.yaml"
        path.write_text(
            "display:\n  orientation: 90\nrun:\n  refresh_delay: 0.25\n", encoding="utf-8"
        )
        result = runner.invoke(main, ["-c", str(path), "configuration"])
        assert yaml.safe_load(result.output)["display"]["orientation"] == 90
        result = runner.invoke(
            main, ["-c", str(path), "--display-orientation", "270", "configuration"]
        )
        assert result.exit_code == 0
        output = yaml.safe_load(result.output)
        assert output["display"]["orientation"] == 270
        assert output["run"]["refresh_delay"] == 0.25

    def test_orientation_with_default(self, runner, home):
        directory = home / ".config" / "mocassino"
        directory.mkdir(parents=True)
        (directory / "configuration.yaml").write_text(
            "run:\n  refresh_delay: 0.25\n",
            encoding="utf-8",
        )
        result = runner.invoke(main, ["--display-orientation", "180", "configuration", "--default"])
        assert result.exit_code == 0
        output = yaml.safe_load(result.output)
        assert output["display"]["orientation"] == 180
        assert output["run"]["refresh_delay"] == 0.5

    def test_orientation_is_written_to_the_output_file(self, runner, tmp_path):
        path = tmp_path / "written.yaml"
        arguments = [
            "--simulator",
            "--display-orientation",
            "180",
            "configuration",
            "-o",
            str(path),
        ]
        result = runner.invoke(main, arguments)
        assert result.exit_code == 0
        written = load_configuration(path)
        assert written.display.orientation == 180
        assert written.display.target == "simulator"

    def test_output_file(self, runner, tmp_path):
        path = tmp_path / "new" / "written.yaml"
        arguments = ["--simulator", "-l", "/srv/music", "configuration", "-o", str(path)]
        result = runner.invoke(main, arguments)
        assert result.exit_code == 0
        assert result.output == f"Configuration written to '{path}'\n"
        written = load_configuration(path)
        assert written.buttons.origin == "simulator"
        assert written.display.target == "simulator"
        assert written.library.directory_path == Path("/srv/music")
        assert yaml.safe_load(path.read_text(encoding="utf-8")) == written.to_dict()

    def test_output_file_already_exists(self, runner, tmp_path):
        path = tmp_path / "written.yaml"
        path.write_text("playback:\n  volume_step: 7\n", encoding="utf-8")
        result = runner.invoke(main, ["configuration", "--output-file-path", str(path)])
        assert result.exit_code == 1
        assert "already exists: use -y / --yes to write it anyway" in result.output
        assert path.read_text(encoding="utf-8") == "playback:\n  volume_step: 7\n"

    @pytest.mark.parametrize("option", ["-y", "--yes"])
    def test_output_file_already_exists_with_yes(self, runner, tmp_path, option):
        path = tmp_path / "written.yaml"
        path.write_text("playback:\n  volume_step: 7\n", encoding="utf-8")
        result = runner.invoke(main, ["configuration", "-o", str(path), option])
        assert result.exit_code == 0
        assert load_configuration(path) == Configuration()

    def test_output_file_cannot_be_written(self, runner, tmp_path):
        blocker = tmp_path / "blocker"
        blocker.touch()
        path = blocker / "written.yaml"
        result = runner.invoke(main, ["configuration", "-o", str(path)])
        assert result.exit_code == 1
        assert f"Error: Cannot write '{path}'" in result.output

    def test_output_file_default_location(self, runner, home):
        path = home / ".config" / "mocassino" / "configuration.yaml"
        result = runner.invoke(main, ["--display-target", "none", "configuration", "-o"])
        assert result.exit_code == 0
        assert result.output == f"Configuration written to '{path}'\n"
        assert load_configuration(path).display.target == "none"
        result = runner.invoke(main, ["configuration", "-o"])
        assert result.exit_code == 1
        assert "already exists" in result.output
        result = runner.invoke(main, ["--simulator", "configuration", "-o", "-y"])
        assert result.exit_code == 0
        written = load_configuration(path)
        assert written.buttons.origin == "simulator"
        assert written.display.target == "simulator"

    def test_output_file_with_default(self, runner, home, tmp_path):
        directory = home / ".config" / "mocassino"
        directory.mkdir(parents=True)
        (directory / "configuration.yaml").write_text(
            "playback:\n  volume_step: 7\n",
            encoding="utf-8",
        )
        path = tmp_path / "defaults.yaml"
        result = runner.invoke(main, ["configuration", "--default", "-o", str(path)])
        assert result.exit_code == 0
        assert load_configuration(path) == Configuration()
        arguments = ["--simulator", "configuration", "--default", "-o", str(path), "-y"]
        result = runner.invoke(main, arguments)
        assert result.exit_code == 0
        assert load_configuration(path) == simulated_defaults(buttons=True, display=True)

    def test_overrides(self, runner):
        result = runner.invoke(
            main,
            [
                "--buttons-origin",
                "none",
                "--display-target",
                "none",
                "--library-directory-path",
                "/srv/music",
                "configuration",
            ],
        )
        assert result.exit_code == 0
        output = yaml.safe_load(result.output)
        assert output["buttons"]["origin"] == "none"
        assert output["display"]["target"] == "none"
        assert output["library"]["directory_path"] == "/srv/music"

    def test_simulator(self, runner):
        result = runner.invoke(main, ["--simulator", "configuration"])
        assert result.exit_code == 0
        output = yaml.safe_load(result.output)
        assert output["buttons"]["origin"] == "simulator"
        assert output["display"]["target"] == "simulator"

    def test_simulator_does_not_override_explicit_options(self, runner):
        result = runner.invoke(main, ["--simulator", "--display-target", "none", "configuration"])
        assert result.exit_code == 0
        output = yaml.safe_load(result.output)
        assert output["buttons"]["origin"] == "simulator"
        assert output["display"]["target"] == "none"

    def test_simulator_with_default(self, runner, home):
        directory = home / ".config" / "mocassino"
        directory.mkdir(parents=True)
        (directory / "configuration.yaml").write_text(
            "run:\n  refresh_delay: 0.25\n",
            encoding="utf-8",
        )
        result = runner.invoke(main, ["--simulator", "configuration", "--default"])
        assert result.exit_code == 0
        expected = Configuration().to_dict()
        expected["buttons"]["origin"] = "simulator"
        expected["display"]["target"] = "simulator"
        assert yaml.safe_load(result.output) == expected


class TestDaemonize:
    """Tests for the _daemonize function"""

    @pytest.fixture
    def root_handlers(self):
        """Restore the handlers of the root logger after the test."""
        root = logging.getLogger()
        handlers = list(root.handlers)
        yield
        root.handlers = handlers

    @pytest.fixture
    def system(self, mocker):
        """Replace the system calls, so that the tests never fork nor lose their output.

        Only the calls about the null device go to the replacements:
        the others (e.g., those of pytest itself) go to the real functions.
        """
        real_close, real_dup2, real_open = os.close, os.dup2, os.open
        system = mocker.Mock()
        system.fork = mocker.patch("mocassino.cli.os.fork", return_value=0)
        system.setsid = mocker.patch("mocassino.cli.os.setsid")
        system.closerange = mocker.patch("mocassino.cli.os.closerange")

        def fake_close(descriptor):
            if descriptor != NULL_DESCRIPTOR:
                return real_close(descriptor)
            return system.close(descriptor)

        def fake_dup2(descriptor, target, *args, **kwargs):
            if descriptor != NULL_DESCRIPTOR:
                return real_dup2(descriptor, target, *args, **kwargs)
            return system.dup2(descriptor, target)

        def fake_open(path, *args, **kwargs):
            if path != os.devnull:
                return real_open(path, *args, **kwargs)
            system.open(path, *args, **kwargs)
            return NULL_DESCRIPTOR

        mocker.patch("mocassino.cli.os.close", side_effect=fake_close)
        mocker.patch("mocassino.cli.os.dup2", side_effect=fake_dup2)
        mocker.patch("mocassino.cli.os.open", side_effect=fake_open)
        return system

    def test_background_process(self, mocker, system, root_handlers, tmp_path):
        socket_path = tmp_path / "log"
        socket_path.touch()
        mocker.patch("mocassino.cli.SYSLOG_SOCKET_PATH", socket_path)
        handler_class = mocker.patch("mocassino.cli.SysLogHandler")
        _daemonize()
        system.setsid.assert_called_once_with()
        system.open.assert_called_once_with(os.devnull, os.O_RDWR)
        descriptors = [call.args for call in system.dup2.call_args_list]
        assert descriptors == [(NULL_DESCRIPTOR, 0), (NULL_DESCRIPTOR, 1), (NULL_DESCRIPTOR, 2)]
        system.close.assert_called_once_with(NULL_DESCRIPTOR)
        system.closerange.assert_called_once_with(3, os.sysconf("SC_OPEN_MAX"))
        handler_class.assert_called_once_with(address=str(socket_path))
        assert logging.getLogger().handlers == [handler_class.return_value]

    def test_background_process_without_system_log(self, mocker, system, root_handlers, tmp_path):
        mocker.patch("mocassino.cli.SYSLOG_SOCKET_PATH", tmp_path / "missing")
        _daemonize()
        assert logging.getLogger().handlers == []

    def test_foreground_process(self, system, capsys):
        system.fork.return_value = 4242
        with pytest.raises(SystemExit) as info:
            _daemonize()
        assert info.value.code == 0
        assert capsys.readouterr().out == "mocassino is running in background (PID 4242)\n"
        system.setsid.assert_not_called()
        system.dup2.assert_not_called()
        system.closerange.assert_not_called()


class TestRecoverConfigurationFile:
    """Tests for the _recover_configuration_file function"""

    def test_no_file(self, tmp_path):
        assert _recover_configuration_file(tmp_path / "missing.yaml", False, False) is False
        assert _recover_configuration_file(None, False, False) is False

    def test_valid_file(self, tmp_path):
        path = tmp_path / "custom.yaml"
        path.write_text("run:\n  refresh_delay: 0.25\n", encoding="utf-8")
        assert _recover_configuration_file(path, False, False) is False
        assert list(tmp_path.iterdir()) == [path]

    def test_file_cannot_be_read(self, mocker, tmp_path):
        path = tmp_path / "custom.yaml"
        path.write_text("display: [unclosed\n", encoding="utf-8")
        mocker.patch(
            "mocassino.cli.load_configuration",
            side_effect=ConfigurationReadError("Cannot read configuration file"),
        )
        assert _recover_configuration_file(path, False, False) is False
        assert list(tmp_path.iterdir()) == [path]

    def test_invalid_file(self, tmp_path):
        path = tmp_path / "custom.yaml"
        path.write_text("display: [unclosed\n", encoding="utf-8")
        assert _recover_configuration_file(path, True, False) is True
        assert load_configuration(path).buttons.origin == "simulator"
        assert load_configuration(path).display.target == "pirateaudio"


class TestRunWithSimulator:
    """Tests for the _run_with_simulator function"""

    @pytest.fixture
    def app(self, mocker):
        return mocker.create_autospec(App, instance=True)

    @pytest.fixture
    def simulator(self, mocker):
        return mocker.create_autospec(TkSimulator, instance=True)

    def test_application_error(self, app, simulator):
        app.run.side_effect = MocError("Server exited!")
        with pytest.raises(MocError, match="Server exited!"):
            _run_with_simulator(app, simulator)
        simulator.close.assert_called_once_with()

    def test_both_are_run(self, app, simulator):
        threads = []
        app.run.side_effect = lambda: threads.append(threading.current_thread())
        simulator.run.side_effect = lambda **kwargs: threads.append(threading.current_thread())
        _run_with_simulator(app, simulator)
        assert len(threads) == 2
        assert threading.main_thread() in threads
        assert threads[0] is not threads[1]
        simulator.run.assert_called_once_with(on_window_closed=app.stop)
        simulator.close.assert_called_once_with()
        app.stop.assert_called_once_with()

    def test_simulator_error(self, app, simulator):
        simulator.run.side_effect = RuntimeError("no display name")
        with pytest.raises(RuntimeError, match="no display name"):
            _run_with_simulator(app, simulator)
        app.stop.assert_called_once_with()
        app.run.assert_called_once_with()


class TestSetProcessName:
    """Tests for the _set_process_name function"""

    def test_name_is_set(self, mocker, tmp_path):
        path = tmp_path / "comm"
        mocker.patch("mocassino.cli.PROCESS_NAME_FILE_PATH", path)
        _set_process_name(SERVICE_PROCESS_NAME)
        assert path.read_text() == "mocassino"

    def test_name_cannot_be_set(self, mocker, tmp_path, caplog):
        """Where the name cannot be set (e.g., not on Linux), the service runs anyway."""
        mocker.patch("mocassino.cli.PROCESS_NAME_FILE_PATH", tmp_path / "missing" / "comm")
        with caplog.at_level(logging.DEBUG, logger="mocassino.cli"):
            _set_process_name(SERVICE_PROCESS_NAME)
        assert "Cannot set the name of the process to 'mocassino'" in caplog.text


class TestMain:
    """Tests for the main group"""

    def test_help(self, runner):
        result = runner.invoke(main, ["--help"])
        assert result.exit_code == 0
        assert "configuration" in result.output

    def test_options_go_before_the_command(self, runner):
        result = runner.invoke(main, ["configuration", "--simulator"])
        assert result.exit_code == 2
        assert "No such option '--simulator'" in result.output

    def test_subcommand_help_does_not_load_the_configuration(self, runner):
        arguments = ["--configuration-file-path", "missing.yaml", "run", "--help"]
        result = runner.invoke(main, arguments)
        assert result.exit_code == 0
        assert "--background" in result.output

    def test_short_options(self, runner, tmp_path):
        path = tmp_path / "custom.yaml"
        path.write_text("playback:\n  volume_default: 30\n", encoding="utf-8")
        arguments = ["-c", str(path), "-l", "/srv/music", "--simulator", "configuration"]
        result = runner.invoke(main, arguments)
        assert result.exit_code == 0
        output = yaml.safe_load(result.output)
        assert output["buttons"]["origin"] == "simulator"
        assert output["display"]["target"] == "simulator"
        assert output["library"]["directory_path"] == "/srv/music"
        assert output["playback"]["volume_default"] == 30

    def test_verbose(self, runner):
        result = runner.invoke(main, ["--verbose", "configuration"])
        assert result.exit_code == 0

    @pytest.mark.parametrize("option", ["-V", "--version"])
    def test_version(self, runner, option):
        result = runner.invoke(main, [option])
        assert result.exit_code == 0
        assert result.output == f"mocassino, version {mocassino.__version__}\n"

    def test_version_command(self, runner):
        result = runner.invoke(main, ["version"])
        assert result.exit_code == 0
        assert result.output == f"mocassino, version {mocassino.__version__}\n"


class TestRunCommand:
    """Tests for the run command"""

    @pytest.fixture
    def app(self, mocker):
        """Replace the application, so that nothing is really run."""
        app = mocker.patch("mocassino.cli.build_app").return_value
        app.simulator = None
        return app

    @pytest.fixture
    def arguments(self, tmp_path):
        """The arguments running the service on an existing directory with an existing mocp."""
        return ["--library-directory-path", str(tmp_path), "--display-target", "none", "run"]

    @pytest.fixture
    def daemonize(self, mocker):
        return mocker.patch("mocassino.cli._daemonize")

    @pytest.fixture(autouse=True)
    def set_process_name(self, mocker):
        """Replace _set_process_name, so that the process running the tests keeps its name."""
        return mocker.patch("mocassino.cli._set_process_name")

    @pytest.fixture(autouse=True)
    def set_signal(self, mocker):
        """Replace signal.signal, so that the handlers of the tests are left alone."""
        return mocker.patch("mocassino.cli.signal.signal")

    @pytest.fixture(autouse=True)
    def which(self, mocker):
        return mocker.patch("mocassino.cli.shutil.which", return_value="/usr/bin/mocp")

    @pytest.mark.parametrize("option", ["-b", "--background"])
    def test_background(self, runner, app, arguments, daemonize, option):
        result = runner.invoke(main, [*arguments, option])
        assert result.exit_code == 0
        daemonize.assert_called_once_with()
        app.run.assert_called_once_with()

    def test_background_is_the_default(self, runner, app, arguments, daemonize):
        result = runner.invoke(main, arguments)
        assert result.exit_code == 0
        daemonize.assert_called_once_with()
        app.run.assert_called_once_with()

    def test_configuration_is_used(self, runner, mocker, arguments, daemonize, tmp_path):
        build_app = mocker.patch("mocassino.cli.build_app")
        build_app.return_value.simulator = None
        result = runner.invoke(main, arguments)
        assert result.exit_code == 0
        effective, configuration_file_path, state_file_path = build_app.call_args.args
        assert configuration_file_path is None
        assert state_file_path is None
        assert effective.display.target == "none"
        assert effective.library.directory_path == tmp_path

    def test_configuration_file_is_passed_on(self, runner, mocker, arguments, daemonize, tmp_path):
        build_app = mocker.patch("mocassino.cli.build_app")
        build_app.return_value.simulator = None
        path = tmp_path / "custom.yaml"
        path.write_text("playback:\n  volume_default: 30\n", encoding="utf-8")
        result = runner.invoke(main, ["-c", str(path), *arguments])
        assert result.exit_code == 0
        effective, configuration_file_path, _ = build_app.call_args.args
        assert effective.playback.volume_default == 30
        assert configuration_file_path == path

    def test_error_while_building(self, runner, mocker, arguments, daemonize):
        mocker.patch("mocassino.cli.build_app", side_effect=OSError("cannot open resource"))
        result = runner.invoke(main, arguments)
        assert result.exit_code == 1
        assert "Error: Stopped by an error: cannot open resource" in result.output

    def test_error_while_running(self, runner, app, arguments, daemonize):
        app.run.side_effect = MocError("Server exited!")
        result = runner.invoke(main, arguments)
        assert result.exit_code == 1
        assert "Error: Stopped by an error: Server exited!" in result.output

    @pytest.mark.parametrize("option", ["-f", "--foreground"])
    def test_foreground(self, runner, app, arguments, daemonize, option):
        result = runner.invoke(main, [*arguments, option])
        assert result.exit_code == 0
        daemonize.assert_not_called()
        app.run.assert_called_once_with()

    @pytest.mark.parametrize(
        ("content", "reason"),
        [
            ("display: [unclosed\n", "is not valid YAML"),
            ("- a\n- b\n", "must contain a mapping"),
            ("display:\n  zoom: 2\n", "Unknown configuration keys: display.zoom"),
            ("display:\n  orientation: 45\n", "Invalid value for 'display.orientation'"),
            ("display:\n  colors:\n    muted: blurple\n", "display.colors.muted"),
        ],
    )
    def test_invalid_configuration_file_is_replaced(
        self, runner, app, arguments, daemonize, home, caplog, content, reason
    ):
        path = home / ".config" / "mocassino" / "configuration.yaml"
        path.parent.mkdir(parents=True)
        path.write_text(content, encoding="utf-8")
        with caplog.at_level(logging.WARNING):
            result = runner.invoke(main, arguments)
        assert result.exit_code == 0
        app.run.assert_called_once_with()
        backups = sorted(path.parent.glob("configuration.yaml.*.bak"))
        assert len(backups) == 1
        assert backups[0].read_text(encoding="utf-8") == content
        assert load_configuration(path) == Configuration()
        assert f"The configuration file '{path}' is not valid" in caplog.text
        assert reason in caplog.text
        assert f"moved to '{backups[0]}', and replaced with the default values" in caplog.text

    def test_invalid_configuration_file_given_is_replaced(
        self, runner, mocker, arguments, daemonize, tmp_path
    ):
        build_app = mocker.patch("mocassino.cli.build_app")
        build_app.return_value.simulator = None
        path = tmp_path / "custom.yaml"
        path.write_text("playback:\n  volume_default: 300\n", encoding="utf-8")
        result = runner.invoke(main, ["-c", str(path), *arguments])
        assert result.exit_code == 0
        assert len(list(tmp_path.glob("custom.yaml.*.bak"))) == 1
        effective, configuration_file_path, _ = build_app.call_args.args
        assert configuration_file_path == path
        assert effective.playback.volume_default == 50
        assert effective.display.target == "none"
        assert effective.library.directory_path == tmp_path

    def test_invalid_configuration_file_backups_are_kept(
        self, runner, app, arguments, daemonize, home
    ):
        path = home / ".config" / "mocassino" / "configuration.yaml"
        path.parent.mkdir(parents=True)
        for content in ("first: 1\n", "second: 2\n"):
            path.write_text(content, encoding="utf-8")
            assert runner.invoke(main, arguments).exit_code == 0
        backups = sorted(path.parent.glob("configuration.yaml.*.bak"))
        assert sorted(backup.read_text(encoding="utf-8") for backup in backups) == [
            "first: 1\n",
            "second: 2\n",
        ]

    def test_display_options_override_the_configuration_file(
        self, runner, mocker, app, daemonize, tmp_path
    ):
        path = tmp_path / "custom.yaml"
        path.write_text("display:\n  brightness: 0.8\n  orientation: 90\n", encoding="utf-8")
        arguments = [
            "-c",
            str(path),
            "--display-brightness",
            "0.4",
            "--display-orientation",
            "180",
            "--display-target",
            "none",
            "-l",
            str(tmp_path),
            "run",
            "-f",
        ]
        result = runner.invoke(main, arguments)
        assert result.exit_code == 0
        effective = mocassino.cli.build_app.call_args.args[0]
        assert (effective.display.brightness, effective.display.orientation) == (0.4, 180)
        # The configuration file is left as it is
        written = load_configuration(path)
        assert (written.display.brightness, written.display.orientation) == (0.8, 90)

    def test_invalid_configuration_file_keeps_the_simulator(
        self, runner, app, daemonize, home, tmp_path
    ):
        path = home / ".config" / "mocassino" / "configuration.yaml"
        path.parent.mkdir(parents=True)
        path.write_text("display: [unclosed\n", encoding="utf-8")
        app.simulator = None
        result = runner.invoke(main, ["--simulator", "-l", str(tmp_path), "run", "-f"])
        assert result.exit_code == 0
        written = load_configuration(path)
        assert (written.buttons.origin, written.display.target) == ("simulator", "simulator")

    def test_invalid_configuration_file_cannot_be_replaced(
        self, runner, mocker, app, arguments, daemonize, home, caplog
    ):
        path = home / ".config" / "mocassino" / "configuration.yaml"
        path.parent.mkdir(parents=True)
        path.write_text("display: [unclosed\n", encoding="utf-8")
        mocker.patch(
            "mocassino.cli.replace_invalid_configuration_file",
            side_effect=ConfigurationError("Cannot move configuration file"),
        )
        with caplog.at_level(logging.ERROR):
            result = runner.invoke(main, arguments)
        assert result.exit_code == 1
        assert "is not valid YAML" in result.output
        assert "Cannot replace the configuration file that is not valid" in caplog.text
        app.run.assert_not_called()
        assert path.read_text(encoding="utf-8") == "display: [unclosed\n"

    def test_invalid_configuration_after_the_replacement(
        self, runner, mocker, app, arguments, daemonize, home
    ):
        path = home / ".config" / "mocassino" / "configuration.yaml"
        path.parent.mkdir(parents=True)
        path.write_text("display: [unclosed\n", encoding="utf-8")
        mocker.patch(
            "mocassino.cli.load_configuration",
            side_effect=[
                ConfigurationError("first"),
                ConfigurationError("of the file"),
                ConfigurationError("still not valid"),
            ],
        )
        replace = mocker.patch("mocassino.cli.replace_invalid_configuration_file")
        result = runner.invoke(main, arguments)
        assert result.exit_code == 1
        assert "Error: still not valid" in result.output
        replace.assert_called_once()
        app.run.assert_not_called()

    def test_invalid_configuration_file_is_kept_by_the_configuration_command(self, runner, home):
        path = home / ".config" / "mocassino" / "configuration.yaml"
        path.parent.mkdir(parents=True)
        path.write_text("display: [unclosed\n", encoding="utf-8")
        result = runner.invoke(main, ["configuration"])
        assert result.exit_code == 1
        assert "is not valid YAML" in result.output
        assert list(path.parent.iterdir()) == [path]

    def test_invalid_configuration(self, runner, app, arguments, daemonize):
        result = runner.invoke(main, ["--configuration-file-path", "missing.yaml", *arguments])
        assert result.exit_code == 1
        assert "Error: Cannot read configuration file" in result.output
        daemonize.assert_not_called()

    def test_mocp_not_found(self, runner, app, arguments, daemonize, which):
        which.return_value = None
        result = runner.invoke(main, arguments)
        assert result.exit_code == 1
        assert "Error: Cannot find 'mocp'" in result.output
        daemonize.assert_not_called()
        app.run.assert_not_called()

    def test_music_root_directory_missing(self, runner, app, daemonize, tmp_path):
        missing = tmp_path / "missing"
        result = runner.invoke(main, ["--library-directory-path", str(missing), "run"])
        assert result.exit_code == 1
        assert f"Error: The music root directory '{missing}' does not exist" in result.output
        daemonize.assert_not_called()
        app.run.assert_not_called()

    def test_simulator(self, runner, mocker, app, arguments, daemonize):
        run_with_simulator = mocker.patch("mocassino.cli._run_with_simulator")
        app.simulator = mocker.sentinel.simulator
        result = runner.invoke(main, arguments)
        assert result.exit_code == 0
        run_with_simulator.assert_called_once_with(app, mocker.sentinel.simulator)
        app.run.assert_not_called()

    @pytest.mark.parametrize(
        ("mode", "options", "detached"),
        [
            ("background", [], True),
            ("foreground", [], False),
            ("background", ["-f"], False),
            ("background", ["--foreground"], False),
            ("foreground", ["-b"], True),
            ("foreground", ["--background"], True),
            ("foreground", ["-f"], False),
            ("background", ["-b"], True),
        ],
    )
    @pytest.mark.parametrize("simulator", [[], ["--simulator"]])
    def test_run_mode(self, runner, app, daemonize, tmp_path, mode, options, detached, simulator):
        path = tmp_path / "custom.yaml"
        path.write_text(f"run:\n  mode: {mode}\n", encoding="utf-8")
        arguments = ["-c", str(path), "-l", str(tmp_path), *simulator, "run", *options]
        result = runner.invoke(main, arguments)
        assert result.exit_code == 0
        assert daemonize.call_count == (1 if detached else 0)

    def test_signals_stop_the_application(self, runner, app, arguments, daemonize, set_signal):
        result = runner.invoke(main, arguments)
        assert result.exit_code == 0
        handlers = {call.args[0]: call.args[1] for call in set_signal.call_args_list}
        assert set(handlers) == {
            signal.SIGINT,
            signal.SIGTERM,
            signal.SIGTTIN,
            signal.SIGTTOU,
            signal.SIGUSR1,
            signal.SIGUSR2,
        }
        app.stop.assert_not_called()
        handlers[signal.SIGTERM](signal.SIGTERM, None)
        app.stop.assert_called_once_with()
        app.screenshot.assert_not_called()

    def test_signal_saves_a_screenshot(self, runner, app, arguments, daemonize, set_signal):
        result = runner.invoke(main, arguments)
        assert result.exit_code == 0
        handlers = {call.args[0]: call.args[1] for call in set_signal.call_args_list}
        app.screenshot.assert_not_called()
        handlers[signal.SIGUSR1](signal.SIGUSR1, None)
        app.screenshot.assert_called_once_with()
        app.stop.assert_not_called()

    @pytest.mark.parametrize(
        ("single", "start", "stop", "unused"),
        [
            ("USR1", "TTIN", "TTOU", "USR2"),
            ("USR2", "USR1", "TTIN", "TTOU"),
            ("TTOU", "USR2", "USR1", "TTIN"),
            ("TTIN", "TTOU", "USR2", "USR1"),
        ],
    )
    def test_signals_for_the_screenshots_are_the_configured_ones(
        self, runner, app, daemonize, set_signal, tmp_path, caplog, single, start, stop, unused
    ):
        path = tmp_path / "custom.yaml"
        path.write_text(
            f"screenshot:\n  signals:\n    single: {single}\n    start: {start}\n"
            f"    stop: {stop}\n",
            encoding="utf-8",
        )
        with caplog.at_level(logging.INFO, logger="mocassino.cli"):
            result = runner.invoke(main, ["-c", str(path), "-l", str(tmp_path), "run"])
        assert result.exit_code == 0
        handlers = {call.args[0]: call.args[1] for call in set_signal.call_args_list}
        assert set(handlers) == {
            signal.SIGINT,
            signal.SIGTERM,
            signal.SIGTTIN,
            signal.SIGTTOU,
            signal.SIGUSR1,
            signal.SIGUSR2,
        }
        methods = {
            single: app.screenshot,
            start: app.start_screenshots,
            stop: app.stop_screenshots,
        }
        handlers[signal.Signals[f"SIG{unused}"]](0, None)
        for method in methods.values():
            method.assert_not_called()
        for name, method in methods.items():
            handlers[signal.Signals[f"SIG{name}"]](0, None)
            method.assert_called_once_with()
        assert app.screenshot.call_count == 1
        assert app.start_screenshots.call_count == 1
        assert app.stop_screenshots.call_count == 1
        app.stop.assert_not_called()
        assert (
            f"Send SIG{single} to save a screenshot, SIG{start} to start saving one "
            f"at each step, SIG{stop} to stop"
        ) in caplog.text

    def test_signals_for_the_screenshots_do_nothing_when_turned_off(
        self, runner, app, daemonize, set_signal, tmp_path, caplog
    ):
        path = tmp_path / "custom.yaml"
        path.write_text("screenshot:\n  on_signal: false\n", encoding="utf-8")
        with caplog.at_level(logging.INFO, logger="mocassino.cli"):
            result = runner.invoke(main, ["-c", str(path), "-l", str(tmp_path), "run"])
        assert result.exit_code == 0
        handlers = {call.args[0]: call.args[1] for call in set_signal.call_args_list}
        choices = {signal.SIGTTIN, signal.SIGTTOU, signal.SIGUSR1, signal.SIGUSR2}
        assert set(handlers) == {signal.SIGINT, signal.SIGTERM, *choices}
        for choice in choices:
            handlers[choice](choice, None)
        app.screenshot.assert_not_called()
        app.start_screenshots.assert_not_called()
        app.stop_screenshots.assert_not_called()
        app.stop.assert_not_called()
        handlers[signal.SIGTERM](signal.SIGTERM, None)
        app.stop.assert_called_once_with()
        assert "to save a screenshot" not in caplog.text
        assert "The signals asking for screenshots do nothing" in caplog.text

    def test_process_is_named_after_the_service(
        self, runner, mocker, app, arguments, daemonize, set_process_name
    ):
        """The process is named once in background, as it is that process that keeps running."""
        calls = mocker.Mock()
        calls.attach_mock(daemonize, "daemonize")
        calls.attach_mock(set_process_name, "set_process_name")
        result = runner.invoke(main, arguments)
        assert result.exit_code == 0
        assert calls.mock_calls == [
            mocker.call.daemonize(),
            mocker.call.set_process_name("mocassino"),
        ]

    @pytest.mark.parametrize("option", ["-s", "--state-file-path"])
    def test_state_file_is_passed_on(self, runner, mocker, arguments, daemonize, tmp_path, option):
        build_app = mocker.patch("mocassino.cli.build_app")
        build_app.return_value.simulator = None
        path = tmp_path / "custom-state.yaml"
        result = runner.invoke(main, [option, str(path), *arguments])
        assert result.exit_code == 0
        _, configuration_file_path, state_file_path = build_app.call_args.args
        assert configuration_file_path is None
        assert state_file_path == path
