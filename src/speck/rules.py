"""Integrity rules: pure functions from a Repo to Findings.

Logic layer. One function per rule, registered in RULES, so adding a rule is one
function plus one line (DES-RULES).

implements: DES-RULES
"""

from __future__ import annotations

from collections.abc import Callable, Iterator

from speck.config import CONFIG_FILE, FORMAT, format_key
from speck.model import (
    DOCUMENTS,
    IMPLEMENTS,
    MENTIONS,
    VERIFIES,
    Finding,
    Item,
    Kind,
    Level,
    Link,
    Repo,
    Source,
    owner_id_of,
)

# WHY a type alias: every rule has the same shape, so RULES stays a plain tuple
# and adding a rule is one function plus one line (DES-RULES).
Rule = Callable[[Repo], Iterator[Finding]]

# WHY: these relations are allowed to point at retired items. A change that
# removes a requirement must name it, a replacement names what it replaces, and
# prose may talk about history (REQ-CHECK-003).
_HISTORY_RELATIONS = frozenset({"removes", "superseded-by", MENTIONS})
_DONE_CHANGE_STATUSES = frozenset({"done", "dropped"})
# WHY: a derived requirement must serve a promise or a decision, not a goal or a
# design, so every design rule can be traced to something the user agreed to (REQ-DERIVED-003).
_DERIVED_ORIGIN_KINDS = frozenset({Kind.REQUIREMENT, Kind.SCENARIO, Kind.QUALITY, Kind.DECISION})
# WHY: only promises rely on a rule; decisions, changes and code may discuss it (DES-RULES-001).
_SHARING_KINDS = frozenset({Kind.REQUIREMENT, Kind.SCENARIO, Kind.DESIGN, Kind.DERIVED})


def _source_item(repo: Repo, link: Link) -> Item | None:
    """Return the item that holds the link, or None for links from code and tests."""
    return repo.item(link.source_id) if link.source_id else None


def _link_is_historical(repo: Repo, link: Link) -> bool:
    """True when the link belongs to history and must not be judged as current.

    Args:
        repo: The parsed repository.
        link: The link to classify.

    Returns:
        True when the link sits inside a retired item or a finished change.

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
    """True when the item exists and its status is ``active``."""
    return item is not None and item.status == "active"


def duplicate_ids(repo: Repo) -> Iterator[Finding]:
    """Report every ID that is defined more than once.

    Two items sharing an ID would make links ambiguous.

    Args:
        repo: The parsed repository.

    Yields:
        One Finding per problem.

    implements: REQ-CHECK-001@1
    """
    for item_id, sources in sorted(repo.definitions.items()):
        if len(sources) > 1:
            places = ", ".join(str(source) for source in sources)
            yield Finding(
                "duplicate-id", Level.ERROR, f"{item_id} is defined {len(sources)} times: {places}", sources[0], item_id
            )


def dangling_links(repo: Repo) -> Iterator[Finding]:
    """Report every link whose target does not exist.

    A link to nothing is a typo or a deleted item.

    Args:
        repo: The parsed repository.

    Yields:
        One Finding per problem.

    implements: REQ-CHECK-002@1
    """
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
    """Report live links that point at removed or superseded items.

    Current work must not build on retired items.

    Args:
        repo: The parsed repository.

    Yields:
        One Finding per problem.

    implements: REQ-CHECK-003@1
    """
    for link in repo.links:
        target = repo.item(link.target_id)
        if target is None or link.relation in _HISTORY_RELATIONS or _link_is_historical(repo, link):
            continue
        # WHY: a scenario has no status of its own; it retires with its requirement.
        owner = repo.item(owner_id_of(target.id))
        if owner is not None and owner.is_retired:
            replacements = [found.target_id for found in repo.links_from(owner.id) if found.relation == "superseded-by"]
            # WHY name the replacement: whoever fixes the link needs to know what to point at (REQ-DERIVED-007).
            replaced_by = f" (replaced by {', '.join(replacements)})" if replacements else ""
            yield Finding(
                "retired-link",
                Level.ERROR,
                f"{link.relation} {link.target_id}, which is {owner.status}{replaced_by}",
                link.source,
                link.target_id,
            )


def requirements_without_scenarios(repo: Repo) -> Iterator[Finding]:
    """Report active requirements that have no scenario.

    A requirement with no scenario cannot be tested.

    Args:
        repo: The parsed repository.

    Yields:
        One Finding per problem.

    implements: REQ-CHECK-004@1
    """
    for requirement in repo.items_of(Kind.REQUIREMENT):
        if _is_active(requirement) and not repo.children(requirement.id):
            yield Finding(
                "no-scenario", Level.ERROR, f"{requirement.id} has no scenario", requirement.source, requirement.id
            )


def undesigned_requirements(repo: Repo) -> Iterator[Finding]:
    """Warn about active requirements no active design satisfies.

    Every requirement should be traceable to a design.

    Args:
        repo: The parsed repository.

    Yields:
        One Finding per problem.

    implements: REQ-CHECK-005@1
    """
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


def _built_ids(repo: Repo) -> set[str]:
    """IDs named by an ``implements`` tag in a code file; a scenario counts as its requirement."""
    code_files = set(repo.code_files)
    return {
        owner_id_of(link.target_id)
        for link in repo.links
        if link.relation == IMPLEMENTS and link.source.path in code_files
    }


def unbuilt_requirements(repo: Repo) -> Iterator[Finding]:
    """Warn about active requirements no code implements.

    Starting from the spec finds a forgotten tag without judging helper functions,
    which no requirement waits for.

    Args:
        repo: The parsed repository.

    Yields:
        One Finding per problem.

    implements: REQ-CHECK-017@1
    """
    built_ids = _built_ids(repo)
    # WHY not quality requirements: some, such as speed, are kept by no single piece
    # of code, so a tag would be untrue (REQ-CHECK-017).
    for requirement in repo.items_of(Kind.REQUIREMENT):
        if _is_active(requirement) and requirement.id not in built_ids:
            yield Finding(
                "not-built",
                Level.WARNING,
                f"{requirement.id} is not implemented by any code",
                requirement.source,
                requirement.id,
            )


def unverified_scenarios(repo: Repo) -> Iterator[Finding]:
    """Warn about scenarios no test verifies.

    An unverified scenario is a promise nobody checks.

    Args:
        repo: The parsed repository.

    Yields:
        One Finding per problem.

    implements: REQ-CHECK-006@2
    """
    # WHY: a test case that covers a scenario counts once the test case itself is verified.
    verified_ids = _verified_ids(repo)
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


def _verified_ids(repo: Repo) -> set[str]:
    """IDs named by a ``verifies`` tag in a test file, plus what verified test cases cover."""
    test_files = set(repo.test_files)
    verified_ids = {
        link.target_id for link in repo.links if link.relation == VERIFIES and link.source.path in test_files
    }
    for link in repo.links:
        if link.relation == "covers" and link.source_id in verified_ids:
            verified_ids.add(link.target_id)
    return verified_ids


def unverified_derived(repo: Repo) -> Iterator[Finding]:
    """Warn about active derived requirements no test verifies.

    A derived requirement is a promise of its own, so an unchecked one is a promise nobody keeps.

    Args:
        repo: The parsed repository.

    Yields:
        One Finding per problem.

    implements: REQ-DERIVED-006@1
    """
    verified_ids = _verified_ids(repo)
    for derived in repo.items_of(Kind.DERIVED):
        if _is_active(derived) and derived.id not in verified_ids:
            yield Finding(
                "not-verified", Level.WARNING, f"{derived.id} is not verified by any test", derived.source, derived.id
            )


def unbuilt_derived(repo: Repo) -> Iterator[Finding]:
    """Warn about active derived requirements no code implements.

    Code that names a derived requirement in `implements:` is the only proof it was built.

    Args:
        repo: The parsed repository.

    Yields:
        One Finding per problem.

    implements: REQ-DERIVED-005@1
    """
    built_ids = _built_ids(repo)
    for derived in repo.items_of(Kind.DERIVED):
        if _is_active(derived) and derived.id not in built_ids:
            yield Finding(
                "not-built", Level.WARNING, f"{derived.id} is not implemented by any code", derived.source, derived.id
            )


def untraced_derived(repo: Repo) -> Iterator[Finding]:
    """Report active derived requirements that do not say where they come from.

    Each one must name a requirement, scenario, quality or decision in `from`, so a reviewer
    can trace the rule back to something the owner asked for.

    Args:
        repo: The parsed repository.

    Yields:
        One Finding per problem.

    implements: REQ-DERIVED-003@1
    """
    for derived in repo.items_of(Kind.DERIVED):
        if not _is_active(derived):
            continue
        origins = [
            target
            for link in repo.links_from(derived.id)
            if link.relation == "from" and (target := repo.item(link.target_id)) is not None
        ]
        if not any(origin.kind in _DERIVED_ORIGIN_KINDS for origin in origins):
            yield Finding(
                "untraced-derived",
                Level.ERROR,
                f"{derived.id} names no requirement, scenario, quality or decision in `from`",
                derived.source,
                derived.id,
            )


def orphan_derived(repo: Repo) -> Iterator[Finding]:
    """Report derived requirements whose design is missing.

    A derived requirement lives in a design file; one whose design is not defined has no owner.

    Args:
        repo: The parsed repository.

    Yields:
        One Finding per problem.

    implements: REQ-DERIVED-004@1
    """
    for derived in repo.items_of(Kind.DERIVED):
        design = repo.item(derived.parent_id or "")
        if design is None or design.kind is not Kind.DESIGN:
            yield Finding(
                "orphan-derived",
                Level.ERROR,
                f"{derived.id} belongs to {derived.parent_id}, which is not a defined design",
                derived.source,
                derived.id,
            )


def incomplete_supersedes(repo: Repo) -> Iterator[Finding]:
    """Report superseded derived requirements that name no replacement.

    Without `superseded-by` nobody can tell what took over the rule.

    Args:
        repo: The parsed repository.

    Yields:
        One Finding per problem.

    implements: REQ-DERIVED-007@1
    """
    for derived in repo.items_of(Kind.DERIVED):
        if derived.status != "superseded":
            continue
        if not any(link.relation == "superseded-by" for link in repo.links_from(derived.id)):
            yield Finding(
                "incomplete-supersede",
                Level.ERROR,
                f"{derived.id} is superseded but names no superseded-by",
                derived.source,
                derived.id,
            )


def _design_of(item: Item) -> str | None:
    """The design an item belongs to: itself for a design, its parent for a derived requirement."""
    if item.kind is Kind.DESIGN:
        return item.id
    if item.kind is Kind.DERIVED:
        return item.parent_id
    return None


def promotion_candidates(repo: Repo) -> Iterator[Finding]:
    """Suggest promoting derived requirements that other designs rely on.

    A derived requirement used outside its own design is a shared promise, so it may belong
    in the requirements. This is advice, not an error.

    Args:
        repo: The parsed repository.

    Yields:
        One info-level Finding per target and user pair.

    implements: REQ-DERIVED-008@1, DES-RULES-001@1
    """
    reported: set[tuple[str, str]] = set()
    for link in repo.links:
        target = repo.item(link.target_id)
        source_item = _source_item(repo, link)
        if target is None or target.kind is not Kind.DERIVED or source_item is None:
            continue
        if source_item.kind not in _SHARING_KINDS or source_item.is_retired:
            continue
        if _design_of(source_item) == target.parent_id or (target.id, source_item.id) in reported:
            continue
        reported.add((target.id, source_item.id))
        yield Finding(
            "promote-candidate",
            Level.INFO,
            f"{target.id} is relied on by {source_item.id}, outside its design; consider promoting it to a requirement",
            link.source,
            target.id,
        )


def incomplete_decisions(repo: Repo) -> Iterator[Finding]:
    """Report accepted decisions missing sections and superseded ones with no replacement.

    A decision must say what was chosen and how it is confirmed.

    Args:
        repo: The parsed repository.

    Yields:
        One Finding per problem.

    implements: REQ-CHECK-007@1
    """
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
    """Report pins whose revision differs from the target's current one.

    A stale pin means the code was not re-checked after the spec changed.

    Args:
        repo: The parsed repository.

    Yields:
        One Finding per problem.

    implements: REQ-CHECK-008@1, REQ-CHECK-015@1
    """
    for link in repo.links:
        # WHY skip docs: a stale doc page is reported by stale_docs as a warning (REQ-CHECK-015).
        if link.pinned_rev is None or link.relation in _HISTORY_RELATIONS or link.relation == DOCUMENTS:
            continue
        if _link_is_historical(repo, link):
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


def stale_docs(repo: Repo) -> Iterator[Finding]:
    """Report doc pages pinned to a revision other than the target's current one.

    A warning, not an error: the code still keeps its promise, but the page that
    explains it may now say the wrong thing.

    Args:
        repo: The parsed repository.

    Yields:
        One ``stale-doc`` warning per stale ``documents:`` pin.

    implements: REQ-CHECK-015@1
    """
    for link in repo.links:
        if link.relation != DOCUMENTS or link.pinned_rev is None:
            continue
        current_rev = repo.current_rev(link.target_id)
        if current_rev is not None and link.pinned_rev != current_rev:
            yield Finding(
                "stale-doc",
                Level.WARNING,
                f"documents {link.target_id}@{link.pinned_rev}, but its current revision is {current_rev}; update the page",
                link.source,
                link.target_id,
            )


def open_items(repo: Repo) -> Iterator[Finding]:
    """Report open questions, open decisions and spec gaps as info.

    They need attention but must not fail the check.

    Args:
        repo: The parsed repository.

    Yields:
        One Finding per problem.

    implements: REQ-CHECK-009@2
    """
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
    """Warn about code files with no implements tag.

    Untagged code cannot be traced to the spec.

    Args:
        repo: The parsed repository.

    Yields:
        One Finding per problem.

    implements: REQ-CHECK-010@1
    """
    traced_paths = {link.source.path for link in repo.links if link.relation == IMPLEMENTS}
    for code_path in repo.code_files:
        if code_path not in traced_paths:
            yield Finding(
                "untraced-code", Level.WARNING, "no implements: tag ties this file to the spec", Source(code_path)
            )


def wrapped_tags(repo: Repo) -> Iterator[Finding]:
    """Warn about lines that continue a tag onto the next line.

    Only the tag's own line is read, so the IDs on such a line are lost.

    Args:
        repo: The parsed repository.

    Yields:
        One Finding per wrapped line.

    implements: REQ-CHECK-012@1
    """
    for source in repo.wrapped_tags:
        yield Finding(
            "wrapped-tag", Level.WARNING, "IDs on a line after a tag are not read; move them onto the tag line", source
        )


def long_tags(repo: Repo) -> Iterator[Finding]:
    """Warn about tag lines past the repo's ``tag_line_length``.

    Args:
        repo: The parsed repository.

    Yields:
        One Finding per long tag line.

    implements: REQ-CHECK-013@1
    """
    for source in repo.long_tags:
        yield Finding(
            "long-tag", Level.WARNING, "tag line is past tag_line_length; repeat the tag on a new line", source
        )


def unsorted_ids(repo: Repo) -> Iterator[Finding]:
    """Warn about tags and front matter link lists that are not in ID order.

    Args:
        repo: The parsed repository.

    Yields:
        One ``unsorted-ids`` warning per block or list.

    implements: REQ-CHECK-016@1
    """
    for source in repo.unsorted_ids:
        yield Finding(
            "unsorted-ids",
            Level.WARNING,
            "IDs are out of order, repeated, or mix kinds on a line; run speck-fmt --write",
            source,
        )


def format_mismatch(repo_format: str) -> Finding | None:
    """One error when the repo's format is not the one this speck reads.

    The other rules read IDs in the current format, so on a mismatch their findings
    would mislead; the caller reports this finding alone.

    Args:
        repo_format: The repo's format version from ``speck.toml``.

    Returns:
        A ``format-outdated`` or ``format-newer`` error, or None when they match.

    implements: REQ-CHECK-014@1

    >>> format_mismatch(FORMAT) is None
    True
    >>> format_mismatch("0.1").rule
    'format-outdated'
    """
    source = Source(CONFIG_FILE, 1)
    if format_key(repo_format) < format_key(FORMAT):
        message = (
            f"repo is speck format {repo_format}, this speck reads {FORMAT}; "
            "migrate it with the speck-migrate skill before other checks can run"
        )
        return Finding("format-outdated", Level.ERROR, message, source)
    if format_key(repo_format) > format_key(FORMAT):
        message = f"repo is speck format {repo_format}, this speck reads {FORMAT}; upgrade speck"
        return Finding("format-newer", Level.ERROR, message, source)
    return None


RULES: tuple[Rule, ...] = (
    duplicate_ids,
    dangling_links,
    retired_links,
    requirements_without_scenarios,
    undesigned_requirements,
    unbuilt_requirements,
    unverified_scenarios,
    incomplete_decisions,
    stale_pins,
    stale_docs,
    open_items,
    untraced_code,
    wrapped_tags,
    long_tags,
    unsorted_ids,
    untraced_derived,
    orphan_derived,
    unbuilt_derived,
    unverified_derived,
    incomplete_supersedes,
    promotion_candidates,
)


def check(repo: Repo) -> list[Finding]:
    """Run every rule and return the findings, most severe first.

    Args:
        repo: The parsed repository.

    Returns:
        All findings from all rules, sorted by severity, place and rule.

    implements: REQ-CHECK-001@1, REQ-CHECK-011@1
    """
    findings = [finding for rule in RULES for finding in rule(repo)]
    return sorted(findings, key=Finding.sort_key)


def check_failed(findings: list[Finding], strict: bool) -> bool:
    """True when the check failed: any error, or any warning in strict mode.

    Args:
        findings: The findings from ``check``.
        strict: Whether warnings count as failures.

    Returns:
        True when the process should exit non-zero.

    implements: REQ-CHECK-011@1
    """
    failing_levels = {Level.ERROR, Level.WARNING} if strict else {Level.ERROR}
    return any(finding.level in failing_levels for finding in findings)
