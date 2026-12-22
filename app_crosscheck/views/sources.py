import html

import streamlit as st

import state
import story

prep = state.current_prep()
k = prep.kinds
n_topics = sum(len(v) >= 5 for v in prep.topics.values())
src = prep.sources
n_src = len(src)
internal = src.source.str.contains("INTERNAL", case=False).sum()

story.page(
    2,
    f"Every number comes from <b>{n_src} sources</b>: {n_src - internal} public ones and EMI's own timetables. "
    f"Together they describe <b>{prep.universe_size:,}</b> full-time bachelor and master offers in Germany, "
    f"grouped into <b>{len(k):,}</b> subject kinds.",
    how=[("download", "Collect", "Public catalogues, statistics, job ads and EMI's module handbooks."),
         ("link", "Link", "Each study offer is mapped to an official subject; each subject to student numbers and jobs."),
         ("table_rows", "One row per subject kind", "For example 'IT-Sicherheit, bachelor': everything the rules need.")],
)

ICONS = [("catalogue", "school"), ("handbook", "menu_book"), ("first-year", "groups"), ("graduates", "workspace_premium"),
         ("job", "work"), ("timetable", "calendar_month")]


def icon_for(name: str) -> str:
    low = name.lower()
    return next((i for key, i in ICONS if key in low), "database")


story.section("The sources", "What each one tells us. Size and limits are in the details below.")
items = []
for s in src.itertuples():
    name, _, extra = s.source.partition(" (")
    is_internal = "INTERNAL" in s.source.upper()
    items.append(dict(icon=icon_for(s.source), title=name, body=html.escape(str(s.used_for)),
                      meta=f"<b>{html.escape(str(s.size))}</b>", tone="warn" if is_internal else "info"))
st.markdown(story.cards(items, cols=3), unsafe_allow_html=True)
if internal:
    st.caption("Amber: internal data. It stays on our computers; lecturers appear only as codes.")

story.section("What the analysis is built on")
st.markdown(story.nums([
    (f"{prep.universe_size:,}", "full-time bachelor and master offers in Germany", "part of the study search catalogue"),
    (f"{len(k):,}", "subject kinds", "one official subject at one level"),
    (f"{n_topics:,}", "kinds with enough topic data", "at least 5 focus topics listed"),
    (f"{len(prep.programmes)}", "EMI programmes in the handbooks", "their modules are what EMI teaches"),
]), unsafe_allow_html=True)

with story.details("Show the numbers: every source with file and limits"):
    for s in src.itertuples():
        st.markdown(f"**{s.source}**  \n{s.used_for}  \n**Size:** {s.size} · **File:** `{s.file}`  \n**Limits:** {s.limits}")
    st.caption("A subject kind is an official catalogue subject at one level, e.g. 'IT-Sicherheit | BA'. "
               "Fine subjects that Destatis counts together share one student pool.")

with story.details("Look up one subject kind: its raw inputs"):
    kinds = sorted(k.kind)
    kind = st.selectbox("Kind", kinds, index=kinds.index("IT-Sicherheit | BA") if "IT-Sicherheit | BA" in kinds else 0)
    row = k[k.kind == kind].iloc[0]
    st.json({c: (None if v != v else v) for c, v in row.items() if not isinstance(v, (list, dict))}, expanded=False)
    st.write("Focus topics from the catalogue (topic, offers listing it):")
    st.dataframe([{"topic": t, "offers": n} for t, n in prep.topics[kind]], hide_index=True, width="stretch")

story.next_chapter(2)
