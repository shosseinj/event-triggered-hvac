"""Communication versus tracking error in a sampled thermal feedback loop."""

import numpy as np
import pandas as pd
from figure import OUT, TEAL, RUST, INK, GRAY, plt, save

DT = 5 / 60
N = 7 * 24 * 12
SET = 24.0


def inputs(seed):
    rng = np.random.default_rng(seed)
    hours = np.arange(N) * DT
    outdoor = 29 + 6 * np.sin(2 * np.pi * (hours - 9) / 24)
    occupied = (hours % 24 > 8) & (hours % 24 < 18)
    gains = 0.4 + occupied * np.repeat(rng.uniform(0.8, 3.6, N // 12), 12)
    noise = rng.normal(0, 0.025, N)
    return outdoor, gains, noise, rng.random(N)


def simulate(seed, kind, setting, loss=0.1):
    outside, gains, noise, draw = inputs(seed)
    if kind not in ["periodic", "delta", "innovation"]:
        raise ValueError(kind)
    actual = SET
    estimate = SET
    previous = SET
    age = 0
    out = []
    for i, (weather, q, v, p) in enumerate(zip(outside, gains, noise, draw)):
        sample = actual + v
        age += 1
        if kind == "periodic":
            send = i % setting == 0
        else:
            compare = previous if kind == "delta" else estimate
            send = abs(sample - compare) >= setting or age >= 12
        delivered = send and p >= loss
        # The sender maintains the same state as the receiver through acknowledgements.
        if delivered:
            estimate = previous = sample
            age = 0
        expected_gain = 2.2 if 8 < i * DT % 24 < 18 else 0.4
        power = np.clip(
            ((weather - SET) / 2 + expected_gain + 8 * (estimate - SET)) / 3, 0, 4.0
        )
        actual += DT * ((weather - actual) / 2 + q - 3 * power) / 3.4
        estimate += DT * ((weather - estimate) / 2 + expected_gain - 3 * power) / 3.4
        out.append([i * DT, actual, estimate, power, send, delivered, age])
    return pd.DataFrame(
        out, columns=["hour", "room", "estimate", "kW", "sent", "received", "age"]
    )


def summarize(df):
    dev = abs(df.room - SET)
    return (
        df.sent.mean(),
        df.received.mean(),
        df.kW.sum() * DT,
        dev.mean(),
        dev.quantile(0.95),
        df.age.max() * 5,
    )


def main():
    rows = []
    for kind in ["periodic", "delta", "innovation"]:
        for setting in (
            [1, 3, 6, 12] if kind == "periodic" else [0.05, 0.10, 0.15, 0.25]
        ):
            for loss in [0, 0.10, 0.30]:
                for seed in range(8):
                    rows.append(
                        [
                            kind,
                            setting,
                            loss,
                            seed,
                            *summarize(simulate(seed, kind, setting, loss)),
                        ]
                    )
    data = pd.DataFrame(
        rows,
        columns=[
            "trigger",
            "setting",
            "loss",
            "seed",
            "tx_rate",
            "rx_rate",
            "energy_kWh",
            "mae_C",
            "p95_C",
            "max_age_min",
        ],
    )
    data.to_csv(OUT / "runs.csv", index=False)
    agg = data.groupby(["loss", "trigger", "setting"]).mean().drop(columns="seed")
    agg.to_csv(OUT / "summary.csv")
    print(agg.loc[0.1].round(4))
    fig, axes = plt.subplots(1, 3, figsize=(9.2, 3.25), sharey=True)
    for ax, loss in zip(axes, [0, 0.1, 0.3]):
        for kind, color, marker in [
            ("periodic", GRAY, "o"),
            ("delta", RUST, "^"),
            ("innovation", TEAL, "s"),
        ]:
            v = agg.loc[(loss, kind)].sort_values("tx_rate")
            ax.plot(
                100 * v.tx_rate, v.p95_C, marker=marker, color=color, label=kind, lw=1.4
            )
        ax.set(
            xlim=(0, 104),
            xlabel="Attempts per 100 samples",
            title=f"{loss:.0%} packet loss",
        )
    axes[0].set_ylabel("95th percentile |error| (°C)")
    axes[1].legend(ncol=3, loc="lower center", bbox_to_anchor=(0.5, 1.13))
    save(fig)
    simulate(0, "innovation", 0.15).to_csv(
        OUT / "example.csv", index=False, float_format="%.5f"
    )


if __name__ == "__main__":
    main()
