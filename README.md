# Event-triggered temperature reporting for HVAC control

With 10% simulated packet loss, a prediction-based trigger attempted to send 12.5% of readings. Reporting every third sample sent 33.3%. The 95th-percentile tracking errors were 0.175 °C and 0.181 °C respectively.

[Simulation](study.py) · [Transmission and reception rates](results/summary.csv) · [Individual weeks](results/runs.csv)

![Each point averages eight simulated weeks. Moving left reduces transmission attempts. Lower points track 24 °C more closely.](results/figure.svg)

*Each point averages eight simulated weeks. Moving left reduces transmission attempts. Lower points track 24 °C more closely.*

## Feedback simulation  ·  288 week-long runs

At five-minute intervals a sensor compares the measured temperature with either its last delivered reading or the receiver’s predicted state. Both event rules retry after an hour without success. Four settings per rule and four periodic schedules face identical weather, gain, noise and packet-loss draws for each seed.

| At 10% packet loss | Attempts | Delivered | 95th pct. error |
|:---|---:|---:|---:|
| Every sample | 100.0% | 89.4% | 0.146 °C |
| Every third sample | 33.3% | 29.6% | 0.181 °C |
| Last reading, 0.10 °C | 12.7% | 11.4% | 0.233 °C |
| Prediction, 0.10 °C | 12.5% | 11.2% | 0.175 °C |

## Why a prediction changes the result

The receiver can anticipate the effect of its own cooling command. Reporting departures from that prediction makes better use of a similar packet budget in this simulation. Cooling demand stays near 213 kWh per week. The principal saving is in transmissions.

The plant has thermal resistance 2 K/kW, capacitance 3.4 kWh/K and cooling coefficient of performance 3. The controller combines outdoor and internal-gain feedforward with proportional feedback, limited to 4 kW. Actual occupied gains vary hourly. The controller uses a fixed occupied estimate.

The [trial records](results/runs.csv) include maximum message age and cooling energy. [Aggregate results](results/summary.csv) average per-week percentiles. Attempt and delivery percentages both use all sample instants as denominator. The sender assumes reliable acknowledgements and an identical predictor. Radio energy, burst losses, delays and acknowledgement traffic are outside this model.

## Reproduce the results

Run from the repository root in a fresh Python 3.12 environment. The bundled inputs and fixed random seeds allow offline execution after installation.

```bash
python -m pip install -r requirements.txt
python study.py
python -m unittest -v
```

The scripts overwrite the generated files in [results](results/). Set `PRINT_FIGURES` to an existing directory to export additional PDF and PNG copies.
