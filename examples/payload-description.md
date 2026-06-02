# Payload Description

The SDM630MCT-LoRaWAN device sends measurement data as hexadecimal payloads. The payload formatter converts raw bytes into readable electrical measurements.

## General decoding idea

1. Ignore protocol header bytes.
2. Ignore the final CRC bytes.
3. Split the remaining payload into 4-byte blocks.
4. Decode each block as an IEEE 754 floating-point value.
5. Map each value to the configured measurement list.
6. Send the resulting JSON to Node-RED, InfluxDB, and Grafana.

## Byte order

The project used Big Endian decoding for float values.

Example:

```text
0x12345678 -> [0x12, 0x34, 0x56, 0x78]
```

For Modbus CRC16 generation, the CRC is appended in Little Endian order.

## Example normalized fields

| Field | Unit | Description |
|---|---|---|
| l1_current | A | Current in phase L1 |
| l2_current | A | Current in phase L2 |
| l3_current | A | Current in phase L3 |
| total_current | A | Total current |
| l1_2_voltage | V | Voltage between L1 and L2 |
| l3_1_voltage | V | Voltage between L3 and L1 |
| total_kwh | kWh | Total active energy |
| total_kvarh | kvarh | Total reactive energy |
