# Downlinks de ejemplo

Comandos de downlink documentados durante el proyecto. Se incluyen únicamente como
referencia didáctica: **contrasta cada comando con el manual oficial del equipo antes de
enviarlo a un contador real.**

Todas las tramas son Modbus RTU (dirección de esclavo `01`, función `03` para leer y `10`
para escribir varios registros) con su CRC16 al final en orden little endian. El sufijo
`:1` indica el puerto LoRaWAN de destino.

## Secuencia de autenticación

```text
010300180002440C:1
01100018000204447A0000C62C:1
0103000E0002A5C8:1
```

## Fijar el tamaño de lote en 8

```text
0110FE120001020008BB2B:1
```

## Fijar el intervalo de envío en 5 minutos

```text
0110fe010001020005784d:1
```

## Configurar los parámetros activos

```text
0110FE02000F1E07030809050A2F32FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF98B:1
```

Escribe 15 registros (30 bytes) en `0xFE02`: los ocho códigos de parámetro seguidos de
relleno `FF`. El orden de los códigos determina el orden de los valores en el payload.

## Códigos de parámetro

| Código | Parámetro                    |
| ------ | ---------------------------- |
| `07`   | Intensidad L1                |
| `03`   | Tensión L1-L2                |
| `08`   | Intensidad L2                |
| `09`   | Intensidad L3                |
| `05`   | Tensión L3-L1                |
| `0A`   | Intensidad total             |
| `2F`   | Energía activa total (kWh)   |
| `32`   | Energía reactiva total (kvarh) |
