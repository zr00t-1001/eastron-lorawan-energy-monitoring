# Formato del payload

El SDM630MCT-LoRaWAN envía las medidas como payloads hexadecimales. El *payload formatter*
de TTN convierte esos bytes en bruto en magnitudes eléctricas legibles.

## Idea general de la decodificación

1. Descartar los bytes de cabecera del protocolo.
2. Descartar los bytes finales del CRC.
3. Partir el resto del payload en bloques de 4 bytes.
4. Decodificar cada bloque como un número en coma flotante IEEE 754.
5. Asignar cada valor a la lista de medidas configurada.
6. Enviar el JSON resultante a Node-RED, InfluxDB y Grafana.

## Orden de bytes

El proyecto decodifica los valores en coma flotante en **big endian**.

Ejemplo:

```text
0x12345678 -> [0x12, 0x34, 0x56, 0x78]
```

Para el CRC16 de Modbus, en cambio, el CRC se añade al final en **little endian**.

## Campos normalizados

| Campo           | Unidad | Descripción              |
| --------------- | ------ | ------------------------ |
| `l1_current`    | A      | Intensidad de la fase L1 |
| `l2_current`    | A      | Intensidad de la fase L2 |
| `l3_current`    | A      | Intensidad de la fase L3 |
| `total_current` | A      | Intensidad total         |
| `l1_2_voltage`  | V      | Tensión entre L1 y L2    |
| `l3_1_voltage`  | V      | Tensión entre L3 y L1    |
| `total_kwh`     | kWh    | Energía activa total     |
| `total_kvarh`   | kvarh  | Energía reactiva total   |

El orden de los campos no es arbitrario: se corresponde con el orden de los códigos de
parámetro escritos en el registro `0xFE02`, documentado en
[sample-downlinks.md](sample-downlinks.md).
