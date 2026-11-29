import time
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple

from core.base_algorithm import BaseGraphAlgorithm


@dataclass
class RerouteResult:
    description: str
    target_edge: Tuple[int, int]
    new_weight: float
    path: List[int]
    cost: float
    elapsed_ms: float
    color_map: Optional[Dict[int, int]] = None


@dataclass
class SimulationResult:
    metadata: Dict[str, Any]
    algorithm_name: str
    initial_path: List[int]
    initial_cost: float
    initial_elapsed_ms: float
    reroutes: List[RerouteResult] = field(default_factory=list)
    skipped_events: List[Dict[str, Any]] = field(default_factory=list)
    initial_colors: Optional[Dict[int, int]] = None


class SimulationObserver:

    def on_initial_route(self, result: SimulationResult) -> None:
        pass

    def on_reroute(self, result: SimulationResult, reroute: RerouteResult) -> None:
        pass

    def on_event_skipped(self, result: SimulationResult, event: Dict[str, Any]) -> None:
        pass

    def on_complete(self, result: SimulationResult) -> None:
        pass


class SimulationRunner:

    def __init__(
        self,
        solver: BaseGraphAlgorithm,
        plan: Dict[str, Any],
        metadata: Dict[str, Any],
        observers: Optional[List[SimulationObserver]] = None,
    ):
        self.solver = solver
        self.plan = plan
        self.metadata = metadata
        self.observers: List[SimulationObserver] = list(observers or [])

    def attach(self, observer: SimulationObserver) -> None:
        self.observers.append(observer)

    @staticmethod
    def _normalize_output(raw_output: Any) -> Tuple[List[int], float, Optional[Dict[int, int]]]:
        """Menyesuaikan output dict (graph coloring) maupun tuple (path, cost)."""
        if isinstance(raw_output, dict):
            ordered_nodes = [
                node for node, _ in sorted(raw_output.items(), key=lambda item: (item[1], item[0]))
            ]
            chromatic_number = float(len(set(raw_output.values())))
            return ordered_nodes, chromatic_number, dict(raw_output)

        path, cost = raw_output
        return list(path), float(cost), None

    def execute(self) -> SimulationResult:
        start_node = self.plan.get("start_node")
        goal_node = self.plan.get("goal_node")

        t_start = time.perf_counter()
        raw_initial = self.solver.run(start_node, goal_node)
        initial_elapsed_ms = (time.perf_counter() - t_start) * 1000

        path, cost, color_map = self._normalize_output(raw_initial)

        result = SimulationResult(
            metadata=self.metadata,
            algorithm_name=self.solver.__class__.__name__,
            initial_path=path,
            initial_cost=cost,
            initial_elapsed_ms=initial_elapsed_ms,
            initial_colors=color_map,
        )
        self._notify("on_initial_route", result)

        supported_types = getattr(self.solver, "SUPPORTED_EVENT_TYPES", None)
        for event in self.plan.get("events", []):
            if supported_types is not None and event.get("type") not in supported_types:
                result.skipped_events.append(event)
                self._notify("on_event_skipped", result, event)
                continue
            reroute = self._execute_event(event, start_node, goal_node)
            result.reroutes.append(reroute)
            self._notify("on_reroute", result, reroute)

        self._notify("on_complete", result)
        return result

    def _execute_event(
        self, event: Dict[str, Any], start_node: Optional[int], goal_node: Optional[int]
    ) -> RerouteResult:
        raw_edge = event.get("target_edge") or event.get("edge")
        if raw_edge is None and "from" in event and "to" in event:
            raw_edge = (event["from"], event["to"])

        if raw_edge is not None:
            target_edge = (int(raw_edge[0]), int(raw_edge[1]))
        elif "target_node" in event:
            node_id = int(event["target_node"])
            target_edge = (node_id, node_id)
        else:
            first_node = next(iter(self.solver.graph.nodes()), 1)
            target_edge = (first_node, first_node)

        new_weight = float(event.get("new_weight", event.get("weight", 1.0)))

        event_data = {
            "type": event.get("type", "ADD_CONFLICT_EDGE"),
            "description": event.get("description", ""),
            "edge": target_edge,
            "target_edge": target_edge,
            "new_weight": new_weight,
            "weight": new_weight,
            "start": start_node,
            "goal": goal_node,
        }
        if raw_edge is not None:
            event_data["from"] = target_edge[0]
            event_data["to"] = target_edge[1]
        if "target_node" in event:
            event_data["target_node"] = event["target_node"]
        if "capacity" in event:
            event_data["capacity"] = event["capacity"]

        t_start = time.perf_counter()
        raw_reroute = self.solver.handle_dynamic_event(event_data)
        elapsed_ms = (time.perf_counter() - t_start) * 1000

        path, cost, color_map = self._normalize_output(raw_reroute)

        return RerouteResult(
            description=event.get("description", ""),
            target_edge=target_edge,
            new_weight=new_weight,
            path=path,
            cost=cost,
            elapsed_ms=elapsed_ms,
            color_map=color_map,
        )

    def _notify(self, hook: str, *args) -> None:
        for observer in self.observers:
            getattr(observer, hook)(*args)