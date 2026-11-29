import html

import pandas as pd
import streamlit as st

import state
import story

res = st.session_state.res
soma = state.somantha_final()
W = res["winners"]
v = state.ver()
hb = v["hb"]
h = lambda x: html.escape(str(x))
K = res["kinds"].set_index("kind")
R = res["ranking"].set_index("kind")
reason = res["first_reason"].set_index("kind").reason

if soma is None:
    story.page(9, "Somantha's final-frame results are not in data/interim/funnel_results/final_frame/, so there is "
                  "nothing to compare yet.", tone="warn")
    st.stop()

dec = soma["decision"]["decision"]
cand = soma["candidates"]
s_name = {"data science": "Data science"}.get(dec.get("candidate"), str(dec.get("candidate")).title())
s_level = dec.get("level", "bachelor")


def ours(kind: str) -> str:
    """Our status for one subject kind under the current rules, in plain words."""
    if kind not in K.index:
        return "not in our data"
    x = K.loc[kind]
    if kind in R.index and bool(x.eligible):
        return f"rank {int(R.loc[kind, 'rank'])}, topic coverage {x.coverage:.0%}"
    return f"{reason.get(kind, 'not eligible')}"


def hb_line(kind: str) -> str:
    if hb is None or kind not in set(hb.kind):
        return "handbook test not run"
    g = hb[hb.kind == kind]
    ok = int(g.passes.sum())
    return "handbook test " + " / ".join(f"{o:.0%}" for o in g.overlap) + f": {ok} of {len(g)} pass"


same = W.get("BA") == "Datenwissenschaft, Data Science"
answer = (f"<p>Somantha's final frame recommends a <b>{h(s_name.lower())} {h(s_level)}</b> (about "
          f"{dec.get('first-years', 0):.0f} first-years, {dec.get('new to OTH', 0):.0f} new to OTH) and no master. "
          f"The cross-check, under the current rules, puts <b>{h(W.get('BA'))}</b> first for the bachelor and "
          f"<b>{h(W.get('MA'))}</b> for the master.</p>"
          "<p>Both analyses find cybersecurity inside the 40-80 % band on real handbooks (Somantha 58-77 %, ours "
          "60-74 %). The one real difference: Somantha also requires a suitable existing EMI lecturer for every module, and "
          "cybersecurity fails that on one compulsory 5-ECTS IT-law module per handbook. That condition is the open "
          "question for the supervisor.</p>")
story.page(9, answer, tone="good" if same else "info",
           how=[("person", "Two analyses, same brief", "Same agreed goals and public data, built independently."),
                ("call_split", "Different readings of the rules", "Lecturer test per module vs topic coverage; which handbooks."),
                ("handshake", "Where they agree is evidence", "Where they differ, the reason is named below.")])

story.section("Side by side")
st.markdown(story.cards([
    dict(icon="person", title="Somantha's final frame", tone="info",
         body="824 kinds of programme from all German offers; top 20 checked module by module against real handbooks; "
              "every module needs a suitable existing EMI lecturer; 40-80 % against all EMI modules.",
         meta=f"Bachelor: <b>{h(s_name)}</b>, the only passer of the top 20 (rank 18), narrow<br>"
              "Master: none checked (no complete public handbooks)<br>Person check: dropped"),
    dict(icon="hub", title="This cross-check", tone="info",
         body="663 official subjects; six weighted criteria with Monte Carlo; strict 40-80 % (handbook test where it ran, "
              "otherwise topic coverage) and at most 80 % from one EMI programme; subjects OTH already runs removed; verified by a 2,000-rule sweep and handbook tests.",
         meta=f"Bachelor: <b>{h(W.get('BA'))}</b><br>Master: <b>{h(W.get('MA'))}</b><br>Human spot check: pending (Christmas break)"),
], cols=2), unsafe_allow_html=True)

story.section("The subjects both analyses looked at", "Somantha's verdict on top, ours below.")


def s_row(name_part: str):
    m = cand[cand.name.str.contains(name_part, case=False, na=False)]
    return None if m.empty else m.iloc[0]


items = []
for label, part, kind in [("Cybersecurity bachelor", "Cyber Security", "IT-Sicherheit | BA"),
                          ("Informatik bachelor", "informatik", "Informatik | BA"),
                          ("Data science bachelor", "data science", "Datenwissenschaft, Data Science | BA")]:
    r = s_row(part)
    if r is None:
        continue
    passed = bool(r.passes)
    s_txt = (f"rank {int(r['gate order'])}" + (" (control, outside the top 20)" if bool(r.control) else "")
             + f", overlap {r['overlap (min-max)']}, {r['first-years']:.0f} first-years")
    items.append(dict(icon="school", title=label, tone="ok" if passed else "bad",
                      stamps=[(f"Somantha: {'passes' if passed else 'fails'}", "ok" if passed else "bad")],
                      body=h(s_txt) + ("" if passed else f"<br>{h(r.reason)}"),
                      meta=f"Cross-check: {h(ours(kind))}<br>{h(hb_line(kind))}"))
st.markdown(story.cards(items, cols=3), unsafe_allow_html=True)

story.section("Why the answers differ", "Three readings of the agreed rules decide it.")
st.markdown(story.cards([
    dict(icon="gavel", title="Lecturer for every module", tone="warn",
         body="Somantha: every module needs a suitable existing EMI lecturer, no hired lecturers. Cybersecurity fails "
              "only on one compulsory 5-ECTS IT-law module; with up to 10 ECTS hired it would pass and lead his ranking "
              "(first in 92 % of draws). The cross-check does not test lecturers per module."),
    dict(icon="percent", title="Where the 40-80 % is measured", tone="warn",
         body="Somantha: credit overlap on real handbooks. Cross-check: the same where a handbook test ran (since 29 Nov), "
              "otherwise topic coverage, which can be 20-30 points off (IT-Sicherheit: 91 % topics vs 61-74 % credits; "
              "Medientechnik: 68 % topics vs 81-83 % credits)."),
    dict(icon="menu_book", title="Which handbooks", tone="warn",
         body="Informatik lands on opposite sides of 80 %: 77-78 % for Somantha, 81-82 % for us, from different "
              "reference handbooks and elective counting. It is borderline in both."),
], cols=3), unsafe_allow_html=True)

story.section("Somantha's top 20, as checked", "Final frame, 28 Nov.")
items = []
for _, r in cand.sort_values("gate order").iterrows():
    tone = "ok" if r.passes else ("info" if str(r.reason).startswith("not checked") else "bad")
    items.append(dict(icon="school", title=f"{int(r['gate order'])}. {str(r['name']).split(';')[0].strip().title()} ({r.level})",
                      tone=tone, body=h(r.reason)))
st.markdown(story.cards(items, cols=4), unsafe_allow_html=True)

with story.details("Show the numbers"):
    st.dataframe(cand[["gate order", "name", "level", "control", "passes", "reason", "overlap (min-max)",
                       "largest share from one programme", "first-years", "new to OTH", "new teaching ECTS (min-max)"]],
                 hide_index=True, width="stretch")
    st.caption(f"Source: Somantha's branch soma/funnel, results/final_frame (decision stamp "
               f"{soma['decision'].get('stamp', {}).get('commit', '?')}). Variants he reports: "
               + "; ".join(f"{k}: {', '.join(x.split(';')[0] for x in v) or 'no passer'}"
                           for k, v in soma['decision'].get('passers by variant', {}).items()))

story.next_chapter(9)
