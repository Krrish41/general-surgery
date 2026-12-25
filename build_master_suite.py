# -*- coding: utf-8 -*-
"""Builds the General Surgery portal: python build_master_suite.py

This file holds only what is particular to the subject. Everything else is made by portal-core,
which is edited in the bds-vault repository.
"""

import html
import os
import re
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [BASE, os.path.join(BASE, "portal-core")]

from content.drawings import DRAWINGS
from content.interactive_data import CLASSIFICATION_PRESETS, EXAM_RUBRIC_CRITERIA
from portal_build import Portal, load_topics

# The content files, in the order the topics appear
TOPIC_FILES = """
    general_surgery neck_and_face infections_neuro_ot advanced_and_thyroid cheat_sheet
""".split()

# Read aloud in full by the Voice Walk
SPEECH = {
    "FNAC": "Fine Needle Aspiration Cytology", "RLN": "Recurrent Laryngeal Nerve", "EBSLN": "External Branch of Superior Laryngeal Nerve",
    "MEN": "Multiple Endocrine Neoplasia", "MTC": "Medullary Thyroid Carcinoma", "PTC": "Papillary Thyroid Carcinoma",
    "FTC": "Follicular Thyroid Carcinoma", "CVP": "Central Venous Pressure", "DVT": "Deep Vein Thrombosis", "PE": "Pulmonary Embolism",
    "IV": "Intravenous", "IM": "Intramuscular", "CBC": "Complete Blood Count", "LFT": "Liver Function Tests", "RFT": "Renal Function Tests",
    "USG": "Ultrasonography", "CT": "Computed Tomography", "MRI": "Magnetic Resonance Imaging", "RSN": "R S N", "NSN": "N S N", "TGN": "T G N",
    "CSE": "C S E",
}

# Topics up to this place in the list belong to this group
GROUPS = [(6, "General Surgery & Critical Care"), (11, "Neck & Faciomaxillary Surgery"), (18, "Specialized Infections, Neuro & Operative"),
          (23, "Advanced Technologies & Endocrine"), (99, "Cheat sheet")]


def picture(d):
    """A drawing (content/drawings.py) with its own title."""
    svg = DRAWINGS[d["drawing"]]()
    return {"title": html.unescape(re.search(r"<title>(.*?)</title>", svg).group(1)), "svg": svg}


def sections_of(ch):
    """The content is kept in blocks. A block opens with its title in bold, and may hold further ### headings."""
    out = []
    for text in ch["sections"].values():
        start, *rest = re.split(r"(?m)^\s*###\s+(.+)$", text)
        first = re.match(r"\s*\*\*(.+?):?\*\*:?[ \t]*\n", start)
        if first:
            rest = [first.group(1), start[first.end():]] + rest
        elif start.strip():
            raise SystemExit("General Surgery: a block of '%s' has no title: %s" % (ch["title"], start.strip()[:60]))
        out += [{"title": title.strip(), "content": body} for title, body in zip(rest[::2], rest[1::2]) if body.strip()]
    return out


def to_topic(i, ch):
    """General Surgery's content files have their own shape; this gives a topic the shape every other subject uses."""
    cards = []
    for pearl in ch["viva_pearls"]:
        question, mark, answer = pearl.partition("?")
        cards.append({"q": question.strip() + "?", "a": answer.strip()} if mark else {"q": ch["title"], "a": pearl})
    return {
        "id": ch["id"], "title": ch["title"], "category": next(name for end, name in GROUPS if i < end), "essay_prompt": ch.get("essay_prompt", ""),
        "flashcards": cards, "sections": sections_of(ch),
        "analogy": {"analogy": ch["layman_explanation"]},
        "pictures": [picture(d) for d in ch.get("diagrams", [])],
    }


if __name__ == "__main__":
    Portal("surgery", BASE).build(
        [to_topic(i, ch) for i, ch in enumerate(load_topics(TOPIC_FILES))], "General Surgery", EXAM_RUBRIC_CRITERIA,
        name="Surgery Pro", search="Search topics, signs, operations",
        presets=CLASSIFICATION_PRESETS, speech=SPEECH.items(),
    )
