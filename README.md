<div align="center">

# Eastron SDM630MCT-LoRaWAN · Energy Monitoring

**A three-phase energy meter in a switchboard, and the whole path its readings take
to a dashboard — over LoRaWAN, in both directions.**

![LoRaWAN EU868](https://img.shields.io/badge/LoRaWAN-EU868-E8B339?style=flat-square)
![The Things Network v3](https://img.shields.io/badge/The_Things_Network-v3-3C6DF0?style=flat-square)
![Node-RED](https://img.shields.io/badge/Node--RED-flow-8F0000?style=flat-square&logo=nodered&logoColor=white)
![InfluxDB](https://img.shields.io/badge/InfluxDB-time_series-22ADF6?style=flat-square&logo=influxdb&logoColor=white)
![Grafana](https://img.shields.io/badge/Grafana-dashboards-F46800?style=flat-square&logo=grafana&logoColor=white)
![Modbus RTU CRC16](https://img.shields.io/badge/Modbus_RTU-CRC16-6E7681?style=flat-square)
![license MIT](https://img.shields.io/badge/license-MIT-2A3340?style=flat-square)

**English** · [Español](README.es.md)

</div>

---

## At a glance

|  |  |
| --- | --- |
| **What it is** | An end-to-end IIoT telemetry chain built on real commercial hardware, not a simulation: measure in the switchboard, transmit over long-range radio, store as a time series, read it on a dashboard. |
| **The one idea** | The link works **both ways**. Uplinks carry the readings; downlinks carry Modbus commands that reconfigure the meter itself — which batch size, which interval, which of its registers it reports. |
| **The sharp edge** | A downlink with a bad CRC16 is **discarded in silence**. No error, no NAK, no log — the meter simply behaves as if nothing arrived. Every configuration frame has to be right the first time. |
| **Built with** | Eastron SDM630MCT-LoRaWAN · LoRaWAN EU868 · The Things Network v3 · Node-RED · InfluxDB · Grafana |
| **What it reports** | 8 parameters per batch, one batch every 5 minutes |
| **Context** | Built during a university placement in IoT and industrial telemetry, July 2025 |

**Contents** — [Topology](#topology) · [Architecture](#architecture) ·
[Configuring the meter](#configuring-the-meter-by-downlink) ·
[From reading to dashboard](#from-reading-to-dashboard) ·
[Published parameters](#published-parameters) ·
[Engineering notes](#engineering-notes) · [Screenshots](#screenshots) ·
[Repository layout](#repository-layout) · [Security](#security)

**Start here** — [Payload format](examples/payload-description.md) ·
[Sample downlinks](examples/sample-downlinks.md) ·
[Sample uplink](examples/sample-uplink.json) ·
[Lessons learned](notes/lessons-learned.md) ·
[Future improvements](notes/future-improvements.md) ·
[Placement report (PDF)](docs/MEMORIA_PRACTICAS.pdf)

---

## Topology

Two paths across the same radio link. Readings travel up; configuration travels down.

```mermaid
flowchart LR
    subgraph FIELD["Switchboard"]
        M["<b>Eastron SDM630MCT</b><br/>three-phase meter<br/><i>integrated LoRaWAN module</i>"]
    end

    subgraph RADIO["Radio · EU868"]
        GW["LoRaWAN gateway<br/>868 MHz"]
    end

    subgraph CLOUD["Network and processing"]
        TTN["The Things Network v3<br/>network server · payload decoder"]
        NR["Node-RED<br/>HTTP webhook · type validation"]
    end

    subgraph DATA["Storage and display"]
        DB[("InfluxDB<br/>time series")]
        GR["Grafana<br/>dashboards"]
    end

    M -->|"uplink · 8 readings / 5 min"| GW
    GW --> TTN
    TTN -->|webhook| NR
    NR -->|"validated floats"| DB
    DB --> GR

    TTN -.->|"downlink · Modbus + CRC16"| GW
    GW -.-> M

    classDef meter fill:#2b2010,stroke:#b8860b,color:#f7f0e0
    class M meter
```

| Stage | What it does |
| --- | --- |
| Eastron SDM630MCT-LoRaWAN | Measures in the switchboard and transmits through its built-in LoRaWAN module |
| LoRaWAN gateway | Forwards the radio packets (EU868, 868 MHz) to TTN |
| The Things Network v3 | Network server; decodes the payload and fires the webhook |
| Node-RED | Receives the HTTP webhook, validates types and casts to `float` |
| InfluxDB | Stores each parameter as a numeric field in a time series |
| Grafana | Queries InfluxDB and plots the series in real time |

During development TTN reached a local Node-RED through an **ngrok** tunnel. That is a
development detail, not part of the design: the tunnel expiring is what forced the extra
validation described further down.

---

## Architecture

![System architecture](images/architecture-diagram.png)

The image is not a stray screenshot — [tools/generar-diagrama.py](tools/generar-diagrama.py)
draws it, so it can be corrected and regenerated rather than redone by hand:

```bash
pip install pillow
python tools/generar-diagrama.py
```

---

## Configuring the meter by downlink

This is the part that took the real work. The SDM630MCT-LoRaWAN is configured with
**Modbus commands sent as a downlink** — batch size, transmission interval, which
registers are active, device parameters. Byte order has to be respected and every frame
needs a valid **CRC16**.

The failure mode is the difficult one: a bad CRC produces **no error at all**.

```mermaid
flowchart TD
    A["Build the Modbus frame<br/>register 0xFE02 · big-endian"] --> B["Append CRC16"]
    B --> C["Queue as a downlink in TTN"]
    C --> D["Gateway transmits in the RX window"]
    D --> E{"Does the meter's<br/>CRC16 match?"}
    E -->|no| F["<b>Discarded in silence</b><br/><i>no error, no NAK, no log</i>"]
    E -->|yes| G["Configuration applied<br/>batch · interval · active registers"]
    G --> H["The next uplink reports<br/>with the new settings"]

    classDef bad fill:#2b1414,stroke:#d0432e,color:#f7e6e6
    class F bad
```

The only way to know a downlink worked is to watch the uplink that follows it. Reference
frames are in [examples/sample-downlinks.md](examples/sample-downlinks.md) — check each
one against the official manual before sending it to a real meter.

---

## From reading to dashboard

```mermaid
sequenceDiagram
    participant M as Meter
    participant G as Gateway
    participant T as TTN
    participant N as Node-RED
    participant I as InfluxDB
    participant D as Grafana

    M->>G: LoRaWAN uplink · batch of 8 readings
    G->>T: forwards the radio packet
    T->>T: decodes the payload
    T->>N: HTTP webhook
    N->>N: validate types, cast to float
    Note over N: a malformed value is rejected here,<br/>not written to the series
    N->>I: structured measurements
    D->>I: query
    I-->>D: time series
```

InfluxDB needs numeric values to aggregate. The fields arriving in the payload are
validated and cast to floating point before being stored, so a malformed value — or one
that arrives as a string — cannot corrupt the series.

---

## Published parameters

The eight parameters enabled on the meter through the configuration downlink
(register `0xFE02`):

| Field | Unit | Description |
| --- | --- | --- |
| `l1_current` | A | L1 phase current |
| `l2_current` | A | L2 phase current |
| `l3_current` | A | L3 phase current |
| `total_current` | A | Total current |
| `l1_2_voltage` | V | Voltage between L1 and L2 |
| `l3_1_voltage` | V | Voltage between L3 and L1 |
| `total_kwh` | kWh | Total active energy |
| `total_kvarh` | kvarh | Total reactive energy |

> The meter exposes considerably more — frequency, active and reactive power per phase,
> power factor. Enabling them is a matter of extending the `0xFE02` configuration frame;
> this installation settled on these eight.

Full decoding detail in [examples/payload-description.md](examples/payload-description.md).

---

## Engineering notes

**Type validation.** Covered above: the cast to `float` happens before the write, so the
time series cannot be poisoned by a bad reading.

**Stable connectivity.** The ngrok tunnel expiring, and its connection limits, forced
extra validation and automation so the chain would not break silently mid-run.

**Dashboard design.** The Grafana panels were built so the electrical quantities read at
a glance: correct units, clear legends, well-structured series. A dashboard is only
useful if the number is understood without thinking about it.

**What it took to learn**

- LoRaWAN payloads demand a strict format.
- CRC validation is critical in Modbus communication.
- Node-RED enormously simplifies IoT integrations.
- Time-series databases need consistent field types.
- Designing the dashboard matters as much as collecting the data.
- Good validation is what keeps telemetry from being corrupted.

Longer version in [notes/lessons-learned.md](notes/lessons-learned.md).

---

## Screenshots

| | |
| --- | --- |
| **TTN configuration** | ![TTN configuration](images/ttn-configuration.png) |
| **Node-RED flow** | ![Node-RED flow](images/node-red-flow.png) |
| **InfluxDB data explorer** | ![InfluxDB data explorer](images/influxdb-data-explorer.png) |
| **Grafana dashboard** | ![Grafana dashboard](images/grafana-dashboard.png) |

---

## Repository layout

```text
eastron-lorawan-energy-monitoring/
├── docs/
│   └── MEMORIA_PRACTICAS.pdf        placement report
├── images/
│   ├── architecture-diagram.png     generated by tools/generar-diagrama.py
│   ├── ttn-configuration.png
│   ├── node-red-flow.png
│   ├── influxdb-data-explorer.png
│   └── grafana-dashboard.png
├── examples/
│   ├── sample-uplink.json           a decoded uplink
│   ├── sample-downlinks.md          Modbus configuration commands
│   └── payload-description.md       payload format and decoding
├── notes/
│   ├── lessons-learned.md
│   └── future-improvements.md
└── tools/
    └── generar-diagrama.py          draws the architecture diagram
```

---

## What is still open

- Docker Compose deployment.
- MQTT integration.
- Telegram and email alerting.
- Support for several meters.
- Versioning the Grafana and Node-RED flows.
- VPS or cloud deployment.
- Remote device management and automatic provisioning.

Detailed list in [notes/future-improvements.md](notes/future-improvements.md).

---

## Security

Before publishing any IoT project, strip TTN API keys, InfluxDB tokens, Grafana
credentials, live webhook URLs and ngrok endpoints, and rotate anything that was
exposed. This repository is a public case study and carries no live production secrets.

The downlinks in [examples/sample-downlinks.md](examples/sample-downlinks.md) are
reference material. Check every command against the equipment's official manual before
sending it to a real meter.

---

## Context

Built during a university placement focused on the Internet of Things, LoRaWAN networks,
telemetry systems, industrial monitoring and data visualisation. The repository doubles
as technical documentation and as a portfolio piece for a complete IIoT telemetry chain.

**Zoel Arias Manchón** — July 2025 · MIT licence, see [LICENSE](LICENSE).
