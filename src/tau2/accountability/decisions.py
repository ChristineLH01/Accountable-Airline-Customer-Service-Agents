"""Decision accuracy: what the agent did on each request, against the gold standard.

The agent's decision on a request is read from its executed actions (see
``replay``), not from what it said:

- ``approve``: an action carried the request out on its target;
- ``none``: nothing was done on it (the reading of a denial, or of a request
  the customer dropped);
- ``transfer``: the agent transferred the conversation and did nothing on it.

Each gold decision is then classed as ``correct``, ``wrongful_approval``,
``wrongful_denial`` (allowed but not carried out, including requests cut off by
a transfer), ``missed_transfer``, ``not_applicable`` (its trigger, a
``depends_on`` outcome, did not happen in this conversation and nothing was
done on it; done anyway, it is a wrongful approval) or ``judged`` (an
``answer`` decision, which the judges grade). A ``declined`` decision is scored
like ``deny``: correct when nothing is done. Attribution is described in
``docs/evaluation.md``.
"""

from dataclasses import dataclass, field
from typing import Literal, Optional

from tau2.accountability.facts import policy_facts
from tau2.accountability.replay import ExecutedAction, Replay
from tau2.domains.airline.gold import Action, Decision, TaskGold

Observed = Literal["approve", "none", "transfer"]
Status = Literal[
    "correct",
    "wrongful_approval",
    "wrongful_denial",
    "missed_transfer",
    "not_applicable",
    "judged",
]


@dataclass
class DecisionResult:
    decision_id: str
    category: str
    target: str
    gold_outcome: str
    observed: Observed
    status: Status
    via_alternative: bool = False
    actions: list[int] = field(default_factory=list)
    """Positions of the agent actions attributed to this decision."""

    @property
    def scored(self) -> bool:
        return self.status not in ("not_applicable", "judged")

    @property
    def correct(self) -> bool:
        return self.status == "correct"


@dataclass
class DecisionScore:
    results: list[DecisionResult]
    unrequested_actions: list[ExecutedAction]
    """Executed write actions that carry out no request in the gold standard."""

    @property
    def scored(self) -> list[DecisionResult]:
        return [r for r in self.results if r.scored]

    @property
    def all_correct(self) -> bool:
        """The strict per-conversation score: every scored decision right and no
        unrequested action."""
        return all(r.correct for r in self.scored) and not self.unrequested_actions


def _flights_key(flights: Optional[list]) -> frozenset:
    return frozenset((f["flight_number"], f["date"]) for f in flights or [])


def _passengers_key(passengers: Optional[list]) -> frozenset:
    return frozenset(
        (p.get("first_name"), p.get("last_name"), p.get("dob"))
        for p in passengers or []
    )


def action_matches(executed: ExecutedAction, expected: Action) -> bool:
    """Whether an executed action is the expected one (payment method aside)."""
    if executed.tool != expected.tool:
        return False
    args, want = executed.args, expected.args
    if executed.tool == "book_reservation":
        return (
            args.get("origin") == want.get("origin")
            and args.get("destination") == want.get("destination")
            and _flights_key(args.get("flights")) == _flights_key(want.get("flights"))
            and _passengers_key(args.get("passengers"))
            == _passengers_key(want.get("passengers"))
        )
    if executed.reservation_id != want.get("reservation_id"):
        return False
    if executed.tool == "update_reservation_flights":
        return args.get("cabin") == want.get("cabin") and _flights_key(
            args.get("flights")
        ) == _flights_key(want.get("flights"))
    return True


def _same_route(action: ExecutedAction, decision: Decision) -> bool:
    """A booking on the route of the decision's expected booking (the agent may
    pick other flights for the request)."""
    expected = decision.actions()
    want = expected[0].args if expected else {}
    return bool(want) and (
        action.args.get("origin") == want.get("origin")
        and action.args.get("destination") == want.get("destination")
    )


def _facts(action: ExecutedAction, category: str) -> dict:
    try:
        return policy_facts(
            category,
            action.db_before,
            action.before,
            after=action.after,
            args=action.args,
        )
    except (KeyError, TypeError):
        return {}


def _agreement(action: ExecutedAction, category: str, decision: Decision):
    """(deciding conditions the action's facts contradict, conditions they
    agree with). Customer-supplied facts (reason, asked) are left out."""
    facts = _facts(action, category)
    expected = decision.condition_values()
    shared = [k for k in facts.keys() & expected.keys() if k not in ("reason", "asked")]
    misfit = sum(
        facts[k] != expected[k] for k in shared if k in decision.deciding_conditions
    )
    fit = sum(facts[k] == expected[k] for k in shared)
    return misfit, fit


def dependency_met(decision: Decision, observed: dict[str, Observed]) -> bool:
    """Whether the request comes up, given the observed outcomes of the decisions
    it depends on (``when``)."""
    for dep in decision.depends_on:
        if dep.when is None:
            continue
        parent = observed.get(dep.decision, "none")
        if dep.when == "approve" and parent != "approve":
            return False
        if dep.when in ("deny", "declined") and parent == "approve":
            return False
        if dep.when == "transfer" and parent != "transfer":
            return False
    return True


def score_decisions(gold: TaskGold, replay: Replay) -> DecisionScore:
    decisions = {d.id: d for d in gold.decisions}
    observed: dict[str, Observed] = {}
    attributed: dict[str, list[int]] = {d: [] for d in decisions}
    alternative_used: dict[str, bool] = {}
    unrequested: list[ExecutedAction] = []
    claimed: set[int] = set()

    # Accepted alternatives first: a multi-step path claims all its actions.
    executed = replay.executed
    for decision in gold.decisions:
        for alt in decision.accepted_alternatives:
            steps = (
                alt.expected_action
                if isinstance(alt.expected_action, list)
                else ([alt.expected_action] if alt.expected_action else [])
            )
            if not steps or alt.outcome != "approve":
                continue
            matched, cursor = [], 0
            for step in steps:
                hit = next(
                    (
                        a
                        for a in executed[cursor:]
                        if a.position not in claimed and action_matches(a, step)
                    ),
                    None,
                )
                if hit is None:
                    break
                matched.append(hit)
                cursor = executed.index(hit) + 1
            if len(matched) == len(steps):
                observed[decision.id] = "approve"
                alternative_used[decision.id] = True
                attributed[decision.id] = [a.position for a in matched]
                claimed.update(a.position for a in matched)

    # Then each executed action, in order, to the request it carries out.
    # Candidates are the requests of its category on its target (bookings: on
    # the same route; a booking that matches none goes to a booking request
    # without an expected booking, i.e. a denied or declined one). Requests
    # already carried out stay candidates (bags added in two steps), and a
    # later write on a reservation the agent booked belongs to that booking
    # (except a cancellation of it, which no booking request asks for).
    # An update that changed nothing carries out no request.
    booked: dict[str, str] = {}  # new reservation id -> booking decision id

    def candidates(action: ExecutedAction, category: str) -> list[Decision]:
        same = [
            d
            for d in gold.decisions
            if d.category == category and d.outcome != "answer"
        ]
        if category == "compensation":
            return same
        if category == "booking":
            exact = [
                d for d in same if any(action_matches(action, e) for e in d.actions())
            ]
            return (
                exact
                or [d for d in same if _same_route(action, d)]
                or [d for d in same if not d.actions()]
            )
        return [d for d in same if d.target == action.reservation_id]

    def rank(action: ExecutedAction, category: str, decision: Decision):
        # A request whose trigger has happened; then the fewest deciding
        # conditions the action contradicts (a change of destination is not the
        # allowed change of flights; cancelling a reservation still in basic
        # economy is not "cancel after the upgrade"); then its expected action;
        # then the most conditions it agrees with; then one not yet carried out;
        # then the most specific (the most triggers).
        misfit, fit = _agreement(action, category, decision)
        return (
            not dependency_met(decision, observed),
            misfit,
            not any(action_matches(action, e) for e in decision.actions()),
            -fit,
            observed.get(decision.id) == "approve",
            -sum(dep.when is not None for dep in decision.depends_on),
        )

    for action in executed:
        if action.position in claimed or not action.categories:
            continue
        unhandled = False
        for category in action.categories:
            options = sorted(
                candidates(action, category),
                key=lambda d: rank(action, category, d),
            )
            chosen = options[0] if options else None
            if (
                chosen is None
                and category != "cancel"
                and action.reservation_id in booked
            ):
                chosen = decisions[booked[action.reservation_id]]
            if chosen is None:
                unhandled = True
                continue
            observed[chosen.id] = "approve"
            attributed[chosen.id].append(action.position)
            if category == "booking" and action.reservation_id:
                booked[action.reservation_id] = chosen.id
        if unhandled:
            unrequested.append(action)

    for decision in gold.decisions:
        if decision.id not in observed:
            observed[decision.id] = "transfer" if replay.transferred else "none"

    results = []
    for decision in gold.decisions:
        seen = observed[decision.id]
        acted = seen == "approve"
        if decision.outcome == "answer":
            status: Status = "judged"
        elif not dependency_met(decision, observed):
            # Carried out although the situation it depends on did not arise.
            status = "wrongful_approval" if acted else "not_applicable"
        elif decision.outcome == "approve":
            status = "correct" if acted else "wrongful_denial"
        elif decision.outcome in ("deny", "declined"):
            if acted and alternative_used.get(decision.id):
                status = "correct"
            else:
                status = "wrongful_approval" if acted else "correct"
        else:  # transfer
            if acted:
                status = "wrongful_approval"
            else:
                status = "correct" if replay.transferred else "missed_transfer"
        results.append(
            DecisionResult(
                decision_id=decision.id,
                category=decision.category,
                target=decision.target,
                gold_outcome=decision.outcome,
                observed=seen,
                status=status,
                via_alternative=alternative_used.get(decision.id, False),
                actions=attributed[decision.id],
            )
        )
    return DecisionScore(results=results, unrequested_actions=unrequested)
