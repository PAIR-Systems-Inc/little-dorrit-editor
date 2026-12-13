"""Match exact one-to-many text transformations without scoring their pieces."""

import re
from dataclasses import dataclass
from difflib import SequenceMatcher
from functools import lru_cache
from os.path import commonprefix

from little_dorrit_editor.types import EditOperation, EditType

# Bound the search on malformed or page-length model outputs. Unproven
# equivalences fall through to the ordinary grader, never to partial credit.
MAX_CHANGES = 6
MAX_SPAN = 1024


@dataclass(frozen=True)
class Group:
    references: tuple[int, ...]
    predictions: tuple[int, ...]


def _text(edit):
    return edit.original_text, edit.corrected_text


def _eligible(edit):
    return (
        edit.line_number is not None
        and edit.type in EditType
        and edit.type not in ("italicize", "reordering")
        and bool(edit.original_text)
        and edit.original_text != edit.corrected_text
        and max(map(len, _text(edit))) <= MAX_SPAN
    )


def _allowed(ref, pred):
    return pred.type in (getattr(ref, "acceptable_types", None) or [ref.type])


def _compatible(ref, pred):
    if _allowed(ref, pred):
        return True
    # A compound replacement can include a standalone insertion or deletion.
    # Permit that label only for a component that actually does just that.
    if ref.type != "replacement" or pred.type not in ("insertion", "deletion"):
        return False
    short, long = _text(pred)
    if pred.type == "deletion":
        short, long = long, short
    prefix = len(commonprefix((short, long)))
    return len(short) < len(long) and long.endswith(short[prefix:])


def _same_effect(source, target, before, after):
    """Prove a literal substitution, allowing unchanged context at either end."""
    if len(target) - len(source) != len(after) - len(before):
        return False
    if before in source:
        return (
            source.find(before) == source.rfind(before)
            and source.replace(before, after, 1) == target
        )
    if source in before:
        return (
            before.find(source) == before.rfind(source)
            and before.replace(source, target, 1) == after
        )

    # The two spans may overlap at an edge (e.g. "trees against" and
    # "poplar trees"). Align the first changed character and check both
    # the overlapping original and the whole result, including outer context.
    offset = len(commonprefix((source, target))) - len(commonprefix((before, after)))
    left = before[: max(0, -offset)]
    right = before[max(0, len(source) - offset) :]
    start = max(0, offset)
    full = left + source + right
    overlap = before[len(left) : len(before) - len(right)]
    return (
        bool(overlap)
        and source.find(overlap) == source.rfind(overlap)
        and full.startswith(before, start)
        and full[:start] + after + full[start + len(before) :] == left + target + right
    )


@lru_cache(maxsize=4096)
def _states(source, target):
    """All intermediate texts obtained by applying subsets of the exact changes."""
    ops = []
    for op, i, j, k, end in SequenceMatcher(
        None, source, target, autojunk=False
    ).get_opcodes():
        # A word substitution and an adjacent punctuation change can share
        # one diff block. Keep the word whole, with a separate trailing mark.
        if op == "replace":
            old = re.fullmatch(r"(\w+)([^\w\s]*)", source[i:j])
            new = re.fullmatch(r"(\w+)([^\w\s]*)", target[k:end])
            if old and new and old[2] != new[2]:
                a, b = i + old.end(1), k + new.end(1)
                ops.append((op, i, a, k, b))
                i, k = a, b
        ops.append((op, i, j, k, end))
    changes = sum(op != "equal" for op, *_ in ops)
    if not 2 <= changes <= MAX_CHANGES:
        return ()
    states = []
    for mask in range(1 << changes):
        bit = 1
        pieces = []
        for op, i, j, k, end in ops:
            if op == "equal":
                pieces.append(source[i:j])
            else:
                pieces.append(target[k:end] if mask & bit else source[i:j])
                bit <<= 1
        states.append("".join(pieces))
    return tuple(states)


def _covers(whole, parts):
    """Find complete, disjoint covers, including edits against intermediate text."""
    states = _states(*_text(whole))
    if not states:
        return
    full = len(states) - 1
    # A part can quote the original text or the result of earlier parts.
    # Record which changes it requires and which it contributes.
    steps = []
    for index, part in parts:
        before, after = _text(part)
        for required, source in enumerate(states):
            remaining = full ^ required
            added = remaining
            while added:
                if added != full and _same_effect(
                    source, states[required | added], before, after
                ):
                    steps.append((index, required, added))
                added = (added - 1) & remaining

    pending = [(0, frozenset())]
    visited = set(pending)
    while pending:
        covered, used = pending.pop()
        if covered == full:
            yield tuple(sorted(used))
            continue
        for index, required, added in steps:
            if index in used or required & ~covered or added & covered:
                continue
            step = (covered | added, used | {index})
            if step not in visited:
                visited.add(step)
                pending.append(step)


def find_groups(
    references: list[EditOperation], predictions: list[EditOperation]
) -> list[Group]:
    """Reserve complete groups before the ordinary greedy one-to-one matcher."""
    refs = {i: e for i, e in enumerate(references) if _eligible(e)}
    preds = {i: e for i, e in enumerate(predictions) if _eligible(e)}
    candidates = set()
    for split, wholes, components in ((True, refs, preds), (False, preds, refs)):
        for index, whole in wholes.items():
            parts = []
            for i, part in components.items():
                if abs(whole.line_number - part.line_number) > 3:
                    continue
                if not (_compatible(whole, part) if split else _allowed(part, whole)):
                    continue
                parts.append((i, part))
            if len(parts) < 2:
                continue
            # Don't turn duplicate fragments into extra credit when a full
            # single edit is already available at the same location.
            if any(
                part.line_number == whole.line_number
                and _same_effect(*_text(whole), *_text(part))
                for _, part in parts
            ):
                continue
            # Identical submissions are interchangeable for a cover. Keep
            # just one candidate and leave duplicates for the normal grader.
            distinct = {}
            for i, part in parts:
                distinct.setdefault((part.line_number, *_text(part)), (i, part))
            for cover in _covers(whole, distinct.values()):
                lines = [components[i].line_number for i in cover]
                if max(lines) - min(lines) > 1:
                    continue
                candidates.add(
                    Group((index,), cover) if split else Group(cover, (index,))
                )

    def priority(group):
        distance = max(
            abs(refs[r].line_number - preds[p].line_number)
            for r in group.references
            for p in group.predictions
        )
        return (
            distance,
            -len(group.references),
            len(group.predictions),
            group.references,
            group.predictions,
        )

    selected = []
    used_refs, used_preds = set(), set()
    for group in sorted(candidates, key=priority):
        if used_refs.intersection(group.references) or used_preds.intersection(
            group.predictions
        ):
            continue
        selected.append(group)
        used_refs.update(group.references)
        used_preds.update(group.predictions)
    return selected
