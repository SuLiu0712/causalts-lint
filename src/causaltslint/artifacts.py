"""Minimal, local artifact-envelope parsing for audit evidence."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class ArtifactCoverage(str, Enum):
    """How completely an artifact represents the evidence it claims to cover."""

    COMPLETE = "complete"
    PARTIAL = "partial"
    NOT_APPLICABLE = "not_applicable"


class ArtifactType(str, Enum):
    """Artifact types consumed by the minimal v0.1 rule set."""

    INPUT_LINEAGE = "input_lineage"
    TRANSFORM_TRACE = "transform_trace"
    SPLIT_MANIFEST = "split_manifest"
    ADAPTER_CONSUMPTION_TRACE = "adapter_consumption_trace"


class ArtifactEnvelopeError(ValueError):
    """Raised when explicit artifact metadata is absent or invalid."""


@dataclass(frozen=True)
class ArtifactEnvelope:
    """Self-contained evidence metadata plus artifact-specific records."""

    version: str
    artifact_type: ArtifactType
    coverage: ArtifactCoverage
    producer: str
    records: object


def parse_artifact_envelope(value: object, *, expected_type: ArtifactType) -> ArtifactEnvelope:
    """Parse the frozen v1 envelope without loading files or inferring lineage."""
    if not isinstance(value, dict):
        raise ArtifactEnvelopeError("artifact envelope must be a mapping")
    required = {"version", "artifact_type", "coverage", "producer", "records"}
    unknown = sorted(set(value) - required)
    if unknown:
        raise ArtifactEnvelopeError(f"artifact envelope has unknown field(s): {', '.join(unknown)}")
    missing = sorted(required - set(value))
    if missing:
        raise ArtifactEnvelopeError(f"artifact envelope is missing required field(s): {', '.join(missing)}")
    if value["version"] != "1":
        raise ArtifactEnvelopeError("artifact envelope version must be '1'")
    try:
        artifact_type = ArtifactType(value["artifact_type"])
    except (TypeError, ValueError) as exc:
        raise ArtifactEnvelopeError("artifact_type is invalid") from exc
    if artifact_type is not expected_type:
        raise ArtifactEnvelopeError(f"artifact_type must be {expected_type.value}")
    try:
        coverage = ArtifactCoverage(value["coverage"])
    except (TypeError, ValueError) as exc:
        raise ArtifactEnvelopeError("coverage is invalid") from exc
    producer = value["producer"]
    if not isinstance(producer, str) or not producer.strip():
        raise ArtifactEnvelopeError("producer must be a non-empty string")
    return ArtifactEnvelope(
        version="1",
        artifact_type=artifact_type,
        coverage=coverage,
        producer=producer.strip(),
        records=value["records"],
    )
