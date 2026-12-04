"""enforce append-only EntityRevision history and operation uniqueness

Revision ID: b91f65c8d204
Revises: f4a2d8c91b63
"""

from typing import Sequence, Union

from alembic import op


revision: str = "b91f65c8d204"
down_revision: Union[str, None] = "f4a2d8c91b63"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_unique_constraint(
        "uq_entity_revisions_operation_entity",
        "entity_revisions",
        ["operation_id", "entity_type", "entity_id"],
    )
    op.execute(
        """
        CREATE FUNCTION public.reject_entity_revision_mutation()
        RETURNS trigger
        LANGUAGE plpgsql
        SET search_path = pg_catalog, public
        AS $$
        BEGIN
            RAISE EXCEPTION USING
                ERRCODE = '55000',
                MESSAGE = 'TUNTAS_ENTITY_REVISION_APPEND_ONLY',
                DETAIL = TG_OP || ' is not allowed on entity_revisions.',
                HINT = 'Append a new entity revision instead of modifying history.';
            RETURN NULL;
        END;
        $$;
        """
    )
    op.execute(
        """
        CREATE TRIGGER trg_entity_revisions_reject_update_delete
        BEFORE UPDATE OR DELETE ON public.entity_revisions
        FOR EACH ROW
        EXECUTE FUNCTION public.reject_entity_revision_mutation();
        """
    )
    op.execute(
        """
        CREATE TRIGGER trg_entity_revisions_reject_truncate
        BEFORE TRUNCATE ON public.entity_revisions
        FOR EACH STATEMENT
        EXECUTE FUNCTION public.reject_entity_revision_mutation();
        """
    )


def downgrade() -> None:
    op.execute(
        "DROP TRIGGER IF EXISTS trg_entity_revisions_reject_truncate "
        "ON public.entity_revisions"
    )
    op.execute(
        "DROP TRIGGER IF EXISTS trg_entity_revisions_reject_update_delete "
        "ON public.entity_revisions"
    )
    op.execute("DROP FUNCTION IF EXISTS public.reject_entity_revision_mutation()")
    op.drop_constraint(
        "uq_entity_revisions_operation_entity",
        "entity_revisions",
        type_="unique",
    )
