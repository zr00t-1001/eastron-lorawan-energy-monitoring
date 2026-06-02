# Sample Downlinks

These are example downlink commands documented during the project. They are provided for educational reference only. Validate every command against the official device manual before sending it to real hardware.

## Authentication sequence

```text
010300180002440C:1
01100018000204447A0000C62C:1
0103000E0002A5C8:1
```

## Set batch size to 8

```text
0110FE120001020008BB2B:1
```

## Set sending interval to 5 minutes

```text
0110fe010001020005784d:1
```

## Configure active parameters

```text
0110FE02000F1E07030809050A2F32FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF98B:1
```

## Parameter references

| Code | Parameter |
|---|---|
| 07 | Current L1 |
| 03 | Voltage L1-L2 |
| 08 | Current L2 |
| 09 | Current L3 |
| 05 | Voltage L3-L1 |
| 0A | Total current |
| 2F | Total active energy (kWh) |
| 32 | Total reactive energy (kvarh) |
