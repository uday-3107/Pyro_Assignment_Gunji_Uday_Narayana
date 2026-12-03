"""Q13-14: OTA delivery-slot analysis and TBCD encode/decode."""
import matplotlib
matplotlib.use("Agg")  # save the chart without opening a window
import matplotlib.pyplot as plt
import pandas as pd

CSV = "ota_report_sample.csv"
LABELS = ["0-5 min", "5-10 min", "10-15 min", "15-60 min", "over 60 min"]
EDGES = [0, 300, 600, 900, 3600, float("inf")]  # seconds; slot = [lo, hi)


def load(path):
    df = pd.read_csv(path, dtype={"TIMSI": str})
    # errors="coerce": bad or empty timestamps become NaT instead of crashing
    for col in ("CDT", "MDT"):
        df[col] = pd.to_datetime(df[col], errors="coerce")
    return df


def delivery_times(df):
    """First CDT to last MDT per TIMSI, delivered rows only."""
    ok = df[(df["DLR_STATUS"] == "DELIVERED") & df["MDT"].notna() & df["CDT"].notna()]
    g = ok.groupby("TIMSI").agg(first_cdt=("CDT", "min"), last_mdt=("MDT", "max"))
    g["seconds"] = (g["last_mdt"] - g["first_cdt"]).dt.total_seconds()
    g["minutes"] = (g["seconds"] / 60).round(2)
    return g


def slot_table(g):
    slots = pd.cut(g["seconds"], bins=EDGES, labels=LABELS, right=False)
    t = slots.value_counts().reindex(LABELS).fillna(0).astype(int).to_frame("timsi_count")
    total = t["timsi_count"].sum()
    t["pct"] = (100 * t["timsi_count"] / total).round(2) if total else 0.0
    t["cum_pct"] = (100 * t["timsi_count"].cumsum() / total).round(2) if total else 0.0
    return t


def plot(t, out="ota_slots.png"):
    ax = t["pct"].plot(kind="bar", rot=0, figsize=(7, 4), color="#3b7dd8")
    ax.set_ylabel("% of delivered TIMSIs")
    ax.set_xlabel("Delivery time slot")
    ax.set_title("OTA delivery time distribution")
    for i, v in enumerate(t["pct"]):
        ax.text(i, v + 0.5, f"{v:.1f}%", ha="center")
    plt.tight_layout()
    plt.savefig(out, dpi=150)
    plt.close()


def decode_tbcd(hex_string):
    """'00 01 01 21 43 65 87 F9' -> '001010123456789'"""
    data = bytes.fromhex(hex_string.replace(" ", ""))
    digits = []
    for b in data:
        for nib in (b & 0x0F, b >> 4):  # low nibble first (nibbles are swapped)
            if nib == 0xF:  # filler
                continue
            if nib > 9:
                raise ValueError(f"invalid TBCD nibble: {nib:X}")
            digits.append(str(nib))
    return "".join(digits)


def encode_tbcd(digits):
    """'001010123456789' -> '00 01 01 21 43 65 87 F9'"""
    if not digits.isdigit():
        raise ValueError("digits only")
    if len(digits) % 2:
        digits += "F"  # pad odd length with filler
    out = []
    for i in range(0, len(digits), 2):
        lo, hi = digits[i], digits[i + 1]
        out.append(f"{hi}{lo}".upper())  # swap: second digit becomes high nibble
    return " ".join(out)


if __name__ == "__main__":
    df = load(CSV)
    g = delivery_times(df)
    print(g[["seconds", "minutes"]], "\n")
    t = slot_table(g)
    print(t, "\n")
    failed = df[(df["DLR_STATUS"] != "DELIVERED") | df["MDT"].isna()]["TIMSI"].unique()
    print("Not delivered:", [x for x in failed if x not in g.index])
    plot(t)
    assert decode_tbcd("00 01 01 21 43 65 87 F9") == "001010123456789"
    assert encode_tbcd("001010123456789") == "00 01 01 21 43 65 87 F9"
    assert decode_tbcd(encode_tbcd("12345")) == "12345"
    print("TBCD tests passed")
