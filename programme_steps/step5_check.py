"""Page for the check of the 10 links from programme to jobs by a person (RULES.md, section 15).

python -m programme_steps.step5_check page            builds the page from the links before the check, step5_check_texts.json and step5_check.html
python -m programme_steps.step5_check save <file>     the answers, results/step5_person_check.csv
"""
import json
import sys
from pathlib import Path

import pandas as pd

from .step1 import HERE, RES
from .step5 import TITLES

BEFORE = RES / "step5_before_check"
# The file has no name and the mark "NOT checked by a person" in every row. Soma wrote in the chat on 1 January 2027 that Soma checked the answers, and decided about the three changes there.
NAME, HOW = "Soma", "filled by an AI (Claude); Soma wrote in the chat that Soma checked the answers"
NOT_USED = {"Digital Engineering MA": "link not changed: close decision, so it counts as not sure (decided by Soma in the chat)"}
OUT = HERE.parent / "data" / "interim" / "programme_steps_step5" / "check.html"


def content() -> dict:
    """The texts of the page, with every job group and every job title checked against the official list."""
    x = json.loads((HERE / "step5_check_texts.json").read_text(encoding="utf-8"))
    links = pd.read_csv(BEFORE / "step5_links.csv", dtype={"job group": str})
    titles = pd.read_csv(TITLES, dtype=str).drop_duplicates("berufsbenennung").set_index("berufsbenennung")["kldb5"]
    for g, v in x["groups"].items():
        for de, _ in v["titles"]:
            code = titles[de]
            assert code[:3] == g and code[4] in "34", (g, de, code)
    for p in x["programmes"]:
        d = links[links.programme == p["name"]].sort_values("weight", ascending=False)
        p["now"] = [[r["job group"], round(100 * r["weight"])] for r in d.to_dict("records")]
        assert d["weight"].sum().round(6) == 1 and len(p["says"]) == 2
        assert not {g for g, _ in p["now"]} & {g for g, _ in p["more"]}, p["name"]
        assert {g for g, _ in p["now"] + p["more"]} <= set(x["groups"]), p["name"]
    ten = pd.read_csv(BEFORE / "step5_ten.csv")["programme"]
    assert sorted(ten) == sorted(p["name"] for p in x["programmes"])
    return x


def page() -> None:
    x = content()
    data = json.dumps(x, ensure_ascii=False).replace("</", "<\\/")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text((HERE / "step5_check.html").read_text(encoding="utf-8").replace("/*DATA*/", data), encoding="utf-8", newline="\n")
    print(len(x["programmes"]), "programmes,", sum(len(p["now"]) for p in x["programmes"]), "job groups in the links,", sum(len(p["more"]) for p in x["programmes"]), "others that could fit ->", OUT)


def save(file: str) -> None:
    """The file of the page: the answers, the link they give, and if this link is used."""
    d = pd.read_csv(file, encoding="utf-8-sig", dtype=str, keep_default_na=False)
    asked = [(p["name"], g) for p in content()["programmes"] for g, _ in p["now"] + p["more"]]
    assert list(zip(d["programme"], d["job group"])) == asked and d["answer"].isin(["yes", "no", "not sure"]).all() and d["finished"].eq("yes").all()
    old, new = d["in the link before %"].replace("0", ""), d["share in the new link %"]
    changed = (old != new).groupby(d["programme"]).transform("any")
    d["used in step 5"] = ["link not changed" if not c else NOT_USED.get(p, "link changed") for p, c in zip(d["programme"], changed)]
    d["mark in the file"], d["name"], d["how"] = d.pop("help of an AI"), NAME, HOW
    d.drop(columns=["finished", "other job"]).to_csv(RES / "step5_person_check.csv", index=False, encoding="utf-8", lineterminator="\n")
    (OUT.parent / "answers_as_received.csv").write_bytes(Path(file).read_bytes())
    print(len(d), "answers;", d.groupby("programme", sort=False)["used in step 5"].first().to_string())


if __name__ == "__main__":
    {"page": page, "save": save}[sys.argv[1]](*sys.argv[2:])
