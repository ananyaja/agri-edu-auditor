%%writefile /content/agri-edu-auditor/precision_ag/README.md
# precision_ag

Practical sensor-and-irrigation logging module focused on applied farming decisions and auditable data.

| Stage | Physical Variable | Typical Sensor | Fault / Drift to Quarantine |
|---|---|---|---|
| 1. Air / Canopy | Temperature & Humidity | DHT22 / BME280 / SHT31 | Out-of-range spikes, condensation drift |
| 2. Root Zone | Soil Moisture | Capacitive probe | Uncalibrated raw values, disconnect |
| 3. Water Quality | pH & EC | Analog pH / TDS module | Probe drift, missing temp compensation |
| 4. Actuation | Pump / Valve | Relay + pump or solenoid | Dry-run / stuck state |
| 5. Flow Check | Flow Rate | Hall-effect flow sensor | `irrigate_on` with `flow_rate == 0.0` |

- **Accounting rule:** `Total = Clean + Quarantined` (`validate_readings.py`).
- **Scope:** Educational, non-commercial validation practice using sample fixtures until live telemetry is attached.

## Run

```bash
python3 precision_ag/validate_readings.py
```


