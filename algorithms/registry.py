
from typing import Dict, List, Type

from core.base_algorithm import BaseGraphAlgorithm


class AlgorithmRegistry:
    _algorithms: Dict[str, Type[BaseGraphAlgorithm]] = {}
    _aliases: Dict[str, str] = {}

    @classmethod
    def register(
        cls,
        algorithm_id: str,
        algorithm_cls: Type[BaseGraphAlgorithm]
    ) -> None:
        """Mendaftarkan class algoritma."""
        cls._algorithms[algorithm_id] = algorithm_cls

    @classmethod
    def register_alias(
        cls,
        alias: str,
        algorithm_id: str
    ) -> None:
        """Mendaftarkan nama alternatif algoritma."""
        if algorithm_id not in cls._algorithms:
            raise KeyError(
                f"Algoritma '{algorithm_id}' belum terdaftar."
            )

        cls._aliases[alias] = algorithm_id

    @classmethod
    def resolve(cls, key: str) -> str:
        """Mencari ID algoritma berdasarkan nama atau alias."""
        if key in cls._algorithms:
            return key

        if key in cls._aliases:
            return cls._aliases[key]

        raise KeyError(
            f"Algorithm '{key}' tidak terdaftar. "
            f"Available algorithms: {cls.available()} | "
            f"Aliases: {sorted(cls._aliases)}"
        )

    @classmethod
    def create(
        cls,
        key: str,
        graph_model
    ) -> BaseGraphAlgorithm:
        """Membuat objek algoritma berdasarkan ID atau alias."""
        algorithm_id = cls.resolve(key)
        return cls._algorithms[algorithm_id](graph_model)

    @classmethod
    def available(cls) -> List[str]:
        """Mengembalikan daftar algoritma yang tersedia."""
        return sorted(cls._algorithms.keys())

    @classmethod
    def register_coloring_algorithms(cls) -> None:
        """Mendaftarkan algoritma Greedy Coloring dan DSATUR."""
        from algorithms.coloring.greedy_coloring import GreedyColoring
        from algorithms.coloring.dsatur import DSATURColoring

        cls.register("greedy", GreedyColoring)
        cls.register("dsatur", DSATURColoring)

        cls.register_alias("g", "greedy")
        cls.register_alias("d", "dsatur")


def resolve_algorithm_key(
    cli_override,
    plan,
    metadata,
    default
) -> str:
    """Menentukan algoritma berdasarkan prioritas konfigurasi."""
    return (
        cli_override
        or plan.get("algorithm")
        or metadata.get("algorithm")
        or default
    )
