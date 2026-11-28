# `sudoers` Resources

This directory contains:

- `999_mocassino`: a configuration file, to be placed in `/etc/sudoers.d/`,
  that allows `mocassino` to run certain commands (e.g., `shutdown -h now`)
  through `sudo` without prompting for a password
