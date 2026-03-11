import itertools, pandas as pd

def build_showdown_lineups(players_df, k=10, cap=60000, dedupe=True):
    rows, seen = [], set()
    pool = players_df.to_dict("records")
    for mvp in pool:
        others = [p for p in pool if p["player"] != mvp["player"]]
        for flex4 in itertools.combinations(others, 4):
            roster = [mvp] + list(flex4)
            salary = sum(p["salary"] for p in roster)
            if salary > cap:
                continue
            proj = mvp["adj_projection"] * 1.5 + sum(p["adj_projection"] for p in flex4)
            names = tuple(sorted(p["player"] for p in roster))
            if dedupe and names in seen:
                continue
            seen.add(names)
            rec = {"MVP": mvp["player"], "Salary": salary, "Adj_Proj": round(proj, 2)}
            for i, f in enumerate(flex4, start=1):
                rec[f"FLEX{i}"] = f["player"]
            rows.append(rec)
    rows.sort(key=lambda r: (-r["Adj_Proj"], r["Salary"]))
    return pd.DataFrame(rows[:k])

if __name__ == "__main__":
    df = pd.read_csv("players_showdown.csv")
    df["edge_multiplier"] = df["pos"].map({"WR":1.05,"TE":1.05,"RB":1.02,"K":1.01,"QB":1.00}).fillna(1.0)
    df["adj_projection"] = (df["baseline_proj"] * df["edge_multiplier"]).round(2)
    out = build_showdown_lineups(df, k=10)
    out.to_csv("lineups_showdown.csv", index=False)
    print("Wrote lineups_showdown.csv")
