import argparse, pandas as pd

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--projections", required=True)
    ap.add_argument("--injuries", choices=["sleeper","none"], default="none")
    ap.add_argument("--week", type=int, default=2)
    ap.add_argument("--out", default="players_today.csv")
    args = ap.parse_args()

    df = pd.read_csv(args.projections)
    required = {"player","team","pos","salary","baseline_proj","week"}
    missing = required - set(df.columns)
    if missing:
        raise SystemExit(f"Missing columns in projections CSV: {missing}")

    def mult(pos: str) -> float:
        return {"WR":1.05, "TE":1.03, "RB":1.02}.get(pos, 1.00)

    df["edge_multiplier"] = df["pos"].map(mult).fillna(1.00)
    df["adj_projection"] = (df["baseline_proj"] * df["edge_multiplier"]).round(3)
    df["phase"] = pd.cut(df["week"], bins=[0,4,12,18], labels=["early","mid","late"]).astype(str)

    out_cols = ["player","team","pos","salary","adj_projection","edge_multiplier","week","phase"]
    df[out_cols].to_csv(args.out, index=False)
    print(f"Wrote {args.out} ({len(df)} players)")

if __name__ == "__main__":
    main()
