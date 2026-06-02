# ⚡ Eastron SDM630MCT-LoRaWAN Energy Monitoring System

Industrial IoT energy-monitoring platform built with **LoRaWAN**, **The Things Network (TTN)**, **Node-RED**, **InfluxDB**, and **Grafana**.

This project demonstrates a complete end-to-end telemetry pipeline for collecting, processing, storing, and visualizing electrical measurements from an **Eastron SDM630MCT-LoRaWAN** three-phase energy meter.

---

## Overview

The system enables real-time monitoring of electrical parameters such as:

* Voltage
* Current
* Total Current
* Active Energy (kWh)
* Reactive Energy (kVARh)
* Frequency

Measurements are transmitted through a LoRaWAN network, processed by Node-RED, stored in InfluxDB, and visualized through Grafana dashboards.

---

## Architecture

```mermaid
flowchart LR

    Meter["Eastron SDM630MCT-LoRaWAN"]
    Gateway["LoRaWAN Gateway"]
    TTN["The Things Network (TTN)"]
    NodeRED["Node-RED"]
    Influx["InfluxDB"]
    Grafana["Grafana"]

    Meter -->|Telemetry Uplinks| Gateway
    Gateway -->|LoRaWAN| TTN
    TTN -->|Webhook JSON| NodeRED
    NodeRED -->|Processed Measurements| Influx
    Influx -->|Time-Series Queries| Grafana

    TTN -. Configuration Downlinks .-> Meter
```

### Data Pipeline

```text
Energy Meter
    ↓
LoRaWAN Gateway
    ↓
The Things Network (TTN)
    ↓
Webhook
    ↓
Node-RED
    ↓
InfluxDB
    ↓
Grafana Dashboard
```

---

## Repository Structure

```text
eastron-lorawan-energy-monitoring/
├── README.md
├── LICENSE
├── .gitignore
│
├── docs/
│   └── MEMORIA_PRACTICAS.pdf
│
├── images/
│   ├── ttn-configuration.png
│   ├── node-red-flow.png
│   ├── influxdb-data-explorer.png
│   └── grafana-dashboard.png
│
├── examples/
│   ├── sample-uplink.json
│   ├── sample-downlinks.md
│   └── payload-description.md
│
└── notes/
    ├── lessons-learned.md
    └── future-improvements.md
```

---

## Technology Stack

| Component                 | Purpose                        |
| ------------------------- | ------------------------------ |
| Eastron SDM630MCT-LoRaWAN | Three-phase energy meter       |
| LoRaWAN Gateway           | Packet forwarding              |
| The Things Network (TTN)  | LoRaWAN network server         |
| Node-RED                  | Data processing and automation |
| InfluxDB                  | Time-series database           |
| Grafana                   | Monitoring dashboards          |
| Ngrok                     | Development webhook tunnel     |

---

## Highlights

* Industrial IoT energy-monitoring solution
* Long-range LoRaWAN communication
* Real-time telemetry acquisition
* TTN uplink and downlink integration
* Payload decoding and processing
* Node-RED automation workflow
* InfluxDB time-series storage
* Grafana dashboards and analytics
* Modbus CRC16 validation
* End-to-end telemetry architecture

---

## Screenshots

### TTN Configuration

![TTN Configuration](images/ttn-configuration.png)

### Node-RED Flow

![Node-RED Flow](images/node-red-flow.png)

### InfluxDB Data Explorer

![InfluxDB Data Explorer](images/influxdb-data-explorer.png)

### Grafana Dashboard

![Grafana Dashboard](images/grafana-dashboard.png)

---

## Telemetry Workflow

1. The Eastron energy meter captures electrical measurements.
2. Measurements are transmitted through LoRaWAN.
3. The LoRaWAN Gateway forwards packets to TTN.
4. TTN decodes payloads and triggers webhooks.
5. Node-RED receives and validates telemetry.
6. Data is transformed into structured measurements.
7. InfluxDB stores the measurements as time-series data.
8. Grafana visualizes the information through dashboards.

---

## Example Measurements

The platform was configured to monitor:

| Parameter       | Unit  |
| --------------- | ----- |
| Voltage         | V     |
| Current         | A     |
| Total Current   | A     |
| Active Energy   | kWh   |
| Reactive Energy | kVARh |
| Frequency       | Hz    |

---

## Engineering Challenges

### Data Type Validation

InfluxDB requires numerical values for aggregation and analytics. Incoming payload fields were validated and converted to floating-point values before storage.

### LoRaWAN Downlink Configuration

The SDM630MCT-LoRaWAN meter requires Modbus-based downlink commands to configure:

* Batch size
* Transmission interval
* Active registers
* Device parameters

Correct byte ordering and CRC generation were essential for reliable communication.

### Reliable Connectivity

During development, TTN communicated with a local Node-RED instance through ngrok. Tunnel expiration and connectivity limitations required additional validation and automation.

### Dashboard Design

Grafana dashboards were designed to display electrical measurements clearly while maintaining proper units, legends, and time-series structure.

---

## Lessons Learned

* LoRaWAN payloads require strict formatting.
* CRC validation is critical in Modbus communication.
* Node-RED significantly simplifies IoT integrations.
* Time-series databases require consistent field types.
* Dashboard design is as important as data collection.
* Proper validation prevents telemetry corruption.

---

## Future Improvements

* Docker Compose deployment
* MQTT integration
* Alerting via Telegram and Email
* Multiple meter support
* Grafana dashboard versioning
* Node-RED flow versioning
* VPS or cloud deployment
* Remote device management
* Automatic provisioning of new devices

---

## Security Considerations

Before publishing any IoT project:

* Remove TTN API keys
* Remove InfluxDB tokens
* Remove Grafana credentials
* Remove active webhook URLs
* Remove ngrok public endpoints
* Rotate any exposed credentials

This repository is intended as a public engineering case study and should not contain active production secrets.

---

## Project Context

This project was developed as part of a university internship focused on:

* Internet of Things (IoT)
* LoRaWAN Networks
* Telemetry Systems
* Industrial Monitoring
* Data Visualization

The repository serves as technical documentation and a portfolio project demonstrating the implementation of a complete Industrial IoT telemetry stack.

---

## Authors

**Zoel Arias Manchón**

**Kevin Pérez Antonaki**

July 2025

---

## License

Released under the MIT License.
