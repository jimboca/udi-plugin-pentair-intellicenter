# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).

## [Unreleased]

## [0.2.0] - 2026-12-27

### Changed

- Run on eisy Python 3.12. `pyintellicenter` 0.5.1 still advertises Python 3.13; install uses `--ignore-requires-python` after confirming the library imports and talks to the panel on 3.12.14.
- Pin `pyintellicenter==0.5.1` and follow its current API (`subtype`, object type `CIRCUIT`, `discovery_timeout`, cover `POSIT`, pump status `10`/`4`, numeric body heat **MODE**).
- Entry script is `main.py`.
- Auto-discover uses Plugins `poly.bonjour()` / `BONJOUR` (`_http._tcp`, then `_pentair._tcp`) instead of a plugin Zeroconf bind on UDP 5353.
- On eisy-ui, finish seeding missing Configuration defaults in the same startup pass. This host does not echo `customparams`, so waiting left **host** at `192.168.1.100` and never ran auto-discover.
- Retry the `_http._tcp` browse once when the first 10-second window misses the panel, and run equipment Discover after a poll reconnect.
- Combine Pool/Spa body nodes with their body-selector circuits. **Turn On** / **Turn Off** on the body node commands that circuit. Those circuits are not separate nodes.
- Skip internal `X00xx` circuits, the freeze pseudo-circuit, and placeholder feature `_CFEA`. Keep the built-in **All Lights On** / **All Lights Off** commands. Discover removes leftover nodes for those skipped objects.
- System node name uses **PROPNAME**, not the panel `SNAME` field.

## [0.1.0] - 2026-07-05

### Added

- Initial Pentair IntelliCenter PG3 Node Server plugin using `pyintellicenter>=0.1.20`.
- Local TCP/WebSocket connection with mDNS discovery, push-based NotifyList updates, and automatic reconnect.
- IoX child nodes for circuits, bodies, lights, light shows, pumps, pump circuits, chemistry, heaters, climate, sensors, covers, schedules, and system status.
- Profile v0.1.0 with UOM 25 index drivers for connection state, errors, heat modes, light effects, and cover position.
- Python 3.13 version check in `install.sh`.
- Unit tests for node factory, attribute mapping, and light effects.
