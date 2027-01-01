"""Page for the check of the 10 links from programme to jobs by a person (RULES.md, section 15).

python -m programme_steps.step5_check page     builds the page from step5_links.csv, step5_check_texts.json and step5_check.html
"""
import json
import sys

import pandas as pd

from .step1 import HERE
from .step5 import TITLES

OUT = HERE.parent / "data" / "interim" / "programme_steps_step5" / "check.html"


def content() -> dict:
    """The texts of the page, with every job group and every job title checked against the official list."""
    x = json.loads((HERE / "step5_check_texts.json").read_text(encoding="utf-8"))
    links = pd.read_csv(HERE / "step5_links.csv", dtype={"job group": str})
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
    ten = pd.read_csv(HERE / "results" / "step5_ten.csv")["programme"]
    assert sorted(ten) == sorted(p["name"] for p in x["programmes"])
    return x


def page() -> None:
    x = content()
    data = json.dumps(x, ensure_ascii=False).replace("</", "<\\/")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text((HERE / "step5_check.html").read_text(encoding="utf-8").replace("/*DATA*/", data), encoding="utf-8", newline="\n")
    print(len(x["programmes"]), "programmes,", sum(len(p["now"]) for p in x["programmes"]), "job groups in the links,", sum(len(p["more"]) for p in x["programmes"]), "others that could fit ->", OUT)


if __name__ == "__main__":
    {"page": page}[sys.argv[1]]()
