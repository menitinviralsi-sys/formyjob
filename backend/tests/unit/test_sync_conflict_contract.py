from uuid import uuid4

import pytest
from pydantic import ValidationError

from app.schemas.sync import SyncConflictResolutionRequest


def test_accept_server_resolution_does_not_create_mutation_operation():
    request = SyncConflictResolutionRequest(
        action="ACCEPT_SERVER",
        expected_server_revision=4,
    )

    assert request.resolution_operation_id is None
    assert request.changes is None


def test_reapply_local_requires_a_new_operation_id_and_rejects_replacement_fields():
    with pytest.raises(ValidationError):
        SyncConflictResolutionRequest(
            action="REAPPLY_LOCAL",
            expected_server_revision=4,
        )

    with pytest.raises(ValidationError):
        SyncConflictResolutionRequest(
            action="REAPPLY_LOCAL",
            expected_server_revision=4,
            resolution_operation_id=uuid4(),
            changes={"title": "not a reapply"},
        )


def test_manual_resolution_requires_explicit_patch_and_new_operation_id():
    with pytest.raises(ValidationError):
        SyncConflictResolutionRequest(
            action="MANUAL",
            expected_server_revision=4,
            resolution_operation_id=uuid4(),
        )

    request = SyncConflictResolutionRequest(
        action="MANUAL",
        expected_server_revision=4,
        resolution_operation_id=uuid4(),
        changes={"title": "Reviewed title"},
    )

    assert request.changes == {"title": "Reviewed title"}
