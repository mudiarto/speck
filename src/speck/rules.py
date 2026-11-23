"""Integrity rules: pure functions from a Repo to Findings.

Logic layer. One function per rule, registered in RULES, so adding a rule is one
function plus one line (DES-rules).

implements: DES-rules, REQ-CHECK-001@1, REQ-CHECK-002@1, REQ-CHECK-003@1, REQ-CHECK-004@1, REQ-CHECK-005@1, REQ-CHECK-006@2, REQ-CHECK-007@1, REQ-CHECK-008@1, REQ-CHECK-009@2, REQ-CHECK-010@1
"""

from __future__ import annotations

from collections.abc import Callable, Iterator

from speck.model import IMPLEMENTS, MENTIONS, VERIFIES, Finding, Item, Kind, Level, Link, Repo, Source

Rule = Callable[[Repo], Iterator[Finding]]

# WHY: these relations are allowed to point at retired items. A change that
# removes a requirement must name it, a replacement names what it replaces, and
# prose may talk about history (REQ-CHECK-003).
_HISTORY_RELATIONS = frozenset({"removes", "superseded-by", MENTIONS})
_DONE_CHANGE_STATUSES = frozenset({"done", "dropped"})


def _source_item(repo: Repo, link: Link) -> Item | None:
    return repo.item(link.source_id) if link.source_id else None


def _link_is_historical(repo: Repo, link: Link) -> bool:
    """True when the link belongs to history and must not be judged as current.

    WHY: a removed requirement or a finished change may keep old references
    forever; only live items, code and tests must be up to date.
    """
    source_item = _source_item(repo, link)
    if source_item is None:
        return False
    if source_item.is_retired:
        return True
    return source_item.kind is Kind.CHANGE and source_item.status in _DONE_CHANGE_STATUSES


def _is_active(item: Item | None) -> bool:
    return item is not None and item.status == "active"


def duplicate_ids(repo: Repo) -> Iterator[Finding]:
    """implements: REQ-CHECK-001@1"""
    for item_id, sources in sorted(repo.definitions.items()):
        if len(sources) > 1:
            places = ", ".join(str(source) for source in sources)
            yield Finding(
                "duplicate-id", Level.ERROR, f"{item_id} is defined {len(sources)} times: {places}", sources[0], item_id
            )


def dangling_links(repo: Repo) -> Iterator[Finding]:
    """implements: REQ-CHECK-002@1"""
    for link in repo.links:
        if link.target_id not in repo.items:
            yield Finding(
                "dangling-link",
                Level.ERROR,
                f"{link.relation} {link.target_id}: no such item",
                link.source,
                link.target_id,
            )


def retired_links(repo: Repo) -> Iterator[Finding]:
    """implements: REQ-CHECK-003@1"""
    for link in repo.links:
        target = repo.item(link.target_id)
        if target is None or link.relation in _HISTORY_RELATIONS or _link_is_historical(repo, link):
            continue
        # WHY: a scenario has no status of its own; it retires with its requirement.
        owner = repo.item(target.parent_id) if target.parent_id else target
        if owner is not None and owner.is_retired:
            yield Finding(
                "retired-link",
                Level.ERROR,
                f"{link.relation} {link.target_id}, which is {owner.status}",
                link.source,
                link.target_id,
            )


def requirements_without_scenarios(repo: Repo) -> Iterator[Finding]:
    """implements: REQ-CHECK-004@1"""
    for requirement in repo.items_of(Kind.REQUIREMENT):
        if _is_active(requirement) and not repo.children(requirement.id):
            yield Finding(
                "no-scenario", Level.ERROR, f"{requirement.id} has no scenario", requirement.source, requirement.id
            )


def undesigned_requirements(repo: Repo) -> Iterator[Finding]:
    """implements: REQ-CHECK-005@1"""
    designed_ids = {
        link.target_id for link in repo.links if link.relation == "satisfies" and _is_active(_source_item(repo, link))
    }
    for requirement in repo.items_of(Kind.REQUIREMENT, Kind.QUALITY):
        if _is_active(requirement) and requirement.id not in designed_ids:
            yield Finding(
                "not-designed",
                Level.WARNING,
                f"{requirement.id} is not satisfied by any active design",
                requirement.source,
                requirement.id,
            )


def unverified_scenarios(repo: Repo) -> Iterator[Finding]:
    """implements: REQ-CHECK-006@2"""
    test_files = set(repo.test_files)
    verified_ids = {
        link.target_id for link in repo.links if link.relation == VERIFIES and link.source.path in test_files
    }
    # WHY: a test case that covers a scenario counts once the test case itself is verified.
    for link in repo.links:
        if link.relation == "covers" and link.source_id in verified_ids:
            verified_ids.add(link.target_id)
    for scenario in repo.items_of(Kind.SCENARIO):
        # WHY skip drafts: a draft scenario is a proposal the user has not
        # accepted yet, so nothing is owed for it (REQ-CHECK-006).
        if scenario.status == "draft":
            continue
        if _is_active(repo.item(scenario.parent_id or "")) and scenario.id not in verified_ids:
            yield Finding(
                "not-verified",
                Level.WARNING,
                f"{scenario.id} is not verified by any test",
                scenario.source,
                scenario.id,
            )


def incomplete_decisions(repo: Repo) -> Iterator[Finding]:
    """implements: REQ-CHECK-007@1"""
    for decision in repo.items_of(Kind.DECISION):
        if decision.status == "accepted":
            missing = [name for name in ("Decision", "Confirmation") if name not in decision.sections]
            if missing:
                yield Finding(
                    "incomplete-decision",
                    Level.ERROR,
                    f"{decision.id} is accepted but has no {' or '.join(missing)} section",
                    decision.source,
                    decision.id,
                )
        if decision.status == "superseded":
            replacements = [link for link in repo.links_from(decision.id) if link.relation == "superseded-by"]
            if not replacements:
                yield Finding(
                    "incomplete-decision",
                    Level.ERROR,
                    f"{decision.id} is superseded but names no superseded-by",
                    decision.source,
                    decision.id,
                )


def stale_pins(repo: Repo) -> Iterator[Finding]:
    """implements: REQ-CHECK-008@1"""
    for link in repo.links:
        if link.pinned_rev is None or link.relation in _HISTORY_RELATIONS or _link_is_historical(repo, link):
            continue
        current_rev = repo.current_rev(link.target_id)
        if current_rev is not None and link.pinned_rev != current_rev:
            yield Finding(
                "stale-pin",
                Level.ERROR,
                f"{link.relation} {link.target_id}@{link.pinned_rev}, but its current revision is {current_rev}",
                link.source,
                link.target_id,
            )


def open_items(repo: Repo) -> Iterator[Finding]:
    """implements: REQ-CHECK-009@2"""
    for marker in repo.markers:
        yield Finding(marker.kind, Level.INFO, marker.text, marker.source)
    for decision in repo.items_of(Kind.DECISION):
        if decision.status == "open":
            yield Finding(
                "open-decision", Level.INFO, f"{decision.id} is open: {decision.title}", decision.source, decision.id
            )
    # WHY only "none": `covers: test-only` is a deliberate test of an
    # implementation detail, not a gap in the spec (REQ-CHECK-009).
    for test_case in repo.items_of(Kind.TEST_CASE):
        if test_case.fields.get("covers", "").lower() == "none":
            yield Finding(
                "spec-gap",
                Level.INFO,
                f"{test_case.id} covers no requirement: {test_case.title}",
                test_case.source,
                test_case.id,
            )


def untraced_code(repo: Repo) -> Iterator[Finding]:
    """implements: REQ-CHECK-010@1"""
    traced_paths = {link.source.path for link in repo.links if link.relation == IMPLEMENTS}
    for code_path in repo.code_files:
        if code_path not in traced_paths:
            yield Finding(
                "untraced-code", Level.WARNING, "no implements: tag ties this file to the spec", Source(code_path)
            )


RULES: tuple[Rule, ...] = (
    duplicate_ids,
    dangling_links,
    retired_links,
    requirements_without_scenarios,
    undesigned_requirements,
    unverified_scenarios,
    incomplete_decisions,
    stale_pins,
    open_items,
    untraced_code,
)


def check(repo: Repo) -> list[Finding]:
    """Run every rule and return the findings, most severe first.

    implements: REQ-CHECK-001@1, REQ-CHECK-011@1
    """
    findings = [finding for rule in RULES for finding in rule(repo)]
    return sorted(findings, key=Finding.sort_key)


def check_failed(findings: list[Finding], strict: bool) -> bool:
    """True when the check failed: any error, or any warning in strict mode.

    implements: REQ-CHECK-011@1
    """
    failing_levels = {Level.ERROR, Level.WARNING} if strict else {Level.ERROR}
    return any(finding.level in failing_levels for finding in findings)
