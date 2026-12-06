"""Tests for WBS 5.5.3 knowledge base structure, status markers, and source register."""

from __future__ import annotations

import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
KB_DIR = REPO_ROOT / "data" / "knowledge-base"
PUBLIC_DOCS = (
    "javara-profile.md",
    "javara-culture.md",
    "flagship-store-kemang.md",
    "product-categories.md",
)


def test_knowledge_base_files_exist():
    assert (KB_DIR / "README.md").is_file()
    assert (KB_DIR / "dummy" / "event-faq.md").is_file()
    assert (KB_DIR / "sources" / "source-register.md").is_file()
    for name in PUBLIC_DOCS:
        assert (KB_DIR / "public" / name).is_file()


def test_public_docs_have_status_and_no_dummy_markers():
    for name in PUBLIC_DOCS:
        txt = (KB_DIR / "public" / name).read_text(encoding="utf-8")
        assert "> Status: PUBLIC INFORMATION" in txt
        assert "[DUMMY]" not in txt
        assert "Status: DUMMY DATA" not in txt


def test_dummy_faq_markers_and_qa_count():
    faq = (KB_DIR / "dummy" / "event-faq.md").read_text(encoding="utf-8")
    assert "> Status: DUMMY DATA" in faq
    q_lines = re.findall(r"^### Q: \[DUMMY\]", faq, flags=re.MULTILINE)
    a_lines = re.findall(r"^A: \[DUMMY\]", faq, flags=re.MULTILINE)
    topics = re.findall(r"^### Topik \d+:", faq, flags=re.MULTILINE)
    assert len(topics) == 8
    assert len(q_lines) == 20
    assert len(a_lines) == 20


def test_source_register_entries_and_unique_urls():
    src = (KB_DIR / "sources" / "source-register.md").read_text(encoding="utf-8")
    src_ids = re.findall(r"\|\s*`(SRC-\d+)`\s*\|", src)
    unique_urls = sorted(set(re.findall(r"https?://[^\s`)]+", src)))
    assert len(src_ids) == 26
    assert src_ids[0] == "SRC-01" and src_ids[-1] == "SRC-26"
    assert len(unique_urls) == 30
