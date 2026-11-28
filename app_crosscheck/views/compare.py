import html

import pandas as pd
import streamlit as st

import state
import story

res = st.session_state.res
soma = state.somantha()
W = res["winners"]
h = lambda x: html.escape(str(x))

if soma is None:
    story.page(9, "Somantha's result files are not in data/interim/funnel_results/, so there is nothing to compare yet.", tone="warn")
    st.stop()

rk = soma["rank"]
top = rk[rk["set"] == rk["set"].iloc[0]].sort_values("central score", ascending=False).iloc[0]
soma_ba = state.SOMA_SUBJECT.get(int(top.type), str(top.type))
same_ba = soma_ba == W.get("BA")
answer = ("<p>Both analyses put <b>computer science</b> and <b>cyber security</b> at the top of the bachelor list.</p>"
          + (f"<p>Under the current rules they also agree on the bachelor pick, <b>{h(soma_ba)}</b>; our handbook test "
              "adds a caveat: most of it is already taught at OTH.</p>" if same_ba else
             f"<p>They differ on the pick: Somantha ranks <b>{h(soma_ba)}</b> first, the cross-check <b>{h(W.get('BA'))}</b>. "
             "Our handbook test is what separates them: it flags Informatik as mostly OTH's existing programme.</p>"))
story.page(9, answer, tone="good" if same_ba else "info",
           how=[("person", "Two people, same data", "Same agreed rules and public sources, built independently."),
                ("call_split", "Two methods", "Somantha tests finalists module by module; the cross-check ranks every subject."),
                ("handshake", "Agreement is evidence", "Where both land on the same answer, it does not hang on one method.")])

story.section("Side by side")
st.markdown(story.cards([
    dict(icon="person", title="Somantha's analysis", tone="info",
         body="Funnel of candidate types, then real handbooks marked module by module for each finalist.",
         meta=f"Bachelor pick: <b>{h(soma_ba)}</b><br>Master: candidates fail or depend on the reference handbook"),
    dict(icon="hub", title="This cross-check", tone="info",
         body="Every subject in Germany ranked with automatic topic matching, then verified by AI reviewers and handbooks.",
         meta=f"Bachelor winner: <b>{h(W.get('BA'))}</b><br>Master winner: <b>{h(W.get('MA'))}</b>"),
], cols=2), unsafe_allow_html=True)

story.section("Where they agree and where they differ")
cyr = res["ranking"].set_index("kind")
cy = res["kinds"].set_index("kind").loc["IT-Sicherheit | BA"]
cyber = (f"rank {int(cyr.loc['IT-Sicherheit | BA', 'rank'])} with {int(cy.within_150km)} similar offers within 150 km"
         if "IT-Sicherheit | BA" in cyr.index else "no rank under the current rules")
st.markdown(story.cards([
    dict(icon="check_circle", title="Agree: the two strongest bachelor ideas", tone="ok",
         body="Computer science and cyber security come out on top in both analyses."),
    (dict(icon="check_circle", title=f"Agree: {h(soma_ba)} ranks first for the bachelor", tone="warn",
          body="But our handbook test (chapter 8) finds most of a real Informatik degree already taught at OTH, "
               "which already runs Medieninformatik, Industrie-4.0-Informatik, KI and Wirtschaftsinformatik.")
     if same_ba else
     dict(icon="swap_horiz", title="Differ: the bachelor winner", tone="warn",
          body=f"Somantha: {h(soma_ba)}, the only subject that passes on existing resources. Cross-check: {h(W.get('BA'))}. "
               "OTH already runs Medieninformatik, Industrie-4.0-Informatik, KI and Wirtschaftsinformatik.")),
    dict(icon="shield", title="Cyber security", tone="info",
         body=f"Passes Somantha's band (63 % / 58 % overlap) but needs about 1.5 professor-equivalents of new teaching. "
              f"Cross-check: {cyber}."),
    dict(icon="school", title="Master", tone="info",
         body=f"Somantha's master candidates fail or depend on the reference handbook; no cyber security master "
              f"was tested there. The cross-check puts {h(W.get('MA'))} first."),
], cols=2), unsafe_allow_html=True)

K = res["kinds"].set_index("kind")
R = res["ranking"].set_index("kind")
first = res["first_reason"].set_index("kind").reason
story.section("Somantha's gate candidates, seen by the cross-check", "Somantha's verdict and overlap, with our current status.")
items, rows = [], []
for _, g in soma["gate"].iterrows():
    subj = state.SOMA_SUBJECT.get(g.type, "?")
    kind = f"{subj} | {'BA' if g.level == 'bachelor' else 'MA'}"
    ok_here = kind in R.index and bool(K.loc[kind, "eligible"])
    mine = ("not in our data" if kind not in K.index else
            f"rank {int(R.loc[kind, 'rank'])}, first in {R.loc[kind, 'p_first_eligible']:.0%} of weightings" if ok_here
            else first.get(kind, "ranked, not eligible"))
    passed = "passer" in str(g.verdict)
    tone = "ok" if passed else "bad" if str(g.verdict) == "fail" else "warn"
    items.append(dict(icon="school", title=f"{subj} ({g.level})", tone=tone,
                      stamps=[(f"Somantha: {g.verdict}", tone),
                              (f"Overlap {g['overlap (mean)']:.0%}", "neutral")],
                      meta=f"Cross-check: {h(mine)}"))
    rows.append({"Somantha: candidate": f"{g.type} {g.level}", "titles": g["central titles"].split(";")[0] + " …",
                 "handbook overlap": f"{g['overlap (mean)']:.0%}", "verdict (Somantha)": g.verdict,
                 "cross-check kind": kind, "cross-check (current rules)": mine})
st.markdown(story.cards(items, cols=3), unsafe_allow_html=True)

with story.details("Show the numbers"):
    st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
    st.write("Somantha's final ranking (stored)")
    st.dataframe(rk[["set", "type", "level", "central score", "P(rank 1)"]], hide_index=True, width="stretch")

story.next_chapter(9)
