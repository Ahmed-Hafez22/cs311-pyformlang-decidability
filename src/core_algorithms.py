"""Core decidability algorithms for DFAs constructed with ``pyformlang``.

Implements:
    1. Core Algorithm (1) — ``decide_dfa_emptiness`` (E_DFA):
       4-step BFS reachability over ``dfa.start_states``, ``dfa.final_states``,
       ``dfa.symbols``, and ``dfa.to_dict()``, returning a shortest witness word
       when L(D) != empty set and cross-checking against ``dfa.is_empty()``.
    2. Core Algorithm (2) — ``decide_dfa_equivalence`` (EQ_DFA):
       Product Construction D1 x D2 over Sigma_1 U Sigma_2 with explicit sink
       handling and XOR final states (p in F1) ^ (q in F2) for the symmetric
       difference (L1 \\ L2) U (L2 \\ L1), reduced to E_DFA via
       ``decide_dfa_emptiness`` and cross-checked against Pyformlang's
       Hopcroft-based ``is_equivalent_to``.
"""

from __future__ import annotations

from collections import deque
from collections.abc import Iterable

from pyformlang.finite_automaton import DeterministicFiniteAutomaton, State, Symbol

# Unique sentinel representing an implicit missing/sink state during product
# construction over partial DFAs or mismatched alphabets.
_SINK_SENTINEL = "__PRODUCT_SINK__"


def _sorted_symbols(symbols: Iterable[Symbol]) -> list[Symbol]:
    """Return deterministic symbol ordering so BFS witnesses are reproducible."""
    return sorted(symbols, key=lambda sym: str(sym.value))


def _reconstruct_witness(
    start_states: set[State],
    target: State,
    parent: dict[State, tuple[State, str]],
) -> list[str]:
    """Backtrack BFS parent pointers from an accepting state to a start state."""
    witness: list[str] = []
    cursor = target
    while cursor not in start_states:
        prev_state, symbol_str = parent[cursor]
        witness.append(symbol_str)
        cursor = prev_state
    witness.reverse()
    return witness


def decide_dfa_emptiness(
    dfa: DeterministicFiniteAutomaton,
) -> tuple[bool, list[str] | None]:
    """Decide E_DFA = {<D> : L(D) = empty set} via 4-step BFS reachability.

    Operates directly over Pyformlang's ``dfa.start_states``,
    ``dfa.final_states``, ``dfa.symbols``, and ``dfa.to_dict()``.

    Steps:
        1. Initialize ``queue`` (``collections.deque``) and ``visited`` set from
           ``dfa.start_states`` with parent pointers for shortest-path recovery.
        2. Traverse all reachable transitions in ``dfa.to_dict()`` over sorted
           ``dfa.symbols``.
        3. Check whether ``visited & dfa.final_states`` is non-empty:
           - If non-empty: halt and return ``(False, shortest_witness_word)``.
           - If empty after BFS exhausts reachable states: return ``(True, None)``.
        4. Cross-check the boolean decision against ``dfa.is_empty()``.
    """
    start_states = set(dfa.start_states)
    final_states = set(dfa.final_states)
    trans_dict = dfa.to_dict()
    ordered_symbols = _sorted_symbols(dfa.symbols)

    # Step 1: Initialize BFS queue and visited set from q_0
    visited: set[State] = set(start_states)
    queue: deque[State] = deque(sorted(start_states, key=lambda st: str(st.value)))
    parent: dict[State, tuple[State, str]] = {}

    # Immediate check: if q_0 in F, epsilon (empty word []) is accepted
    immediate_finals = visited & final_states
    if immediate_finals:
        if dfa.is_empty():
            raise RuntimeError(
                "Emptiness cross-check mismatch: start state is final, "
                "but dfa.is_empty() returned True."
            )
        return False, []

    # Step 2: BFS traversal across reachable transitions over Sigma
    first_final_reached: State | None = None
    while queue and first_final_reached is None:
        current = queue.popleft()
        state_transitions = trans_dict.get(current, {})

        for symbol in ordered_symbols:
            next_state = state_transitions.get(symbol)
            if next_state is None or next_state in visited:
                continue

            visited.add(next_state)
            parent[next_state] = (current, str(symbol.value))

            if next_state in final_states:
                first_final_reached = next_state
                break

            queue.append(next_state)

    # Step 3: Decide via visited & dfa.final_states
    reachable_finals = visited & final_states
    if reachable_finals:
        target = first_final_reached if first_final_reached is not None else next(iter(reachable_finals))
        witness_word = _reconstruct_witness(start_states, target, parent)
        is_empty_result = False
        result: tuple[bool, list[str] | None] = (False, witness_word)
    else:
        is_empty_result = True
        result = (True, None)

    # Step 4: Cross-check against Pyformlang's built-in dfa.is_empty()
    pyformlang_empty = dfa.is_empty()
    if is_empty_result != pyformlang_empty:
        raise RuntimeError(
            f"Emptiness cross-check mismatch: BFS returned {is_empty_result}, "
            f"but dfa.is_empty() returned {pyformlang_empty}."
        )

    return result


def complete_dfa_over_alphabet(
    dfa: DeterministicFiniteAutomaton,
    alphabet: Iterable[Symbol],
) -> DeterministicFiniteAutomaton:
    """Return a total copy of ``dfa`` over ``alphabet`` using an explicit sink state.

    Pyformlang's Hopcroft-based ``is_equivalent_to`` compares minimal transition
    maps directly and can treat partial DFAs differently from total DFAs with an
    explicit dead state. Completing both DFAs over Sigma_1 U Sigma_2 normalizes
    them for exact language-level comparison.
    """
    target_alphabet = set(dfa.symbols) | set(alphabet)
    completed = DeterministicFiniteAutomaton()
    trans_dict = dfa.to_dict()

    sink_name = "__COMPLETE_SINK__"
    existing_values = {st.value for st in dfa.states}
    while sink_name in existing_values:
        sink_name += "_"
    sink_state = State(sink_name)

    if dfa.start_states:
        for st in dfa.start_states:
            completed.add_start_state(st)
    else:
        completed.add_start_state(sink_state)

    for st in dfa.final_states:
        completed.add_final_state(st)

    needs_sink = not dfa.start_states
    states_to_fill = set(dfa.states) | set(dfa.start_states)
    for state in states_to_fill:
        state_map = trans_dict.get(state, {})
        for sym in target_alphabet:
            if sym in state_map:
                completed.add_transition(state, sym, state_map[sym])
            else:
                completed.add_transition(state, sym, sink_state)
                needs_sink = True

    if needs_sink:
        for sym in target_alphabet:
            completed.add_transition(sink_state, sym, sink_state)

    return completed


def build_symmetric_difference_dfa(
    dfa1: DeterministicFiniteAutomaton,
    dfa2: DeterministicFiniteAutomaton,
) -> DeterministicFiniteAutomaton:
    """Construct Product Automaton D1 x D2 for (L1 \\ L2) U (L2 \\ L1).

    Each state is a Pyformlang ``State((p, q))`` over Sigma = Sigma_1 U Sigma_2,
    routing missing transitions in partial DFAs to an explicit non-accepting
    sink sentinel. A product state ``State((p, q))`` is marked final iff
    ``(p in F1) ^ (q in F2)`` (XOR).
    """
    trans1 = dfa1.to_dict()
    trans2 = dfa2.to_dict()
    finals1 = set(dfa1.final_states)
    finals2 = set(dfa2.final_states)
    unified_symbols = _sorted_symbols(dfa1.symbols | dfa2.symbols)

    q0_1: object = next(iter(dfa1.start_states)) if dfa1.start_states else _SINK_SENTINEL
    q0_2: object = next(iter(dfa2.start_states)) if dfa2.start_states else _SINK_SENTINEL

    def _is_accepting_pair(p: object, q: object) -> bool:
        in_f1 = isinstance(p, State) and p in finals1
        in_f2 = isinstance(q, State) and q in finals2
        return in_f1 ^ in_f2

    product = DeterministicFiniteAutomaton()
    start_pair = (q0_1, q0_2)
    start_product_state = State(start_pair)
    product.add_start_state(start_product_state)
    if _is_accepting_pair(*start_pair):
        product.add_final_state(start_product_state)

    visited_pairs: set[tuple[object, object]] = {start_pair}
    queue: deque[tuple[object, object]] = deque([start_pair])

    while queue:
        p, q = queue.popleft()
        src_state = State((p, q))

        for sym in unified_symbols:
            next_p: object = (
                trans1.get(p, {}).get(sym, _SINK_SENTINEL)
                if isinstance(p, State)
                else _SINK_SENTINEL
            )
            next_q: object = (
                trans2.get(q, {}).get(sym, _SINK_SENTINEL)
                if isinstance(q, State)
                else _SINK_SENTINEL
            )
            next_pair = (next_p, next_q)
            dst_state = State(next_pair)

            if next_pair not in visited_pairs:
                visited_pairs.add(next_pair)
                queue.append(next_pair)
                if _is_accepting_pair(next_p, next_q):
                    product.add_final_state(dst_state)

            product.add_transition(src_state, sym, dst_state)

    return product


def decide_dfa_equivalence(
    dfa1: DeterministicFiniteAutomaton,
    dfa2: DeterministicFiniteAutomaton,
) -> tuple[bool, list[str] | None]:
    """Decide EQ_DFA = {<D1, D2> : L(D1) = L(D2)} via Product Construction.

    Steps:
        1. Construct the symmetric-difference Product Automaton ``D1 x D2``
           with XOR final condition ``(p in F1) ^ (q in F2)``.
        2. Run ``decide_dfa_emptiness(product_dfa)``:
           - If empty: return ``(True, None)`` because L(D1) = L(D2).
           - If non-empty: return ``(False, counterexample_word)`` where
             ``counterexample_word`` is a shortest string in (L1 \\ L2) U (L2 \\ L1).
        3. Cross-check against Pyformlang's Hopcroft-based ``is_equivalent_to``
           (normalizing partial/mismatched-alphabet DFAs onto Sigma_1 U Sigma_2).
    """
    product_dfa = build_symmetric_difference_dfa(dfa1, dfa2)
    is_equiv, counterexample = decide_dfa_emptiness(product_dfa)

    # Cross-check against Pyformlang's built-in is_equivalent_to().
    # Note: When both DFAs recognize the empty language, Pyformlang's
    # minimize() represents a 0-final-state DFA differently depending on whether
    # transitions exist ({TRASH} vs {Empty}), which can cause is_equivalent_to()
    # to return False on two empty DFAs; we handle that case via is_empty().
    unified_alphabet = dfa1.symbols | dfa2.symbols
    norm1 = complete_dfa_over_alphabet(dfa1, unified_alphabet)
    norm2 = complete_dfa_over_alphabet(dfa2, unified_alphabet)
    if norm1.is_empty() and norm2.is_empty():
        pyformlang_equiv = True
    else:
        pyformlang_equiv = norm1.is_equivalent_to(norm2)

    if is_equiv != pyformlang_equiv:
        raise RuntimeError(
            f"Equivalence cross-check mismatch: Product+BFS returned {is_equiv}, "
            f"but Pyformlang is_equivalent_to returned {pyformlang_equiv}."
        )

    return is_equiv, counterexample
