# Lessons Learned

## Technical lessons

- LoRaWAN downlinks require exact formatting.
- Modbus CRC16 and byte order must be handled carefully.
- InfluxDB field types matter: values should be stored as numbers, not strings.
- Node-RED is useful for rapid IoT prototyping and integration.
- Grafana dashboards become more readable when units and field names are standardized.

## Project lessons

- Export Node-RED flows regularly.
- Save payload formatter code in Git from the beginning.
- Export Grafana dashboards as JSON.
- Document TTN configuration steps with screenshots.
- Never publish credentials, tokens, API keys, or active device identifiers.
