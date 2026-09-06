<div align="center">

# Eastron SDM630MCT-LoRaWAN · Monitorización energética

**Un contador trifásico en un cuadro eléctrico, y todo el camino que recorren sus
medidas hasta un cuadro de mando — por LoRaWAN, en los dos sentidos.**

![LoRaWAN EU868](https://img.shields.io/badge/LoRaWAN-EU868-E8B339?style=flat-square)
![The Things Network v3](https://img.shields.io/badge/The_Things_Network-v3-3C6DF0?style=flat-square)
![Node-RED](https://img.shields.io/badge/Node--RED-flujo-8F0000?style=flat-square&logo=nodered&logoColor=white)
![InfluxDB](https://img.shields.io/badge/InfluxDB-series_temporales-22ADF6?style=flat-square&logo=influxdb&logoColor=white)
![Grafana](https://img.shields.io/badge/Grafana-cuadros_de_mando-F46800?style=flat-square&logo=grafana&logoColor=white)
![Modbus RTU CRC16](https://img.shields.io/badge/Modbus_RTU-CRC16-6E7681?style=flat-square)
![licencia MIT](https://img.shields.io/badge/licencia-MIT-2A3340?style=flat-square)

[English](README.md) · **Español**

</div>

---

## De un vistazo

|  |  |
| --- | --- |
| **Qué es** | Una cadena de telemetría IIoT completa sobre hardware comercial real, no simulado: medir en el cuadro, transmitir por radio de largo alcance, almacenar como serie temporal y leerlo en un cuadro de mando. |
| **La idea central** | El enlace funciona en **los dos sentidos**. Los uplinks llevan las medidas; los downlinks llevan comandos Modbus que reconfiguran el propio contador — qué tamaño de lote, qué intervalo, qué registros suyos reporta. |
| **El filo** | Un downlink con el CRC16 mal se **descarta en silencio**. Sin error, sin NAK, sin traza — el contador se comporta como si no hubiera llegado nada. Cada trama de configuración tiene que estar bien a la primera. |
| **Construido con** | Eastron SDM630MCT-LoRaWAN · LoRaWAN EU868 · The Things Network v3 · Node-RED · InfluxDB · Grafana |
| **Qué publica** | 8 parámetros por lote, un lote cada 5 minutos |
| **Contexto** | Prácticas universitarias de IoT y telemetría industrial, julio de 2025 |

**Contenido** — [Topología](#topología) · [Arquitectura](#arquitectura) ·
[Configurar el contador](#configurar-el-contador-por-downlink) ·
[De la medida al cuadro de mando](#de-la-medida-al-cuadro-de-mando) ·
[Parámetros publicados](#parámetros-publicados) ·
[Notas de ingeniería](#notas-de-ingeniería) · [Capturas](#capturas) ·
[Estructura del repositorio](#estructura-del-repositorio) · [Seguridad](#seguridad)

**Por dónde empezar** — [Formato del payload](examples/payload-description.md) ·
[Downlinks de ejemplo](examples/sample-downlinks.md) ·
[Uplink de ejemplo](examples/sample-uplink.json) ·
[Lecciones aprendidas](notes/lessons-learned.md) ·
[Mejoras futuras](notes/future-improvements.md) ·
[Memoria de prácticas (PDF)](docs/MEMORIA_PRACTICAS.pdf)

---

## Topología

Dos caminos sobre el mismo enlace de radio. Las medidas suben; la configuración baja.

```mermaid
flowchart LR
    subgraph FIELD["Cuadro eléctrico"]
        M["<b>Eastron SDM630MCT</b><br/>contador trifásico<br/><i>módulo LoRaWAN integrado</i>"]
    end

    subgraph RADIO["Radio · EU868"]
        GW["Gateway LoRaWAN<br/>868 MHz"]
    end

    subgraph CLOUD["Red y procesado"]
        TTN["The Things Network v3<br/>servidor de red · decodificador"]
        NR["Node-RED<br/>webhook HTTP · validación de tipos"]
    end

    subgraph DATA["Almacenamiento y visualización"]
        DB[("InfluxDB<br/>serie temporal")]
        GR["Grafana<br/>cuadros de mando"]
    end

    M -->|"uplink · 8 medidas / 5 min"| GW
    GW --> TTN
    TTN -->|webhook| NR
    NR -->|"floats validados"| DB
    DB --> GR

    TTN -.->|"downlink · Modbus + CRC16"| GW
    GW -.-> M

    classDef meter fill:#2b2010,stroke:#b8860b,color:#f7f0e0
    class M meter
```

| Etapa | Qué hace |
| --- | --- |
| Eastron SDM630MCT-LoRaWAN | Mide en el cuadro y transmite por su módulo LoRaWAN integrado |
| Gateway LoRaWAN | Reenvía los paquetes de radio (EU868, 868 MHz) hacia TTN |
| The Things Network v3 | Servidor de red; decodifica el payload y dispara el webhook |
| Node-RED | Recibe el webhook HTTP, valida los tipos y convierte a `float` |
| InfluxDB | Guarda cada parámetro como campo numérico en serie temporal |
| Grafana | Consulta InfluxDB y representa las series en tiempo real |

Durante el desarrollo, TTN alcanzaba una instancia local de Node-RED por un túnel
**ngrok**. Es un detalle de desarrollo, no parte del diseño: que el túnel caducara es lo
que obligó a la validación extra que se describe más abajo.

---

## Arquitectura

![Arquitectura del sistema](images/architecture-diagram.png)

La imagen no es una captura suelta — la dibuja
[tools/generar-diagrama.py](tools/generar-diagrama.py), así que se puede corregir y
regenerar en vez de rehacerla a mano:

```bash
pip install pillow
python tools/generar-diagrama.py
```

---

## Configurar el contador por downlink

Esta es la parte que exigió trabajo de verdad. El SDM630MCT-LoRaWAN se configura con
**comandos Modbus enviados como downlink** — tamaño de lote, intervalo de transmisión,
registros activos, parámetros del dispositivo. Hay que respetar el orden de bytes y cada
trama necesita un **CRC16** válido.

El modo de fallo es el difícil: un CRC mal calculado **no produce ningún error**.

```mermaid
flowchart TD
    A["Construir la trama Modbus<br/>registro 0xFE02 · big-endian"] --> B["Añadir el CRC16"]
    B --> C["Encolar como downlink en TTN"]
    C --> D["El gateway transmite en la ventana RX"]
    D --> E{"¿Cuadra el CRC16<br/>que calcula el contador?"}
    E -->|no| F["<b>Descartado en silencio</b><br/><i>sin error, sin NAK, sin traza</i>"]
    E -->|sí| G["Configuración aplicada<br/>lote · intervalo · registros activos"]
    G --> H["El siguiente uplink reporta<br/>con los ajustes nuevos"]

    classDef bad fill:#2b1414,stroke:#d0432e,color:#f7e6e6
    class F bad
```

La única forma de saber que un downlink funcionó es mirar el uplink siguiente. Las tramas
de referencia están en [examples/sample-downlinks.md](examples/sample-downlinks.md) —
contrasta cada una con el manual oficial antes de enviarla a un contador real.

---

## De la medida al cuadro de mando

```mermaid
sequenceDiagram
    participant M as Contador
    participant G as Gateway
    participant T as TTN
    participant N as Node-RED
    participant I as InfluxDB
    participant D as Grafana

    M->>G: uplink LoRaWAN · lote de 8 medidas
    G->>T: reenvía el paquete de radio
    T->>T: decodifica el payload
    T->>N: webhook HTTP
    N->>N: valida tipos, convierte a float
    Note over N: un valor mal formado se rechaza aquí,<br/>no llega a escribirse en la serie
    N->>I: medidas estructuradas
    D->>I: consulta
    I-->>D: serie temporal
```

InfluxDB necesita valores numéricos para agregar. Los campos que llegan en el payload se
validan y se convierten a coma flotante antes de almacenarse, de forma que un valor mal
formado — o recibido como cadena — no pueda corromper la serie.

---

## Parámetros publicados

Los ocho parámetros activados en el contador mediante el downlink de configuración
(registro `0xFE02`):

| Campo | Unidad | Descripción |
| --- | --- | --- |
| `l1_current` | A | Intensidad de la fase L1 |
| `l2_current` | A | Intensidad de la fase L2 |
| `l3_current` | A | Intensidad de la fase L3 |
| `total_current` | A | Intensidad total |
| `l1_2_voltage` | V | Tensión entre L1 y L2 |
| `l3_1_voltage` | V | Tensión entre L3 y L1 |
| `total_kwh` | kWh | Energía activa total |
| `total_kvarh` | kvarh | Energía reactiva total |

> El contador expone bastantes más magnitudes — frecuencia, potencia activa y reactiva
> por fase, factor de potencia. Activarlas es cuestión de ampliar la trama de
> configuración del registro `0xFE02`; en este montaje se dejaron estas ocho.

Detalle completo de la decodificación en
[examples/payload-description.md](examples/payload-description.md).

---

## Notas de ingeniería

**Validación de tipos.** Ya arriba: la conversión a `float` ocurre antes de escribir, así
que la serie temporal no puede envenenarse con una medida mala.

**Conectividad estable.** La caducidad del túnel ngrok, y sus límites de conexión,
obligaron a añadir validación y automatización extra para que la cadena no se rompiera en
silencio a mitad de ejecución.

**Diseño del cuadro de mando.** Los paneles de Grafana se construyeron para que las
magnitudes eléctricas se lean de un vistazo: unidades correctas, leyendas claras y series
bien estructuradas. Un cuadro de mando solo sirve si el dato se entiende sin pensarlo.

**Lo que enseñó**

- Los payloads LoRaWAN exigen un formato estricto.
- La validación CRC es crítica en la comunicación Modbus.
- Node-RED simplifica muchísimo las integraciones IoT.
- Las bases de series temporales necesitan tipos de campo consistentes.
- Diseñar el cuadro de mando importa tanto como recoger el dato.
- Una buena validación es lo que evita corromper la telemetría.

Versión ampliada en [notes/lessons-learned.md](notes/lessons-learned.md).

---

## Capturas

| | |
| --- | --- |
| **Configuración en TTN** | ![Configuración en TTN](images/ttn-configuration.png) |
| **Flujo de Node-RED** | ![Flujo de Node-RED](images/node-red-flow.png) |
| **Explorador de datos de InfluxDB** | ![Explorador de datos de InfluxDB](images/influxdb-data-explorer.png) |
| **Cuadro de mando de Grafana** | ![Cuadro de mando de Grafana](images/grafana-dashboard.png) |

---

## Estructura del repositorio

```text
eastron-lorawan-energy-monitoring/
├── docs/
│   └── MEMORIA_PRACTICAS.pdf        memoria de prácticas
├── images/
│   ├── architecture-diagram.png     lo genera tools/generar-diagrama.py
│   ├── ttn-configuration.png
│   ├── node-red-flow.png
│   ├── influxdb-data-explorer.png
│   └── grafana-dashboard.png
├── examples/
│   ├── sample-uplink.json           un uplink decodificado
│   ├── sample-downlinks.md          comandos Modbus de configuración
│   └── payload-description.md       formato y decodificación del payload
├── notes/
│   ├── lessons-learned.md
│   └── future-improvements.md
└── tools/
    └── generar-diagrama.py          dibuja el diagrama de arquitectura
```

---

## Lo que queda abierto

- Despliegue con Docker Compose.
- Integración por MQTT.
- Alertas por Telegram y correo.
- Soporte para varios contadores.
- Versionado de los flujos de Grafana y Node-RED.
- Despliegue en VPS o en la nube.
- Gestión remota de dispositivos y aprovisionamiento automático.

Lista detallada en [notes/future-improvements.md](notes/future-improvements.md).

---

## Seguridad

Antes de publicar cualquier proyecto IoT conviene eliminar claves de API de TTN, tokens
de InfluxDB, credenciales de Grafana, URLs de webhook activas y endpoints de ngrok, y
rotar cualquier secreto que haya quedado expuesto. Este repositorio es un caso de estudio
público y no contiene secretos de producción activos.

Los downlinks de [examples/sample-downlinks.md](examples/sample-downlinks.md) son
material de referencia. Contrasta cada comando con el manual oficial del equipo antes de
enviarlo a un contador real.

---

## Contexto

Desarrollado durante unas prácticas universitarias centradas en Internet de las Cosas,
redes LoRaWAN, sistemas de telemetría, monitorización industrial y visualización de
datos. El repositorio funciona a la vez como documentación técnica y como proyecto de
portfolio de una cadena de telemetría IIoT completa.

**Zoel Arias Manchón** — julio de 2025 · Licencia MIT, ver [LICENSE](LICENSE).
