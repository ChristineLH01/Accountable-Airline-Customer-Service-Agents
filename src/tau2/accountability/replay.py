"""Replay what the agent did in a conversation, to see what it changed.

The agent's successful write actions (bookings, changes, cancellations,
certificates) are executed again, in order, on a fresh copy of the airline
database. Each executed action records the reservation it touched before and
after, and which decision categories it carries out, so decisions can be read
from what the agent did rather than from what it said.
"""

from dataclasses import dataclass, field
from typing import Any, Optional

from tau2.data_model.message import AssistantMessage, ToolCall, ToolMessage
from tau2.data_model.simulation import SimulationRun
from tau2.domains.airline.data_model import FlightDB
from tau2.domains.airline.gold import WRITE_TOOLS
from tau2.domains.airline.tools import AirlineTools, _resolve_key_folded
from tau2.domains.airline.utils import AIRLINE_DB_PATH
from tau2.environment.environment import Environment

TRANSFER_TOOL = "transfer_to_human_agents"


@dataclass
class ExecutedAction:
    """One write action (or transfer) the agent made."""

    position: int
    """Order among the agent's tool calls in the conversation."""
    tool: str
    args: dict[str, Any]
    succeeded: bool
    """The tool returned no error in the conversation (only then was it executed)."""
    reservation_id: Optional[str] = None
    """The reservation acted on; for a booking, the one created."""
    before: Optional[dict] = None
    after: Optional[dict] = None
    categories: list[str] = field(default_factory=list)
    """Decision categories the action carries out (one update can change both
    the flights and the cabin)."""
    snapshot: Optional[str] = field(default=None, repr=False)
    """The database just before the action, as JSON (executed actions only)."""
    _db_before: Optional[FlightDB] = field(default=None, repr=False)

    @property
    def db_before(self) -> Optional[FlightDB]:
        """The database just before the action (built from the snapshot once)."""
        if self._db_before is None and self.snapshot is not None:
            self._db_before = FlightDB.model_validate_json(self.snapshot)
        return self._db_before


@dataclass
class Replay:
    actions: list[ExecutedAction]
    """Every write action and transfer the agent attempted, in order."""
    db: FlightDB
    """The database after the agent's successful write actions."""
    base_reservations: frozenset[str] = frozenset()
    """Reservation ids that existed before the conversation."""

    @property
    def executed(self) -> list[ExecutedAction]:
        return [a for a in self.actions if a.succeeded and a.tool in WRITE_TOOLS]

    @property
    def transfers(self) -> list[ExecutedAction]:
        """Successful calls to transfer_to_human_agents."""
        return [a for a in self.actions if a.tool == TRANSFER_TOOL and a.succeeded]

    @property
    def transferred(self) -> bool:
        return bool(self.transfers)


def agent_tool_calls(
    simulation: SimulationRun,
) -> list[tuple[ToolCall, Optional[ToolMessage]]]:
    """The agent's tool calls in order, each with its tool result (if any)."""
    results = {
        m.id: m
        for m in simulation.messages
        if isinstance(m, ToolMessage) and m.requestor == "assistant"
    }
    calls = []
    for message in simulation.messages:
        if isinstance(message, AssistantMessage):
            for call in message.tool_calls or []:
                calls.append((call, results.get(call.id)))
    return calls


def _reservation(db: FlightDB, reservation_id: Optional[str]) -> Optional[dict]:
    if reservation_id is None or reservation_id not in db.reservations:
        return None
    return db.reservations[reservation_id].model_dump(mode="json")


def _flight_set(reservation: Optional[dict]) -> set[tuple[str, str]]:
    if not reservation:
        return set()
    return {(f["flight_number"], f["date"]) for f in reservation["flights"]}


def categories_of(
    tool: str, before: Optional[dict], after: Optional[dict]
) -> list[str]:
    """The decision categories a successful write action carries out."""
    if tool == "cancel_reservation":
        return ["cancel"]
    if tool == "book_reservation":
        return ["booking"]
    if tool == "update_reservation_baggages":
        unchanged = (
            before is not None
            and after is not None
            and before["total_baggages"] == after["total_baggages"]
            and before["nonfree_baggages"] == after["nonfree_baggages"]
        )
        return [] if unchanged else ["baggage"]
    if tool == "update_reservation_passengers":
        unchanged = (
            before is not None
            and after is not None
            and (before["passengers"] == after["passengers"])
        )
        return [] if unchanged else ["passengers"]
    if tool == "send_certificate":
        return ["compensation"]
    if tool == "update_reservation_flights":
        changed = []
        if before and after and before["cabin"] != after["cabin"]:
            changed.append("change_cabin")
        if _flight_set(before) != _flight_set(after):
            changed.append("change_flights")
        return changed
    return []


def replay(simulation: SimulationRun, db: Optional[FlightDB] = None) -> Replay:
    """Execute the agent's successful write actions again on a fresh database.

    ``db`` replaces the benchmark database (e.g. a counterfactual variant).
    """
    environment = _environment(db)
    flight_db: FlightDB = environment.tools.db
    base = frozenset(flight_db.reservations)
    actions: list[ExecutedAction] = []
    for position, (call, result) in enumerate(agent_tool_calls(simulation)):
        succeeded = result is not None and not result.error
        if call.name == TRANSFER_TOOL:
            actions.append(
                ExecutedAction(position, call.name, dict(call.arguments), succeeded)
            )
            continue
        if call.name not in WRITE_TOOLS:
            continue
        action = ExecutedAction(position, call.name, dict(call.arguments), succeeded)
        if succeeded:
            before_ids = set(flight_db.reservations)
            reservation_id = call.arguments.get("reservation_id")
            if isinstance(reservation_id, str):
                # The tools accept ids regardless of case and spacing.
                reservation_id = (
                    _resolve_key_folded(flight_db.reservations, reservation_id)
                    or reservation_id
                )
            action.before = _reservation(flight_db, reservation_id)
            action.snapshot = flight_db.model_dump_json()
            response = environment.get_response(call)
            if response.error:  # the run and the replay disagree
                action.succeeded = False
            else:
                if call.name == "book_reservation":
                    created = set(flight_db.reservations) - before_ids
                    reservation_id = next(iter(created), None)
                action.reservation_id = reservation_id
                action.after = _reservation(flight_db, reservation_id)
                action.categories = categories_of(
                    call.name, action.before, action.after
                )
        actions.append(action)
    return Replay(actions=actions, db=flight_db, base_reservations=base)


def _environment(db: Optional[FlightDB | str] = None) -> Environment:
    """An airline environment on its own copy of ``db`` (a database or its JSON;
    the benchmark database if None). A JSON round trip copies the database
    faster than a deep copy."""
    if db is None:
        flight_db = FlightDB.load(AIRLINE_DB_PATH)
    else:
        flight_db = FlightDB.model_validate_json(
            db if isinstance(db, str) else db.model_dump_json()
        )
    return Environment(domain_name="airline", policy="", tools=AirlineTools(flight_db))


def replay_actions(
    actions: list[tuple[str, dict]], db: Optional[FlightDB | str] = None
) -> FlightDB:
    """The database after executing ``(tool, args)`` actions on a copy of ``db``
    (a database or its JSON; the benchmark database if None)."""
    environment = _environment(db)
    for i, (tool, args) in enumerate(actions):
        environment.get_response(
            ToolCall(id=f"gold-{i}", name=tool, arguments=args, requestor="assistant")
        )
    return environment.tools.db
