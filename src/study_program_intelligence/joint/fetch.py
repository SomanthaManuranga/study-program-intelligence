"""Fetching reference handbooks for the joint analysis: robots.txt, User-Agent and delay as in ingest.documents.

    python -m study_program_intelligence.joint.fetch get <doc_id> <url>     # one document (PDF or HTML), robots.txt checked
    python -m study_program_intelligence.joint.fetch text <doc_id>          # the text of a fetched PDF, page by page
    python -m study_program_intelligence.joint.fetch manifest               # docs/joint_refs_manifest.json from the request log

Every request is logged (data/raw/joint_refs/log); a blocked or missing document is recorded, never worked around.
"""

from __future__ import annotations

import sys

from ..analysis import funnel_refs as R
from .common import DOCS, OUT, RAW_REFS

R.RAW, R.TEXT, R.MANIFEST = RAW_REFS, OUT / "refs_text", DOCS / "joint_refs_manifest.json"

if __name__ == "__main__":
    cmd = sys.argv[1]
    {"get": lambda: R.fetch(sys.argv[2], sys.argv[3]), "text": lambda: R.text(sys.argv[2]), "manifest": R.manifest}[cmd]()
