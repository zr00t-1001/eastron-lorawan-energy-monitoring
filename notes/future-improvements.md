# Mejoras futuras

- Sustituir ngrok por un despliegue estable: VPS, Raspberry Pi o proxy inverso.
- Añadir Docker Compose para Node-RED, InfluxDB y Grafana.
- Añadir alertas automáticas por sobreintensidad, anomalías de tensión o ausencia de
  telemetría.
- Añadir MQTT como vía alternativa de ingesta.
- Dar soporte a varios contadores SDM630MCT-LoRaWAN.
- Exportar los cuadros de mando de Grafana como ficheros JSON versionados.
- Reconstruir y publicar el código fuente del payload formatter de TTN.
- Añadir pruebas de la decodificación del payload y de la generación del CRC16.
