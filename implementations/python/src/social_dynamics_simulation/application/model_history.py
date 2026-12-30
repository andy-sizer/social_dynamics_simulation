"""Authoritative binding boundary for the five dynamic V3 history producers.

Scheduler-specific model providers construct/own these ledgers and bind this
complete bundle during backend initialization, before emitting model activity.
The bundle is deliberately separate from scheduler adapters: it is model
assembly state and must survive model-state export/reconstruction on a switch.
"""

# ruff: noqa: I001

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import TypeVar

from social_dynamics_simulation.scheduling.runtime import RunContext

from social_dynamics_simulation.social.interactions.affiliation import (
    AffiliationExperiment,
)
from social_dynamics_simulation.social.groups.model import GroupRegistry
from social_dynamics_simulation.social.evidence.interaction import (
    SocialInteractionEvidence,
)
from social_dynamics_simulation.social.evidence.observation import (
    ObservationEvidenceLedger,
)
from social_dynamics_simulation.social.relationships.episodes import (
    RelationshipEpisodeLedger,
)


@dataclass(frozen=True, slots=True)
class V3ModelHistoryProducers:
    """The complete required inventory of dynamic V3 history producers.

    All five producer instances are mandatory. Static H0 scenario inputs and
    read-only registry adapters are intentionally not part of this inventory.
    """

    groups: GroupRegistry
    relationships: RelationshipEpisodeLedger
    interactions: SocialInteractionEvidence
    observations: ObservationEvidenceLedger
    affiliations: AffiliationExperiment

    def __post_init__(self) -> None:
        expected = (
            ("groups", self.groups, GroupRegistry),
            ("relationships", self.relationships, RelationshipEpisodeLedger),
            ("interactions", self.interactions, SocialInteractionEvidence),
            ("observations", self.observations, ObservationEvidenceLedger),
            ("affiliations", self.affiliations, AffiliationExperiment),
        )
        for name, producer, producer_type in expected:
            if not isinstance(producer, producer_type):
                raise TypeError(f"{name} must be a {producer_type.__name__}")
        instances = tuple(item for _name, item, _type in expected)
        if len({id(item) for item in instances}) != len(instances):
            raise ValueError("each V3 history producer role requires a distinct ledger")

    def bind_to(self, run_context: RunContext) -> None:
        """Bind the complete inventory to one run's append-only recorder.

        Call once during provider/backend initialization, before model activity.
        Rebinding after restore or target-backend reconstruction is intentional:
        the same logical run context carries the restored recorder.
        """
        if not isinstance(run_context, RunContext):
            raise TypeError("run_context must be a RunContext")
        run_context.bind_history_to(
            self.groups,
            self.relationships,
            self.interactions,
            self.observations,
            self.affiliations,
        )


def bind_v3_model_history_producers(
    run_context: RunContext,
    producers: V3ModelHistoryProducers,
) -> None:
    """Provider-facing entry point for mandatory V3 producer binding."""
    if not isinstance(producers, V3ModelHistoryProducers):
        raise TypeError("producers must be a V3ModelHistoryProducers bundle")
    producers.bind_to(run_context)


@dataclass(frozen=True, slots=True)
class V3ModelProviderState:
    """Runtime model state plus the five mandatory run-history producers.

    The scheduler-neutral runtime owns this wrapper for the life of the run.
    Scheduler-specific providers receive the application_state payload after
    the wrapper has bound all five producers to the current RunContext.
    """

    application_state: object
    history_producers: V3ModelHistoryProducers

    def __post_init__(self) -> None:
        if not isinstance(self.history_producers, V3ModelHistoryProducers):
            raise TypeError("history_producers must be a V3ModelHistoryProducers")


def prepare_v3_model_provider_context(run_context: RunContext) -> RunContext:
    """Bind all five ledgers and expose the application state to a provider.

    Every scheduler backend initialization, including a switch target or a
    checkpoint restore, must pass through this boundary before provider code
    can register processes or callbacks.
    """
    if not isinstance(run_context, RunContext):
        raise TypeError("run_context must be a RunContext")
    state = run_context.simulation_state
    if not isinstance(state, V3ModelProviderState):
        raise TypeError("V3 scheduler providers require V3ModelProviderState")
    bind_v3_model_history_producers(run_context, state.history_producers)
    return RunContext(
        simulation_state=state.application_state,
        rng=run_context.rng,
        history_recorder=run_context.history_recorder,
        run_id=run_context.run_id,
        model_history_producers=state.history_producers,
    )


_ProviderResult = TypeVar("_ProviderResult")


def history_aware_v3_provider(
    provider: Callable[..., _ProviderResult],
) -> Callable[..., _ProviderResult]:
    """Wrap a scheduler provider with mandatory producer binding first."""
    if not callable(provider):
        raise TypeError("provider must be callable")

    def wrapped(run_context: RunContext, *args: object, **kwargs: object):
        provider_context = prepare_v3_model_provider_context(run_context)
        return provider(provider_context, *args, **kwargs)

    return wrapped
