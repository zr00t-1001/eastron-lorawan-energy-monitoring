# Lecciones aprendidas

## Lecciones técnicas

- Los downlinks LoRaWAN exigen un formato exacto: un byte de más o de menos y el comando se
  descarta.
- El CRC16 de Modbus y el orden de bytes hay que tratarlos con cuidado; un CRC mal
  calculado no devuelve error, simplemente no ocurre nada.
- Los tipos de campo de InfluxDB importan: los valores deben guardarse como números, nunca
  como cadenas, o la agregación deja de funcionar.
- Node-RED resulta muy útil para prototipar e integrar sistemas IoT con rapidez.
- Los cuadros de mando de Grafana se leen mucho mejor cuando las unidades y los nombres de
  campo están normalizados.

## Lecciones de proyecto

- Exportar los flujos de Node-RED con regularidad.
- Guardar en Git el código del payload formatter desde el primer día.
- Exportar los cuadros de mando de Grafana como JSON.
- Documentar con capturas los pasos de configuración de TTN.
- No publicar nunca credenciales, tokens, claves de API ni identificadores de dispositivos
  activos.
