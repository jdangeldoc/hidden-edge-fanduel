import itertools, pandas as pd

SLOTS = ["QB","RB1","RB2","WR1","WR2","WR3","TE","FLEX","DST"]

def make_lineups(players_df: pd.DataFrame, k: int, cap: int, cap_target: int | None, dedupe: bool = True) -> pd.DataFrame:
    df = players_df.copy()
    QB  = df[df.pos=="QB"].to_dict("records")
    RB  = df[df.pos=="RB"].to_dict("records")
    WR  = df[df.pos=="WR"].to_dict("records")
    TE  = df[df.pos=="TE"].to_dict("records")
    DST = df[df.pos=="DST"].to_dict("records")

    rows = []
    for qb in QB:
        for rb2 in itertools.combinations(RB, 2):
            for wr3 in itertools.combinations(WR, 3):
                for te in TE:
                    used = {qb["player"], te["player"], rb2[0]["player"], rb2[1]["player"],
                            wr3[0]["player"], wr3[1]["player"], wr3[2]["player"]}
                    flex_pool = [p for p in (RB+WR+TE) if p["player"] not in used]
                    for flex in flex_pool:
                        for dst in DST:
                            roster = [qb, rb2[0], rb2[1], wr3[0], wr3[1], wr3[2], te, flex, dst]
                            salary = sum(p["salary"] for p in roster)
                            if salary > cap: 
                                continue
                            if cap_target is not None and (cap - salary) > cap_target:
                                continue
                            proj = sum(p["adj_projection"] for p in roster)
                            names = tuple(sorted(p["player"] for p in roster))
                            rows.append((proj, cap - salary, names, roster, salary))

    seen, out = set(), []
    for proj, delta, names, roster, salary in sorted(rows, key=lambda x: (-x[0], x[1])):
        if dedupe and names in seen:
            continue
        seen.add(names)
        rec = {"Salary": salary, "Adj_Proj": round(proj,3), "Cap_Delta": delta}
        for s, p in zip(SLOTS, roster):
            rec[s] = p["player"]
        out.append(rec)
        if len(out) >= k:
            break

    return pd.DataFrame(out)
