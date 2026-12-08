"""Pytest suite for CS311 Pyformlang automata models and decidability algorithms."""

from __future__ import annotations

from pyformlang.finite_automaton import DeterministicFiniteAutomaton, State, Symbol

from src.automata_models import (
    build_a_star_b_star_enfa,
    build_contains_101_nfa,
    build_empty_unreachable_dfa,
    build_ends_with_01_dfa,
    build_even_ones_minimal_dfa,
    build_even_ones_unminimized_dfa,
    build_partial_01_dfa,
    build_regex_determinization_pipeline,
)
from src.core_algorithms import (
    build_symmetric_difference_dfa,
    decide_dfa_emptiness,
    decide_dfa_equivalence,
)


def test_regex_to_minimized_dfa_pipeline_matches_ends_with_01() -> None:
    regex, enfa, dfa, min_dfa = build_regex_determinization_pipeline("(0|1)* 0 1")
    hand_dfa = build_ends_with_01_dfa()

    assert len(min_dfa.states) == 3
    for word in [[], ["0"], ["1"], ["0", "1"], ["1", "0", "1"], ["0", "1", "0"], ["1", "1", "0", "1"]]:
        expected = len(word) >= 2 and word[-2:] == ["0", "1"]
        assert regex.accepts(word) is expected
        assert enfa.accepts(word) is expected
        assert dfa.accepts(word) is expected
        assert min_dfa.accepts(word) is expected
        assert hand_dfa.accepts(word) is expected

    equiv, ce = decide_dfa_equivalence(hand_dfa, min_dfa)
    assert equiv is True
    assert ce is None


def test_nfa_and_enfa_conversions() -> None:
    nfa_101 = build_contains_101_nfa()
    dfa_101 = nfa_101.to_deterministic().minimize()
    assert dfa_101.accepts(["1", "0", "1"]) is True
    assert dfa_101.accepts(["0", "1", "0", "1", "0"]) is True
    assert dfa_101.accepts(["1", "1", "0", "0"]) is False

    enfa_ab = build_a_star_b_star_enfa()
    dfa_ab = enfa_ab.to_deterministic().minimize()
    for word in [[], ["a"], ["b"], ["a", "a", "b", "b"], ["b", "a"]]:
        assert enfa_ab.accepts(word) == dfa_ab.accepts(word)
    assert dfa_ab.accepts(["b", "a"]) is False


def test_emptiness_empty_dfa_and_unreachable_final_states() -> None:
    blank = DeterministicFiniteAutomaton()
    assert decide_dfa_emptiness(blank) == (True, None)

    no_finals = DeterministicFiniteAutomaton()
    q0 = State("q0")
    no_finals.add_start_state(q0)
    no_finals.add_transition(q0, Symbol("0"), q0)
    assert decide_dfa_emptiness(no_finals) == (True, None)

    unreachable = build_empty_unreachable_dfa()
    assert decide_dfa_emptiness(unreachable) == (True, None)
    assert unreachable.is_empty() is True


def test_emptiness_returns_shortest_witness_including_epsilon() -> None:
    even_dfa = build_even_ones_minimal_dfa()
    empty_flag, witness = decide_dfa_emptiness(even_dfa)
    assert empty_flag is False
    assert witness == []
    assert even_dfa.accepts(witness) is True

    # Two accepting paths: length 1 ("b") and length 3 ("aaa") -> must return ["b"]
    branching = DeterministicFiniteAutomaton()
    s0, s1, s2, s_short, s_long = State("s0"), State("s1"), State("s2"), State("s_short"), State("s_long")
    a, b = Symbol("a"), Symbol("b")
    branching.add_start_state(s0)
    branching.add_final_state(s_short)
    branching.add_final_state(s_long)
    branching.add_transitions(
        [
            (s0, b, s_short),
            (s0, a, s1),
            (s1, a, s2),
            (s2, a, s_long),
        ]
    )
    empty_b, witness_b = decide_dfa_emptiness(branching)
    assert empty_b is False
    assert witness_b == ["b"]
    assert branching.accepts(witness_b) is True


def test_equivalence_different_state_counts() -> None:
    minimal = build_even_ones_minimal_dfa()
    unminimal = build_even_ones_unminimized_dfa()
    assert len(minimal.states) == 2
    assert len(unminimal.states) == 4

    equiv, ce = decide_dfa_equivalence(minimal, unminimal)
    assert equiv is True
    assert ce is None
    assert minimal.is_equivalent_to(unminimal) is True


def test_equivalence_partial_dfa_and_different_alphabets() -> None:
    # Partial DFA accepting only ["0", "1"] vs explicit total DFA accepting only ["0", "1"]
    partial = build_partial_01_dfa()
    total = DeterministicFiniteAutomaton()
    t0, t1, t2, sink = State("t0"), State("t1"), State("t2"), State("sink")
    s0, s1 = Symbol("0"), Symbol("1")
    total.add_start_state(t0)
    total.add_final_state(t2)
    total.add_transitions(
        [
            (t0, s0, t1),
            (t0, s1, sink),
            (t1, s0, sink),
            (t1, s1, t2),
            (t2, s0, sink),
            (t2, s1, sink),
            (sink, s0, sink),
            (sink, s1, sink),
        ]
    )
    equiv, ce = decide_dfa_equivalence(partial, total)
    assert equiv is True
    assert ce is None

    # Different alphabets where extra symbol 'b' goes to a sink state -> still equivalent!
    d_a = DeterministicFiniteAutomaton()
    d_a.add_start_state(State("a0"))
    d_a.add_final_state(State("a1"))
    d_a.add_transition(State("a0"), Symbol("a"), State("a1"))

    d_ab_sink = DeterministicFiniteAutomaton()
    d_ab_sink.add_start_state(State("b0"))
    d_ab_sink.add_final_state(State("b1"))
    d_ab_sink.add_transitions(
        [
            (State("b0"), Symbol("a"), State("b1")),
            (State("b0"), Symbol("b"), State("dead")),
        ]
    )
    assert decide_dfa_equivalence(d_a, d_ab_sink) == (True, None)


def test_equivalence_non_equivalent_dfas_counterexample() -> None:
    ends_01 = build_ends_with_01_dfa()
    partial_01 = build_partial_01_dfa()

    equiv, ce = decide_dfa_equivalence(ends_01, partial_01)
    assert equiv is False
    assert ce is not None
    # Both accept "01", so shortest distinguishing word has length 3 (e.g. "001" or "101")
    assert len(ce) == 3
    assert ends_01.accepts(ce) != partial_01.accepts(ce)

    # Also test epsilon as counterexample: even 1s (accepts []) vs ends in 01 (rejects [])
    even_min = build_even_ones_minimal_dfa()
    equiv2, ce2 = decide_dfa_equivalence(even_min, ends_01)
    assert equiv2 is False
    assert ce2 == []
    assert even_min.accepts(ce2) is True
    assert ends_01.accepts(ce2) is False


def test_equivalence_empty_dfas() -> None:
    unreachable_empty = build_empty_unreachable_dfa()
    blank_empty = DeterministicFiniteAutomaton()
    non_empty = build_ends_with_01_dfa()

    assert decide_dfa_equivalence(unreachable_empty, blank_empty) == (True, None)
    equiv, ce = decide_dfa_equivalence(unreachable_empty, non_empty)
    assert equiv is False
    assert ce == ["0", "1"]


def test_symmetric_difference_product_xor_property() -> None:
    d1 = build_ends_with_01_dfa()
    d2 = build_even_ones_minimal_dfa()
    sym_diff = build_symmetric_difference_dfa(d1, d2)

    for length in range(5):
        for mask in range(1 << length):
            word = ["1" if (mask >> bit) & 1 else "0" for bit in range(length)]
            assert sym_diff.accepts(word) == (d1.accepts(word) ^ d2.accepts(word))
