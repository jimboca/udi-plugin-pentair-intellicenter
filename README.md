# Pentair IntelliCenter Node Server

PG3 Node Server plugin for [Pentair IntelliCenter](https://www.pentair.com/) pool control panels (i5P–i10P). Communicates **locally** over your LAN using the [pyintellicenter](https://github.com/joyfulhouse/pyintellicenter) library — no cloud account required.

## Requirements

| Requirement | Detail |
|-------------|--------|
| **Python** | **3.12+** on the PG3 / eisy host. `pyintellicenter` 0.5.1 advertises 3.13; this plugin installs it on 3.12 with `--ignore-requires-python`. |
| **Network** | LAN access to IntelliCenter TCP port **6681** (or WebSocket **6680**) |
| **Hardware** | One IntelliCenter panel per Node Server instance |

## Supported equipment

Matches the [Home Assistant IntelliCenter integration](https://github.com/joyfulhouse/intellicenter) scope:

- Pool/spa bodies — on/off (the matching Pool/Spa circuit), Last Temp, heat setpoint and mode
- Circuits and features — on/off. Pool and Spa body-selector circuits are not separate nodes. Built-in **All Lights On** / **All Lights Off** are commands. Internal `X00xx` circuits are omitted.
- Lights — on/off and color effects
- Light shows
- Variable-speed pumps — power, RPM, GPM
- Pump circuit speed/flow setpoints
- Chemistry — pH, ORP, salt, tank levels, setpoints
- Heaters and UltraTemp heat pumps
- Temperature sensors
- Pool covers
- System — vacation mode, freeze protection
- Schedules (optional, disabled by default)

State updates are **push-based** from the IntelliCenter NotifyList protocol.

## Quick start

1. Install this plugin in PG3 (dev mode or store upload) on Python 3.12+.
2. Open **Configuration → Custom Configuration Parameters** and set **host** to your IntelliCenter IP, or leave **auto_discover** enabled so Plugins can find the panel over mDNS.
3. Restart the Node Server and run **Discover** on the controller node.

See [CONFIG.md](CONFIG.md) for full setup, parameters, and troubleshooting.

## Documentation

- [CONFIG.md](CONFIG.md) — setup and parameters (shown on the Polyglot Configuration page)
- [CHANGELOG.md](CHANGELOG.md) — release history

## Credits

- Protocol library: [pyintellicenter](https://github.com/joyfulhouse/pyintellicenter) (MIT)
- Reference integration: [intellicenter Home Assistant](https://github.com/joyfulhouse/intellicenter)
