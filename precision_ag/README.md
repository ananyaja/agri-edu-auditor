# precision_ag

Practical sensor-and-irrigation logging module focused on applied farming decisions and auditable data.

## Scope

Educational, non-commercial validation sandbox for testing telemetry contracts and fault rules. Current rows in `readings.csv` are sample fixtures—not live hardware feeds or agronomic guarantees.

| Stage | Physical Variable | Typical Sensor | Fault / Drift to Quarantine |
|---|---|---|---|
| 1. Air / Canopy | Temperature & Humidity | DHT22 / BME280 / SHT31 | Out-of-range spikes, condensation drift |
| 2. Root Zone | Soil Moisture | Capacitive probe | Uncalibrated raw values, disconnect |
| 3. Water Quality | pH & EC | Analog pH / TDS module | Probe drift, missing temp compensation |
| 4. Actuation | Pump / Valve | Relay + pump or solenoid | Dry-run / stuck state |
| 5. Flow Check | Flow Rate | Hall-effect flow sensor | `irrigate_on` with `flow_rate == 0.0` |

## Key Takeaways

- **Accounting beats silent drops:** `validate_readings.py` enforces `Total = Clean + Quarantined` so spikes and disconnects stay auditable.
- **Tie sensors to decisions:** Only add probes when they answer a real watering, shading, or line-check question.
- **Keep raw inputs as strings:** Validate ranges and fault states before casting or aggregating.

## Run

```bash
python3 precision_ag/validate_readings.py
