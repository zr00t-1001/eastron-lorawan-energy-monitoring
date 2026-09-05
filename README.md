<div align="center">

# ⚡ Eastron SDM630MCT-LoRaWAN · Monitorización energética

**Plataforma de IoT industrial** — un contador trifásico Eastron SDM630MCT que envía
telemetría eléctrica por **LoRaWAN**, de extremo a extremo: del cuadro eléctrico al cuadro de mando.

![LoRaWAN](https://img.shields.io/badge/LoRaWAN-EU868-E8B339?style=flat-square)
![TTN](https://img.shields.io/badge/The%20Things%20Network-v3-3C6DF0?style=flat-square)
![Node-RED](https://img.shields.io/badge/Node--RED-flujo-8F0000?style=flat-square&logo=nodered&logoColor=white)
![InfluxDB](https://img.shields.io/badge/InfluxDB-series%20temporales-22ADF6?style=flat-square&logo=influxdb&logoColor=white)
![Grafana](https://img.shields.io/badge/Grafana-cuadros%20de%20mando-F46800?style=flat-square&logo=grafana&logoColor=white)
![Modbus](https://img.shields.io/badge/Modbus%20RTU-CRC16-6E7681?style=flat-square)
![Licencia](https://img.shields.io/badge/licencia-MIT-2A3340?style=flat-square)

</div>

---

![Arquitectura del sistema](images/architecture-diagram.png)

---

## Resumen

Cadena de telemetría completa para capturar, procesar, almacenar y visualizar medidas
eléctricas de un contador trifásico **Eastron SDM630MCT-LoRaWAN**. Las medidas viajan por
LoRaWAN, se decodifican en TTN, se procesan en Node-RED, se guardan en InfluxDB y se
representan en Grafana. En sentido contrario, el contador se configura con **downlinks
Modbus**.

El contador emite en lotes de 8 medidas con un intervalo de envío de 5 minutos, según la
configuración aplicada por downlink.

**Por dónde empezar:**
[Formato del payload](examples/payload-description.md) ·
[Downlinks de ejemplo](examples/sample-downlinks.md) ·
[Uplink de ejemplo](examples/sample-uplink.json) ·
[Lecciones aprendidas](notes/lessons-learned.md) ·
[Mejoras futuras](notes/future-improvements.md) ·
[Memoria de prácticas (PDF)](docs/MEMORIA_PRACTICAS.pdf)

---

## Lo que resuelve

- Monitorización energética industrial con hardware comercial real, no simulado.
- Comunicación LoRaWAN de largo alcance en los dos sentidos: uplinks y downlinks.
- Adquisición de telemetría en tiempo real y decodificación del payload.
- Flujo de automatización en Node-RED con validación de tipos.
- Almacenamiento en serie temporal (InfluxDB) y analítica visual (Grafana).
- **Validación CRC16 Modbus** en los comandos de configuración.
- Arquitectura documentada de principio a fin como caso de estudio de ingeniería.

---

## Retos de ingeniería

Las partes del proyecto que exigieron resolver problemas de verdad.

### Configuración por downlink Modbus

El SDM630MCT-LoRaWAN se configura mediante **comandos Modbus enviados como downlink**
(tamaño de lote, intervalo de transmisión, registros activos, parámetros del dispositivo).
Para que la comunicación funcione hay que respetar el **orden de bytes** y calcular un
**CRC16** válido en cada trama: si el CRC falla, el contador ignora el downlink en
silencio, sin devolver ningún error.

### Validación de tipos de dato

InfluxDB necesita valores numéricos para agregar y analizar. Los campos que llegan en el
payload se validan y se convierten a coma flotante antes de almacenarse, de forma que un
valor mal formado o recibido como cadena no corrompa la serie temporal.

### Conectividad estable

Durante el desarrollo, TTN alcanzaba una instancia local de Node-RED a través de un túnel
**ngrok**. La caducidad del túnel y los límites de conexión obligaron a añadir validación y
automatización extra para que la cadena no se rompiera.

### Diseño del cuadro de mando

Los paneles de Grafana se construyeron para que las magnitudes eléctricas se lean de un
vistazo: unidades correctas, leyendas claras y series bien estructuradas. Un cuadro de
mando solo sirve si el dato se entiende sin pensarlo.

---

## Arquitectura

El diagrama de arriba resume la cadena completa. En texto:

**Contador → gateway LoRaWAN → TTN → Node-RED → InfluxDB → Grafana**, con un camino de
retorno **TTN → gateway → contador** para los downlinks de configuración.

| Etapa                     | Qué hace                                                       |
| ------------------------- | -------------------------------------------------------------- |
| Eastron SDM630MCT-LoRaWAN | Mide en el cuadro y transmite por su módulo LoRaWAN integrado   |
| Gateway LoRaWAN           | Reenvía los paquetes de radio (banda EU868, 868 MHz) hacia TTN  |
| The Things Network (v3)   | Servidor de red; decodifica el payload y dispara el webhook     |
| Node-RED                  | Recibe el webhook HTTP, valida los tipos y convierte a `float`  |
| InfluxDB                  | Guarda cada parámetro como campo numérico en serie temporal     |
| Grafana                   | Consulta InfluxDB y representa las series en tiempo real        |

El diagrama no es una captura suelta: lo dibuja
[tools/generar-diagrama.py](tools/generar-diagrama.py), así que se puede corregir y volver
a generar sin partir de cero.

```bash
pip install pillow
python tools/generar-diagrama.py
```

---

## Stack tecnológico

| Componente                | Función                                |
| ------------------------- | -------------------------------------- |
| Eastron SDM630MCT-LoRaWAN | Contador de energía trifásico          |
| Gateway LoRaWAN           | Reenvío de paquetes                    |
| The Things Network (TTN)  | Servidor de red LoRaWAN                |
| Node-RED                  | Procesado de datos y automatización    |
| InfluxDB                  | Base de datos de series temporales     |
| Grafana                   | Cuadros de mando y monitorización      |
| ngrok                     | Túnel de webhook durante el desarrollo |

---

## Parámetros publicados

Los ocho parámetros activados en el contador mediante el downlink de configuración
(registro `0xFE02`):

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

> El contador expone bastantes más magnitudes (frecuencia, potencia activa y reactiva por
> fase, factor de potencia…). Activarlas es cuestión de ampliar la trama de configuración
> del registro `0xFE02`; en este montaje se dejaron estas ocho.

Detalle completo de la decodificación en
[examples/payload-description.md](examples/payload-description.md).

---

## Flujo de la telemetría

1. El contador Eastron captura las medidas eléctricas.
2. Las medidas se transmiten por LoRaWAN.
3. El gateway reenvía los paquetes a TTN.
4. TTN decodifica el payload y dispara el webhook.
5. Node-RED recibe la telemetría y la valida.
6. Los datos se transforman en medidas estructuradas.
7. InfluxDB las almacena como serie temporal.
8. Grafana las representa en los cuadros de mando.

---

## Capturas

### Configuración en TTN
![Configuración en TTN](images/ttn-configuration.png)

### Flujo de Node-RED
![Flujo de Node-RED](images/node-red-flow.png)

### Explorador de datos de InfluxDB
![Explorador de datos de InfluxDB](images/influxdb-data-explorer.png)

### Cuadro de mando de Grafana
![Cuadro de mando de Grafana](images/grafana-dashboard.png)

---

## Estructura del repositorio

```text
eastron-lorawan-energy-monitoring/
├── README.md
├── LICENSE
├── .gitignore
├── docs/
│   └── MEMORIA_PRACTICAS.pdf        Memoria de prácticas
├── images/
│   ├── architecture-diagram.png     Diagrama de arquitectura
│   ├── ttn-configuration.png
│   ├── node-red-flow.png
│   ├── influxdb-data-explorer.png
│   └── grafana-dashboard.png
├── examples/
│   ├── sample-uplink.json           Uplink decodificado de ejemplo
│   ├── sample-downlinks.md          Comandos Modbus de configuración
│   └── payload-description.md       Formato y decodificación del payload
├── notes/
│   ├── lessons-learned.md           Lecciones aprendidas
│   └── future-improvements.md       Mejoras futuras
└── tools/
    └── generar-diagrama.py          Dibuja el diagrama de arquitectura
```

---

## Lecciones aprendidas

- Los payloads LoRaWAN exigen un formato estricto.
- La validación CRC es crítica en la comunicación Modbus.
- Node-RED simplifica muchísimo las integraciones IoT.
- Las bases de series temporales necesitan tipos de campo consistentes.
- Diseñar el cuadro de mando importa tanto como recoger el dato.
- Una buena validación evita corromper la telemetría.

Versión ampliada en [notes/lessons-learned.md](notes/lessons-learned.md).

---

## Mejoras futuras

- Despliegue con Docker Compose.
- Integración por MQTT.
- Alertas por Telegram y correo.
- Soporte para varios contadores.
- Versionado de los flujos de Grafana y Node-RED.
- Despliegue en VPS o en la nube.
- Gestión remota de dispositivos y aprovisionamiento automático.

Lista detallada en [notes/future-improvements.md](notes/future-improvements.md).

---

## Consideraciones de seguridad

Antes de publicar cualquier proyecto IoT conviene eliminar claves de API de TTN, tokens de
InfluxDB, credenciales de Grafana, URLs de webhook activas y endpoints de ngrok, y rotar
cualquier secreto que haya quedado expuesto. Este repositorio es un caso de estudio público
y no contiene secretos de producción activos.

Los downlinks de [examples/sample-downlinks.md](examples/sample-downlinks.md) son material
de referencia: contrasta cada comando con el manual oficial del equipo antes de enviarlo a
un contador real.

---

## Contexto del proyecto

Desarrollado durante unas prácticas universitarias centradas en Internet de las Cosas
(IoT), redes LoRaWAN, sistemas de telemetría, monitorización industrial y visualización de
datos. El repositorio funciona como documentación técnica y como proyecto de portfolio de
una cadena de telemetría IIoT completa.

---

## Autor

**Zoel Arias Manchón** — julio de 2025

## Licencia

Publicado bajo licencia MIT.
