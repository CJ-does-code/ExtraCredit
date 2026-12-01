"""Two independent optional Python extensions for 3NF.

Task 1 checks whether a relation violates 3NF.
Task 2 produces a 3NF decomposition when needed.
Neither function requires an API key. Implementations are intentionally omitted.
"""

from itertools import combinations

from .fd_tools import attribute_closure, remove_redundant_fds, split_rhs


def _normalize_input(attributes, functional_dependencies):
    if not isinstance(attributes, list) or not all(isinstance(a, str) for a in attributes):
        raise ValueError("attributes must be a list of attribute names")
    if len(set(attributes)) != len(attributes):
        raise ValueError("attributes must be unique")
    if not isinstance(functional_dependencies, list):
        raise ValueError("functional_dependencies must be a list")

    attribute_set = set(attributes)
    normalized = split_rhs(functional_dependencies)
    for fd in normalized:
        lhs = set(fd["lhs"])
        rhs = set(fd["rhs"])
        if not lhs:
            raise ValueError("An FD must have a nonempty left-hand side")
        if not rhs <= attribute_set or not lhs <= attribute_set:
            raise ValueError("FD attributes must be in the relation")
    return normalized


def _candidate_keys(attributes, functional_dependencies):
    """Return minimal candidate keys in deterministic size/name order."""
    attribute_set = set(attributes)
    keys = []
    for size in range(len(attributes) + 1):
        for key_tuple in combinations(sorted(attributes), size):
            key = set(key_tuple)
            if attribute_closure(key, functional_dependencies) != attribute_set:
                continue
            if any(existing <= key for existing in keys):
                continue
            keys.append(key)
    return keys


def _fd_is_preserved(fd, relations):
    """Check whether an FD is preserved by at least one projected relation."""
    lhs = set(fd["lhs"])
    rhs = set(fd["rhs"])
    return any(lhs | rhs <= set(relation["attributes"]) for relation in relations)


def _is_lossless_join(original_attributes, candidate_keys, relations):
    """Apply the standard chase table test using only the supplied FDs."""
    return any(
        set(key) <= set(relation["attributes"])
        for key in candidate_keys
        for relation in relations
    )


def _minimal_basis(functional_dependencies):
    """Compute a singleton-RHS minimal basis, including left-side reduction."""
    minimal, _ = remove_redundant_fds(functional_dependencies)
    reduced = []

    for fd in minimal:
        lhs = set(fd["lhs"])
        rhs = set(fd["rhs"])
        for attribute in sorted(lhs):
            reduced_lhs = lhs - {attribute}
            if not reduced_lhs:
                continue
            others = [
                {"lhs": item["lhs"], "rhs": item["rhs"]}
                for item in reduced
                if item is not fd
            ]
            remaining = [
                item for item in minimal
                if item is not fd
            ]
            test_fds = others + remaining
            test_fds = test_fds + [{"lhs": sorted(reduced_lhs), "rhs": sorted(rhs)}]
            if attribute in attribute_closure(reduced_lhs, test_fds):
                lhs = reduced_lhs
        reduced.append({"lhs": sorted(lhs), "rhs": sorted(rhs)})

    minimal, _ = remove_redundant_fds(reduced)
    return minimal


def find_3nf_violations(attributes, functional_dependencies):
    """Task 1 (+1 point): return detected 3NF violations, or [] if none.

    attributes: list of attribute names, e.g. ["A", "B", "C"].
    functional_dependencies: list of {"lhs": [...], "rhs": [...]} dictionaries.
    Add tests for both a passing and a failing relation.
    """
    fds = _normalize_input(attributes, functional_dependencies)
    candidate_keys = _candidate_keys(attributes, fds)
    prime_attributes = set().union(*candidate_keys) if candidate_keys else set()
    violations = []

    for fd in fds:
        lhs = set(fd["lhs"])
        rhs = set(fd["rhs"])
        if lhs <= set() or not rhs:
            continue
        rhs_attribute = next(iter(rhs))
        is_superkey = any(key <= lhs for key in candidate_keys)
        if not is_superkey and rhs_attribute not in prime_attributes:
            violations.append({
                "lhs": sorted(lhs),
                "rhs": sorted(rhs),
                "reason": "non-superkey determinant and non-prime attribute",
            })
    return violations


def decompose_to_3nf(attributes, functional_dependencies):
    """Task 2 (+2 points total): return a correct 3NF decomposition.

    Decompose if the relation violates 3NF; otherwise preserve the relation.
    Verify the resulting relations with test cases. You may use fd_tools.py.
    """
    fds = _normalize_input(attributes, functional_dependencies)
    if not find_3nf_violations(attributes, fds):
        return [{"attributes": sorted(attributes)}]

    minimal_basis = _minimal_basis(fds)

    relation_attrs = {}
    for fd in minimal_basis:
        lhs = sorted(set(fd["lhs"]))
        rhs = sorted(set(fd["rhs"]))
        relation_attributes = tuple(sorted(set(lhs) | set(rhs)))
        relation_attrs.setdefault(relation_attributes, None)

    relations = [
        {"attributes": list(relation_attributes)}
        for relation_attributes in relation_attrs
    ]

    candidate_keys = _candidate_keys(attributes, fds)
    if candidate_keys and not _is_lossless_join(attributes, candidate_keys, relations):
        key_relation = list(candidate_keys[0])
        if key_relation not in [relation["attributes"] for relation in relations]:
            relations.append({"attributes": sorted(key_relation)})

    # Remove duplicate/extra schemas if the FD set is empty or degenerate.
    unique = []
    seen = set()
    for relation in relations:
        key = tuple(relation["attributes"])
        if key not in seen:
            seen.add(key)
            unique.append(relation)
    return unique
