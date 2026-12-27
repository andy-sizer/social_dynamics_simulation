"""Authoritative binding boundary for the five dynamic V3 history producers.

Scheduler-specific model providers construct/own these ledgers and bind this
complete bundle during backend initialization, before emitting model activity.
The bundle is deliberately separate from scheduler adapters: it is model
assembly state and must survive model-state export/reconstruction on a switch.
"""

from __future__ import annotations

from dataclasses import dataclass

from scheduler_runtime import RunContext
from social_affiliation_experiments import AffiliationExperiment
from social_groups import GroupRegistry
from social_interaction_evidence import SocialInteractionEvidence
from social_observation_evidence import ObservationEvidenceLedger
from social_relationship_episodes import RelationshipEpisodeLedger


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
