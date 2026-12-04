"""enforce append-only ActivityLog history

Revision ID: f4a2d8c91b63
Revises: 7b36d6ea4a91
"""

from typing import Sequence, Union

from alembic import op


revision: str = "f4a2d8c91b63"
down_revision: Union[str, None] = "7b36d6ea4a91"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute(
        """
        CREATE FUNCTION public.reject_activity_log_mutation()
        RETURNS trigger
        LANGUAGE plpgsql
        SET search_path = pg_catalog, public
        AS $$
        BEGIN
            RAISE EXCEPTION USING
                ERRCODE = '55000',
                MESSAGE = 'TUNTAS_ACTIVITY_LOG_APPEND_ONLY',
                DETAIL = TG_OP || ' is not allowed on activity_logs.',
                HINT = 'Insert a new audit event instead of modifying history.';
            RETURN NULL;
        END;
        $$;
        """
    )
    op.execute(
        """
        CREATE TRIGGER trg_activity_logs_reject_update_delete
        BEFORE UPDATE OR DELETE ON public.activity_logs
        FOR EACH ROW
        EXECUTE FUNCTION public.reject_activity_log_mutation();
        """
    )
    op.execute(
        """
        CREATE TRIGGER trg_activity_logs_reject_truncate
        BEFORE TRUNCATE ON public.activity_logs
        FOR EACH STATEMENT
        EXECUTE FUNCTION public.reject_activity_log_mutation();
        """
    )


def downgrade() -> None:
    op.execute(
        "DROP TRIGGER IF EXISTS trg_activity_logs_reject_truncate ON public.activity_logs"
    )
    op.execute(
        "DROP TRIGGER IF EXISTS trg_activity_logs_reject_update_delete ON public.activity_logs"
    )
    op.execute("DROP FUNCTION IF EXISTS public.reject_activity_log_mutation()")
