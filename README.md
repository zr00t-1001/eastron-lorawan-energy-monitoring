# Eastron SDM630MCT-LoRaWAN Energy Monitoring System

Industrial IoT energy-monitoring project using an Eastron SDM630MCT-LoRaWAN three-phase energy meter, The Things Network (TTN), Node-RED, InfluxDB, and Grafana.

The project demonstrates an end-to-end telemetry pipeline: electrical measurements are collected from the energy meter, transmitted through LoRaWAN, processed in Node-RED, stored as time-series data in InfluxDB, and visualized in Grafana dashboards.

> Note: this repository is mainly a documentation and case-study repository. The original Node-RED flows, payload formatter source files, and Grafana dashboard exports were not preserved, but the full project report, architecture, examples, and technical notes are included.

---

## System Architecture

![Architecture diagram](images/architecture-diagram.png)

```text
Eastron SDM630MCT-LoRaWAN
        |
        v
LoRaWAN Gateway
        |
        v
The Things Network (TTN)
        |
        v
TTN Webhook
        |
        v
Node-RED
        |
        v
InfluxDB
        |
        v
Grafana Dashboard
```

---

## Repository Structure

```text
eastron-lorawan-energy-monitoring/
├── README.md
├── LICENSE
├── .gitignore
├── docs/
│   └── MEMORIA_PRACTICAS.pdf
├── images/
│   ├── architecture-diagram.png
│   ├── ttn-configuration.png
│   ├── node-red-flow.png
│   ├── influxdb-data-explorer.png
│   └── grafana-dashboard.png
├── examples/
│   ├── sample-uplink.json
│   ├── sample-downlinks.md
│   └── payload-description.md
└── notes/
    ├── lessons-learned.md
    └── future-improvements.md
```

---

## Technologies Used

| Component | Purpose |
|---|---|
| Eastron SDM630MCT-LoRaWAN | Three-phase electrical energy meter |
| LoRaWAN Gateway | Receives device radio packets and forwards them to TTN |
| The Things Network | LoRaWAN network server and application integration platform |
| Node-RED | Flow-based processing and transformation layer |
| InfluxDB | Time-series database for electrical measurements |
| Grafana | Dashboarding and visualization platform |
| Ngrok | Temporary development tunnel for exposing local Node-RED webhook |

---

## Features

- Real-time energy monitoring
- LoRaWAN long-range wireless communication
- TTN integration using uplinks and downlinks
- Payload decoding from hexadecimal data
- Node-RED webhook ingestion and data transformation
- InfluxDB time-series storage
- Grafana dashboard visualization
- Modbus CRC16-based downlink configuration

---

## Monitored Parameters

The system was designed to monitor electrical variables such as:

- Line voltages
- Phase currents
- Total current
- Active energy in kWh
- Reactive energy in kvarh
- Frequency

---

## Data Flow

1. The Eastron SDM630MCT-LoRaWAN meter measures electrical parameters.
2. Data is transmitted using LoRaWAN.
3. A LoRaWAN gateway forwards the packets to TTN.
4. TTN applies a payload formatter and exposes the decoded data.
5. A TTN webhook forwards the uplink message to Node-RED.
6. Node-RED validates, maps, and converts the fields to numeric values.
7. InfluxDB stores the data in the `iot-data` bucket.
8. Grafana reads from InfluxDB and displays real-time dashboards.

---

## Screenshots

### TTN Configuration

![TTN configuration](images/ttn-configuration.png)

### Node-RED Flow

![Node-RED flow](images/node-red-flow.png)

### InfluxDB Data Explorer

![InfluxDB Data Explorer](images/influxdb-data-explorer.png)

### Grafana Dashboard

![Grafana dashboard](images/grafana-dashboard.png)

---

## Example Payloads and Downlinks

The `examples/` folder contains:

- `sample-uplink.json`: representative decoded uplink structure.
- `sample-downlinks.md`: example downlink commands used to configure the meter.
- `payload-description.md`: explanation of the payload format, byte order, and fields.

---

## Main Challenges

- Ensuring InfluxDB stored values as numeric fields instead of strings.
- Correctly formatting LoRaWAN downlinks for the SDM630MCT-LoRaWAN meter.
- Handling Modbus CRC16 generation and byte order.
- Dealing with temporary ngrok tunnel expiration during testing.
- Creating useful Grafana dashboards with correct units and field names.

---

## Security Notice

Before publishing any IoT project, always remove or rotate:

- TTN API keys
- InfluxDB tokens
- Grafana credentials
- Device EUIs or private device identifiers
- Public webhook URLs
- Ngrok URLs

This repository should be treated as a public case study and should not include active production credentials.

---

## Future Improvements

- Replace ngrok with a permanent cloud deployment or VPS.
- Export and version-control Node-RED flows.
- Export and version-control Grafana dashboards as JSON.
- Add Docker Compose for Node-RED, InfluxDB, and Grafana.
- Add alerting through Grafana, Node-RED, Telegram, or email.
- Add multiple-meter support.
- Add MQTT-based ingestion.

---

## Authors

- Zoel Arias Manchón
- Kevin Pérez Antonaki

University internship project, July 2025.

---

## License

This project is released under the MIT License. See [LICENSE](LICENSE).
