#!/bin/bash
#
# This file is part of the mocassino project
#
# To print the usage message, run: bash install.sh --help
#
set -euo pipefail

# Name of the service
SERVICE_NAME="mocassino"

# Name of the PyPI package
PYPI_PACKAGE_NAME="$SERVICE_NAME"

# Default values for the options of this installer script
DEFAULT_ALSA_CARD_NUMBER="0"
DEFAULT_DISPLAY_ORIENTATION="0"
DEFAULT_LIBRARY_DIRECTORY_PATH="/"
DEFAULT_RUN_AS_GROUP="audio"
DEFAULT_RUN_AS_USER="mocassino"

# ###########################################################################
# DO NOT MODIFY BELOW THIS LINE!
# ###########################################################################

# Script and project directory absolute paths
SCRIPT_DIRECTORY_PATH="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIRECTORY_PATH="$SCRIPT_DIRECTORY_PATH"

# File and directory names
ASOUNDRC_FILE_NAME=".asoundrc"
CONFIGURATION_FILE_NAME="configuration.yaml"
EXECUTABLE_FILE_NAME="$SERVICE_NAME"
SERVICE_SYSTEMD_UNIT_FILE_NAME="$SERVICE_NAME.service"
VENV_NAME="venv"

# Absolute paths (note that order matters here)
INSTALLATION_DIRECTORY_PATH="/opt/$SERVICE_NAME"

RUN_DIRECTORY_PATH="$INSTALLATION_DIRECTORY_PATH/run"
VENV_DIRECTORY_PATH="$INSTALLATION_DIRECTORY_PATH/$VENV_NAME"

ASOUNDRC_FILE_PATH="$RUN_DIRECTORY_PATH/$ASOUNDRC_FILE_NAME"
XDG_CONFIG_DIRECTORY_PATH="$RUN_DIRECTORY_PATH/.config"

CONFIG_DIRECTORY_PATH="$XDG_CONFIG_DIRECTORY_PATH/$SERVICE_NAME"

CONFIGURATION_FILE_PATH="$CONFIG_DIRECTORY_PATH/$CONFIGURATION_FILE_NAME"

EXECUTABLE_FILE_PATH="$VENV_DIRECTORY_PATH/bin/$EXECUTABLE_FILE_NAME"

SERVICE_SYSTEMD_UNIT_FILE_PATH="/lib/systemd/system/$SERVICE_SYSTEMD_UNIT_FILE_NAME"

SUDOERS_FILE_PATH="/etc/sudoers.d/999_$SERVICE_NAME"

# APT packages installed unless --no-install-apt-dependencies is specified
APT_DEPENDENCIES=("alsa-utils" "build-essential" "liblgpio-dev" "moc" "python3-dev" "python3-pip" "python3-venv" "swig")

# Supplementary groups of the user to run the service as,
# if it does not exist and it is created by this script;
# groups not existing on the host are skipped
RUN_AS_USER_SUPPLEMENTARY_GROUPS=("audio" "gpio" "spi")

# Script logic starts here
ALSA_CARD_NUMBER="$DEFAULT_ALSA_CARD_NUMBER"
INSTALL_APT_DEPENDENCIES=1
INSTALL_SUDOERS=1
INSTALL_SYSTEMD=1
INSTALL_VENV=1
LIBRARY_DIRECTORY_PATH="$DEFAULT_LIBRARY_DIRECTORY_PATH"
DISPLAY_ORIENTATION="$DEFAULT_DISPLAY_ORIENTATION"
RUN_ARGUMENTS="run --foreground"
RUN_AS_GROUP="$DEFAULT_RUN_AS_GROUP"
RUN_AS_USER="$DEFAULT_RUN_AS_USER"
UNINSTALL=1
UNINSTALL_ONLY=0
UNINSTALL_USER=0
WRITE_ALSA_CONFIGURATION=1
WRITE_CONFIGURATION=1

# Parse arguments
while [[ $# -gt 0 ]]; do
    case "$1" in
        --alsa-card-number)
            ALSA_CARD_NUMBER="$2"
            shift 2
            ;;
        --display-orientation)
            DISPLAY_ORIENTATION="$2"
            shift 2
            ;;
        --library-directory-path)
            LIBRARY_DIRECTORY_PATH="$2"
            shift 2
            ;;
        --no-install-apt-dependencies)
            INSTALL_APT_DEPENDENCIES=0
            shift
            ;;
        --no-install-sudoers)
            INSTALL_SUDOERS=0
            shift
            ;;
        --no-install-systemd)
            INSTALL_SYSTEMD=0
            shift
            ;;
        --no-install-venv)
            INSTALL_VENV=0
            shift
            ;;
        --no-uninstall-first)
            UNINSTALL=0
            shift
            ;;
        --no-write-alsa-configuration)
            WRITE_ALSA_CONFIGURATION=0
            shift
            ;;
        --no-write-configuration)
            WRITE_CONFIGURATION=0
            shift
            ;;
        --run-arguments)
            RUN_ARGUMENTS="$2"
            shift 2
            ;;
        --run-as-group)
            RUN_AS_GROUP="$2"
            shift 2
            ;;
        --run-as-user)
            RUN_AS_USER="$2"
            shift 2
            ;;
        --uninstall)
            UNINSTALL=1
            UNINSTALL_ONLY=1
            shift
            ;;
        --uninstall-user)
            UNINSTALL_USER=1
            shift
            ;;
        -h|--help)
            echo "Usage: bash $0 [options]"
            echo ""
            echo "Options:"
            echo "  --alsa-card-number NUMBER             Use the ALSA card NUMBER for the software volume control (default: '$DEFAULT_ALSA_CARD_NUMBER')"
            echo "  --display-orientation [0|90|180|270]  Configure the specified display orientation (default: '$DEFAULT_DISPLAY_ORIENTATION')"
            echo "  --library-directory-path PATH         Configure the specified PATH as the root directory for the library (default: '$DEFAULT_LIBRARY_DIRECTORY_PATH')"
            echo "  --no-install-apt-dependencies         Do not install the required APT packages (${APT_DEPENDENCIES[*]})"
            echo "  --no-install-sudoers                  Do not install the sudoers file"
            echo "  --no-install-systemd                  Do not install the systemd service"
            echo "  --no-install-venv                     Do not install the virtual environment"
            echo "  --no-uninstall-first                  Do not remove a previous installation before installing"
            echo "  --no-write-alsa-configuration         Do not write the ALSA configuration to file"
            echo "  --no-write-configuration              Do not write the configuration to file"
            echo "  --run-arguments STRING                Use the provided STRING as argument to the ExecStart command line of the systemd service (default: '$RUN_ARGUMENTS')"
            echo "  --run-as-group STRING                 Use the provided STRING as group for the service (default: '$DEFAULT_RUN_AS_GROUP')"
            echo "  --run-as-user STRING                  Use the provided STRING as user for the service, creating it if it does not exist (default: '$DEFAULT_RUN_AS_USER')"
            echo "  --uninstall                           Remove a previous installation and exit"
            echo "  --uninstall-user                      When removing a previous installation, also remove the user created by this script"
            echo ""
            echo "Note: this script must be executed as root, for instance with sudo"
            exit 0
            ;;
        *)
            echo "[ERRO] Unknown option: $1"
            exit 1
            ;;
    esac
done

# Check the ALSA card number
if [[ ! "$ALSA_CARD_NUMBER" =~ ^[0-9]+$ ]]; then
    echo "[ERRO] The ALSA card number must be a non-negative integer: '$ALSA_CARD_NUMBER'"
    exit 1
fi

# Check the display orientation
if [[ ! "$DISPLAY_ORIENTATION" =~ ^(0|90|180|270)$ ]]; then
    echo "[ERRO] The display orientation must be one of [0, 90, 180, 270]: '$DISPLAY_ORIENTATION'"
    exit 1
fi

# Check the group of the service exists
# except when uninstalling only
# (the user of the service is created later, if it does not exist)
if [[ $UNINSTALL_ONLY -eq 0 ]]; then
    if ! getent group "$RUN_AS_GROUP" > /dev/null; then
        echo "[ERRO] The group to run the service as does not exist: '$RUN_AS_GROUP'"
        exit 1
    fi
fi

# Print effective arguments
echo "[INFO] Running installation as:   '$EUID' ($USER)"
echo "[INFO] Systemd service to run as:"
echo "[INFO]   group: '$RUN_AS_GROUP'"
echo "[INFO]    user: '$RUN_AS_USER'"
echo "[INFO] Installation directory:    '$INSTALLATION_DIRECTORY_PATH'"
echo "[INFO] Venv directory:            '$VENV_DIRECTORY_PATH'"
echo "[INFO] ALSA card number:          '$ALSA_CARD_NUMBER'"
echo "[INFO] ALSA configuration file:   '$ASOUNDRC_FILE_PATH'"
echo "[INFO] Configuration directory:   '$CONFIG_DIRECTORY_PATH'"
echo "[INFO] Configuration file:        '$CONFIGURATION_FILE_PATH'"
echo "[INFO] Configuration arguments:"
echo "[INFO]      --display-orientation '$DISPLAY_ORIENTATION'"
echo "[INFO]   --library-directory-path '$LIBRARY_DIRECTORY_PATH'"
echo "[INFO] Sudoers file:              '$SUDOERS_FILE_PATH'"

# Check the script is run as root
if [[ $EUID -ne 0 ]]; then
    echo "[ERRO] This script must be executed as root, for instance with sudo."
    exit 2
fi

# Uninstall
if [[ $UNINSTALL -eq 1 ]]; then
    echo "[INFO] Uninstalling service $SERVICE_NAME ..."

    # stop, disable and remove systemd unit file
    systemctl stop "$SERVICE_NAME" 2>/dev/null || true
    systemctl disable "$SERVICE_NAME" 2>/dev/null || true
    rm -f "$SERVICE_SYSTEMD_UNIT_FILE_PATH"
    systemctl daemon-reload
    echo "[INFO] Uninstalled $SERVICE_SYSTEMD_UNIT_FILE_PATH"

    # remove the sudoers file
    rm -f "$SUDOERS_FILE_PATH"
    echo "[INFO] Removed $SUDOERS_FILE_PATH"

    # if requested, remove the user(s) created by this script, that is,
    # those having the run directory as their home directory:
    # a pre-existing user (e.g., 'pi') is never removed
    if [[ $UNINSTALL_USER -eq 1 ]]; then
        while IFS= read -r CREATED_USER; do
            userdel "$CREATED_USER"
            echo "[INFO] Removed user '$CREATED_USER'"
        done < <(getent passwd | awk -F: -v home="$RUN_DIRECTORY_PATH" '$6 == home { print $1 }')
    fi

    # remove the installation directory
    rm -rf "$INSTALLATION_DIRECTORY_PATH"
    echo "[INFO] Removed $INSTALLATION_DIRECTORY_PATH"

    echo "[INFO] Uninstalling service $SERVICE_NAME ... done"

    if [[ $UNINSTALL_ONLY -eq 1 ]]; then
        echo "[INFO] Option --uninstall specified: exit without installing service $SERVICE_NAME"
        exit 0
    fi
fi

# Install the APT dependencies
if [[ $INSTALL_APT_DEPENDENCIES -eq 1 ]]; then
    echo "[INFO] Installing APT dependencies (${APT_DEPENDENCIES[*]}) ..."
    apt update
    apt install -qq -y --no-install-recommends "${APT_DEPENDENCIES[@]}"
    echo "[INFO] Installing APT dependencies (${APT_DEPENDENCIES[*]}) ... done"
fi

# Create the user of the service, if it does not exist
if ! getent passwd "$RUN_AS_USER" > /dev/null; then
    echo "[INFO] Creating user '$RUN_AS_USER' ..."

    # only add the supplementary groups existing on the host,
    # skipping the one that is already the primary group
    SUPPLEMENTARY_GROUPS=""
    for SUPPLEMENTARY_GROUP in "${RUN_AS_USER_SUPPLEMENTARY_GROUPS[@]}"; do
        if [[ "$SUPPLEMENTARY_GROUP" == "$RUN_AS_GROUP" ]]; then
            continue
        fi
        if getent group "$SUPPLEMENTARY_GROUP" > /dev/null; then
            SUPPLEMENTARY_GROUPS="${SUPPLEMENTARY_GROUPS:+$SUPPLEMENTARY_GROUPS,}$SUPPLEMENTARY_GROUP"
        else
            echo "[WARN] Skipping supplementary group not existing on this host: '$SUPPLEMENTARY_GROUP'"
        fi
    done

    useradd \
        --system \
        --no-create-home \
        --home-dir "$RUN_DIRECTORY_PATH" \
        --shell "/usr/sbin/nologin" \
        --gid "$RUN_AS_GROUP" \
        --groups "$SUPPLEMENTARY_GROUPS" \
        "$RUN_AS_USER"

    echo "[INFO] Created user '$RUN_AS_USER' with primary group '$RUN_AS_GROUP' and supplementary groups '$SUPPLEMENTARY_GROUPS'"
    echo "[INFO] Creating user '$RUN_AS_USER' ... done"
fi

# Install the venv
if [[ $INSTALL_VENV -eq 1 ]]; then
    echo "[INFO] Installing venv (be patient, it might take a few minutes) ..."

    mkdir -p "$INSTALLATION_DIRECTORY_PATH"
    mkdir -p "$CONFIG_DIRECTORY_PATH"

    cd "$INSTALLATION_DIRECTORY_PATH"
    python3 -m venv "$VENV_NAME"
    source "$VENV_DIRECTORY_PATH/bin/activate"
    pip install "$PYPI_PACKAGE_NAME"

    # print version to prove installation was successful
    $EXECUTABLE_FILE_PATH --version

    chown -R "$RUN_AS_USER:$RUN_AS_GROUP" "$INSTALLATION_DIRECTORY_PATH"
    echo "[INFO] Installing venv (be patient, it might take a few minutes) ... done"
fi

# Write configuration file
if [[ $WRITE_CONFIGURATION -eq 1 ]]; then
    echo "[INFO] Writing configuration ..."

    # run with the home directory the service will have (see the systemd unit below),
    # so that the default values relative to it (e.g., the screenshots directory)
    # are not written as relative to the home directory of root
    HOME="$RUN_DIRECTORY_PATH" \
    XDG_CONFIG_HOME="$XDG_CONFIG_DIRECTORY_PATH" \
    $EXECUTABLE_FILE_PATH \
        --display-orientation "$DISPLAY_ORIENTATION" \
        --library-directory-path "$LIBRARY_DIRECTORY_PATH" \
        configuration \
            --default \
            --yes \
            --output-file-path "$CONFIGURATION_FILE_PATH"

    chown "$RUN_AS_USER:$RUN_AS_GROUP" "$CONFIGURATION_FILE_PATH"
    echo "[INFO] Writing configuration ... done"
fi

# Write the ALSA configuration file needed for having
# a software volume control on DACs
# that do not have hardware volume controls
if [[ $WRITE_ALSA_CONFIGURATION -eq 1 ]]; then
    echo "[INFO] Writing ALSA configuration ..."

    mkdir -p "$RUN_DIRECTORY_PATH"
    cat > "$ASOUNDRC_FILE_PATH" <<EOF
# This file is part of the mocassino project

pcm.!default {
    type plug
    slave.pcm "softvol"
}

pcm.softvol {
    type softvol
    slave {
        pcm "hw:$ALSA_CARD_NUMBER,0"
    }
    control {
        name "Master"
        card $ALSA_CARD_NUMBER
    }
}

ctl.!default {
    type hw
    card $ALSA_CARD_NUMBER
}
EOF

    chown "$RUN_AS_USER:$RUN_AS_GROUP" "$RUN_DIRECTORY_PATH" "$ASOUNDRC_FILE_PATH"
    echo "[INFO] Writing ALSA configuration ... done"
fi

# Install the sudoers file needed for running
# the reboot, restart service, and shutdown commands
# through sudo without prompting for a password
if [[ $INSTALL_SUDOERS -eq 1 ]]; then
    echo "[INFO] Installing sudoers file ..."

    # write to a temporary file first, and validate it:
    # a broken file in /etc/sudoers.d/ would break sudo
    # (sudo ignores the files with a '.' in their name)
    cat > "$SUDOERS_FILE_PATH.tmp" <<EOF
# This file is part of the mocassino project

$RUN_AS_USER ALL=(ALL) NOPASSWD: /usr/sbin/shutdown -h now
$RUN_AS_USER ALL=(ALL) NOPASSWD: /usr/sbin/shutdown -r now
$RUN_AS_USER ALL=(ALL) NOPASSWD: /usr/bin/systemctl reboot
$RUN_AS_USER ALL=(ALL) NOPASSWD: /usr/bin/systemctl restart $SERVICE_SYSTEMD_UNIT_FILE_NAME
EOF

    chown root:root "$SUDOERS_FILE_PATH.tmp"
    chmod 0440 "$SUDOERS_FILE_PATH.tmp"
    if ! visudo -c -f "$SUDOERS_FILE_PATH.tmp" > /dev/null; then
        rm -f "$SUDOERS_FILE_PATH.tmp"
        echo "[ERRO] The sudoers file is not valid, not installing it: '$SUDOERS_FILE_PATH'"
        exit 1
    fi
    mv "$SUDOERS_FILE_PATH.tmp" "$SUDOERS_FILE_PATH"
    echo "[INFO] Installing sudoers file ... done"
fi

# Install the systemd service
if [[ $INSTALL_SYSTEMD -eq 1 ]]; then
    echo "[INFO] Installing systemd service ..."

    cat > "$SERVICE_SYSTEMD_UNIT_FILE_PATH" <<EOF
# This file is part of the mocassino project

[Unit]
Description=Lightweight audio player based on MOC for Raspberry Pi Zero 2 devices with Pimoroni Pirate Audio hats
Documentation=https://github.com/pettarin/mocassino
After=sound.target

[Service]
Type=simple

User=$RUN_AS_USER
Group=$RUN_AS_GROUP

Environment=LG_WD=$RUN_DIRECTORY_PATH
Environment=HOME=$RUN_DIRECTORY_PATH
Environment=XDG_CONFIG_HOME=$XDG_CONFIG_DIRECTORY_PATH
WorkingDirectory=$RUN_DIRECTORY_PATH
ReadWritePaths=$RUN_DIRECTORY_PATH

# play one second of silence to create the software volume control;
# the leading '-' lets the service start even if this command fails
ExecStartPre=-/usr/bin/aplay -D default -f cd -d 1 /dev/zero

# execute mocassino
ExecStart=$EXECUTABLE_FILE_PATH $RUN_ARGUMENTS
Restart=on-failure
RestartSec=5

# security hardening
ProtectHome=yes
ProtectSystem=strict
PrivateTmp=yes

[Install]
WantedBy=multi-user.target
EOF

    systemctl daemon-reload
    systemctl enable "$SERVICE_NAME"
    systemctl restart "$SERVICE_NAME"
    sleep 1
    systemctl status "$SERVICE_NAME"
    echo "[INFO] Installing systemd service ... done"
fi

echo "[INFO] Installation of $SERVICE_NAME complete"
exit 0

