# Pentair IntelliCenter — Configuration

## Prerequisites

- **Python 3.12 or newer** on the PG3 / eisy host.
- IntelliCenter on the same LAN as PG3 (or routed without blocking TCP 6681).
- Assign a **static IP** or DHCP reservation to the IntelliCenter.

## Custom Configuration Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `host` | `192.168.1.100` | IntelliCenter IP address. Required unless `auto_discover` finds a unit. |
| `transport` | `tcp` | `tcp` (port 6681) or `websocket` (port 6680). TCP is recommended. |
| `auto_discover` | `true` | Ask Plugins to browse mDNS for IntelliCenter when `host` is unset or placeholder. The browse takes about 10 seconds. |
| `keepalive_interval` | `90` | Keepalive query interval in seconds (30–300). |
| `reconnect_delay` | `30` | Initial reconnect delay in seconds (10–120). |
| `enable_schedules` | `false` | Create IoX nodes for IntelliCenter schedules (usually leave disabled). |
| `change_node_names` | `true` | Use IntelliCenter equipment names for IoX node names. |

## Setup steps

1. Find your IntelliCenter IP (router DHCP list, Pentair app → System Information, or panel display).
2. Set **host** to that IP (or rely on **auto_discover**).
3. Save configuration and restart the Node Server.
4. On the **IntelliCenter Controller** node, run **Discover** to create equipment child nodes.

## Controller node

| Status | Meaning |
|--------|---------|
| **Connection Status** | Disconnected / Connected / Connecting / Failed |
| **Device Count** | Number of child equipment nodes |
| **Panel Version** | IntelliCenter software version (major) |
| **Error** | OK / Failed / Offline / Timeout |

Commands: **Query**, **Discover**.

## Equipment nodes

Child nodes are created automatically from your pool configuration. Node addresses match IntelliCenter object names (e.g. `c0003`). Pool and Spa body-selector circuits are folded into the body nodes (`b1101`, `b1202` on this panel). Internal `X00xx` circuits, the freeze pseudo-circuit, and placeholder `_CFEA` are omitted. Built-in **All Lights On** / **All Lights Off** (`a111`, `a110`) are commands: **Turn On** runs the action.

### Circuits and features

- **Status** — Off / On
- Commands: Turn On, Turn Off, Query
- **All Lights On** / **All Lights Off** — **Turn On** runs the panel action. These nodes do not stay On.

### Bodies (pool/spa)

- **Status**, **Last Temp**, **Heat Setpoint**, **Heat Mode**, **Cool Setpoint**
- Commands: Turn On, Turn Off, Set Heat Mode, Set Heat Setpoint
- **Turn On** / **Turn Off** command the matching Pool or Spa circuit. Those circuits are not listed as separate nodes.

### Lights

- **Status**, **Light Effect** (Party, Romance, Caribbean, …)
- Commands: Turn On, Turn Off, Set Light Effect

### Troubleshooting

**Connection Status stays Failed**

- Verify IP: TCP port 6681 on the panel
- Confirm PG3 and IntelliCenter are on the same subnet/VLAN
- Power-cycle the IntelliCenter and retry

**No child nodes after Discover**

- Check PG3 logs for connection errors
- Run **Discover** again after the Connection Status shows Connected
- Reload after changing pool equipment in IntelliCenter

**mDNS discovery finds nothing**

- Set **host** manually and set **auto_discover** to `false`
- Ensure multicast/mDNS is not blocked between the eisy and the panel
- Discovery uses the Plugins Bonjour browse (`_http._tcp`, then `_pentair._tcp`). Check the Node Server log for `Browsing _http._tcp`

## Manual test checklist

- [ ] Controller shows Connected
- [ ] Pool/spa body toggles on/off
- [ ] Light effect changes (Set Light Effect)
- [ ] Pump RPM/GPM readings update without polling
- [ ] Reconnect after IntelliCenter power cycle
