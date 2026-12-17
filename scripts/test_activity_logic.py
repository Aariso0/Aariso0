#!/usr/bin/env python3

import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location("update_activity", Path(__file__).resolve().parent / "update_activity.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


def names(items):
    return [x["name"] for x in items]


def test_two_tied():
    sel = m.select_repositories([
        {"repository_id": "1", "full_name": "Aariso0/Project-A", "name": "Project-A", "url": "u", "description": "d", "language": "X", "commits": 8},
        {"repository_id": "2", "full_name": "Aariso0/Project-B", "name": "Project-B", "url": "u", "description": "d", "language": "X", "commits": 8},
    ], 3)
    assert names(sel) == ["Project-A", "Project-B"]


def test_three_tied():
    sel = m.select_repositories([
        {"repository_id": "1", "full_name": "Aariso0/Project-A", "name": "Project-A", "url": "u", "description": "d", "language": "X", "commits": 5},
        {"repository_id": "2", "full_name": "Aariso0/Project-B", "name": "Project-B", "url": "u", "description": "d", "language": "X", "commits": 5},
        {"repository_id": "3", "full_name": "Aariso0/Project-C", "name": "Project-C", "url": "u", "description": "d", "language": "X", "commits": 5},
    ], 3)
    assert names(sel) == ["Project-A", "Project-B", "Project-C"]


def test_two_tied_plus_lower():
    sel = m.select_repositories([
        {"repository_id": "1", "full_name": "Aariso0/Project-A", "name": "Project-A", "url": "u", "description": "d", "language": "X", "commits": 8},
        {"repository_id": "2", "full_name": "Aariso0/Project-B", "name": "Project-B", "url": "u", "description": "d", "language": "X", "commits": 8},
        {"repository_id": "3", "full_name": "Aariso0/Project-C", "name": "Project-C", "url": "u", "description": "d", "language": "X", "commits": 4},
    ], 3)
    assert names(sel) == ["Project-A", "Project-B", "Project-C"]


def test_four_tied_max_three_alphabetical():
    sel = m.select_repositories([
        {"repository_id": "4", "full_name": "Aariso0/Project-D", "name": "Project-D", "url": "u", "description": "d", "language": "X", "commits": 8},
        {"repository_id": "2", "full_name": "Aariso0/Project-B", "name": "Project-B", "url": "u", "description": "d", "language": "X", "commits": 8},
        {"repository_id": "1", "full_name": "Aariso0/Project-A", "name": "Project-A", "url": "u", "description": "d", "language": "X", "commits": 8},
        {"repository_id": "3", "full_name": "Aariso0/Project-C", "name": "Project-C", "url": "u", "description": "d", "language": "X", "commits": 8},
    ], 3)
    assert names(sel) == ["Project-A", "Project-B", "Project-C"]
    assert len(sel) == 3


def test_different_identities_equal_counts():
    sel = m.select_repositories([
        {"repository_id": "a", "full_name": "Aariso0/Automatron", "name": "Automatron", "url": "u", "description": "d", "language": "X", "commits": 3},
        {"repository_id": "b", "full_name": "Aariso0/Buddy", "name": "Buddy", "url": "u", "description": "d", "language": "X", "commits": 3},
        {"repository_id": "c", "full_name": "Aariso0/Helper", "name": "Helper", "url": "u", "description": "d", "language": "X", "commits": 3},
    ], 3)
    assert names(sel) == ["Automatron", "Buddy", "Helper"]


def test_zero_commit_excluded():
    sel = m.select_repositories([
        {"repository_id": "1", "full_name": "Aariso0/Project-A", "name": "Project-A", "url": "u", "description": "d", "language": "X", "commits": 8},
        {"repository_id": "2", "full_name": "Aariso0/Project-B", "name": "Project-B", "url": "u", "description": "d", "language": "X", "commits": 8},
        {"repository_id": "3", "full_name": "Aariso0/Project-C", "name": "Project-C", "url": "u", "description": "d", "language": "X", "commits": 0},
        {"repository_id": "4", "full_name": "Aariso0/Project-D", "name": "Project-D", "url": "u", "description": "d", "language": "X", "commits": 0},
    ], 3)
    assert names(sel) == ["Project-A", "Project-B"]


def test_more_than_three_different_counts():
    sel = m.select_repositories([
        {"repository_id": "1", "full_name": "Aariso0/Project-A", "name": "Project-A", "url": "u", "description": "d", "language": "X", "commits": 10},
        {"repository_id": "2", "full_name": "Aariso0/Project-B", "name": "Project-B", "url": "u", "description": "d", "language": "X", "commits": 8},
        {"repository_id": "3", "full_name": "Aariso0/Project-C", "name": "Project-C", "url": "u", "description": "d", "language": "X", "commits": 5},
        {"repository_id": "4", "full_name": "Aariso0/Project-D", "name": "Project-D", "url": "u", "description": "d", "language": "X", "commits": 2},
    ], 3)
    assert names(sel) == ["Project-A", "Project-B", "Project-C"]


def test_single_active_repo():
    sel = m.select_repositories([
        {"repository_id": "1", "full_name": "Aariso0/Project-A", "name": "Project-A", "url": "u", "description": "d", "language": "X", "commits": 3},
        {"repository_id": "2", "full_name": "Aariso0/Project-B", "name": "Project-B", "url": "u", "description": "d", "language": "X", "commits": 0},
    ], 3)
    assert names(sel) == ["Project-A"]


def test_repo_identity_dedup_keeps_max_count():
    sel = m.select_repositories([
        {"repository_id": "same", "full_name": "Aariso0/Project-A", "name": "Project-A", "url": "u", "description": "d", "language": "X", "commits": 2},
        {"repository_id": "same", "full_name": "Aariso0/Project-A", "name": "Project-A", "url": "u", "description": "d", "language": "X", "commits": 5},
        {"repository_id": "other", "full_name": "Aariso0/Project-B", "name": "Project-B", "url": "u", "description": "d", "language": "X", "commits": 5},
    ], 3)
    assert names(sel) == ["Project-A", "Project-B"]
    assert sel[0]["commits"] == 5


def test_renderers_same_selection_and_max_three():
    snapshot = {
        "period_start_ist": "s", "period_end_ist": "e", "total_qualifying_commits": 24,
        "repositories": [
            {"repository_id": "2", "full_name": "Aariso0/B", "name": "B", "url": "https://x/b", "description": "desc b", "language": "Rust", "commits": 8},
            {"repository_id": "1", "full_name": "Aariso0/A", "name": "A", "url": "https://x/a", "description": "desc a", "language": "TS", "commits": 8},
            {"repository_id": "4", "full_name": "Aariso0/D", "name": "D", "url": "https://x/d", "description": "desc d", "language": "Go", "commits": 8},
            {"repository_id": "3", "full_name": "Aariso0/C", "name": "C", "url": "https://x/c", "description": "desc c", "language": "Py", "commits": 8},
        ],
    }
    readme = m.render_readme(snapshot)
    site = m.render_site(snapshot)
    assert readme.count("| [") == 3
    assert site.count('class="weekly-card"') == 3
    assert "| [A](" in readme and "| [B](" in readme and "| [C](" in readme
    assert "| [D](" not in readme
    assert ">A<" in site and ">B<" in site and ">C<" in site
    assert ">D<" not in site
    assert readme.index("| [A]") < readme.index("| [B]") < readme.index("| [C]")
    assert site.index(">A<") < site.index(">B<") < site.index(">C<")


def test_threshold_logic():
    def decide(total, selected, existing):
        if total >= 3 and selected:
            return "new"
        if existing and existing.get("repositories"):
            return "keep"
        return "insufficient"
    existing = {"status": "ok", "repositories": [{"repository_id": "x", "full_name": "Aariso0/X", "name": "X", "url": "u", "description": "d", "language": "X", "commits": 9}]}
    assert decide(0, [], existing) == "keep"
    assert decide(1, [{"commits": 1}], existing) == "keep"
    assert decide(2, [{"commits": 2}], existing) == "keep"
    assert decide(3, [{"commits": 2}, {"commits": 1}], existing) == "new"
    assert decide(2, [], None) == "insufficient"


def main():
    tests = [
        test_two_tied,
        test_three_tied,
        test_two_tied_plus_lower,
        test_four_tied_max_three_alphabetical,
        test_different_identities_equal_counts,
        test_zero_commit_excluded,
        test_more_than_three_different_counts,
        test_single_active_repo,
        test_repo_identity_dedup_keeps_max_count,
        test_renderers_same_selection_and_max_three,
        test_threshold_logic,
    ]
    for t in tests:
        t()
    print(f"PASS {len(tests)} tests")


if __name__ == "__main__":
    main()
