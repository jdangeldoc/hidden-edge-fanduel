import argparse, pandas as pd
from lineup_rules import make_lineups

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--players", default="players_today.csv")
    ap.add_argument("--k", type=int, default=10)
    ap.add_argument("--cap", type=int, default=60000)
    ap.add_argument("--cap_target", type=int, default=300)
    ap.add_argument("--out", default="lineups_top10.csv")
    ap.add_argument("--dedupe", action="store_true")
    args = ap.parse_args()

    df = pd.read_csv(args.players)
    out = make_lineups(df, k=args.k, cap=args.cap, cap_target=args.cap_target, dedupe=args.dedupe)
    if out.empty:
        raise SystemExit("No valid lineups under cap — ensure players_external.csv has enough QB/RB/WR/TE/DST.")
    out.to_csv(args.out, index=False)
    print(f"Wrote {args.out} ({len(out)} lineups)")

if __name__ == "__main__":
    main()
