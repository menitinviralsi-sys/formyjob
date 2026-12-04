"""enforce Team Workspace owner invariant

Revision ID: 7b36d6ea4a91
Revises: 04360f6fc87b
"""

from typing import Sequence, Union

from alembic import op


revision: str = "7b36d6ea4a91"
down_revision: Union[str, None] = "04360f6fc87b"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute(
        """
        CREATE FUNCTION public.assert_team_workspace_owner_invariant()
        RETURNS trigger
        LANGUAGE plpgsql
        SET search_path = pg_catalog, public
        AS $$
        DECLARE
            affected_workspace_ids uuid[];
            affected_workspace_id uuid;
            designated_owner_id uuid;
            active_owner_count bigint;
            matching_owner_count bigint;
        BEGIN
            IF TG_TABLE_NAME = 'team_workspaces' THEN
                IF TG_OP = 'DELETE' THEN
                    affected_workspace_ids := ARRAY[OLD.id];
                ELSE
                    affected_workspace_ids := ARRAY[NEW.id];
                END IF;
            ELSE
                IF TG_OP = 'INSERT' THEN
                    affected_workspace_ids := ARRAY[NEW.workspace_id];
                ELSIF TG_OP = 'DELETE' THEN
                    affected_workspace_ids := ARRAY[OLD.workspace_id];
                ELSE
                    affected_workspace_ids := ARRAY[OLD.workspace_id, NEW.workspace_id];
                END IF;
            END IF;

            FOR affected_workspace_id IN
                SELECT DISTINCT affected.id
                FROM unnest(affected_workspace_ids) AS affected(id)
                WHERE affected.id IS NOT NULL
                ORDER BY affected.id
            LOOP
                SELECT workspace.owner_user_id
                INTO designated_owner_id
                FROM public.team_workspaces AS workspace
                WHERE workspace.id = affected_workspace_id
                FOR UPDATE;

                IF NOT FOUND THEN
                    CONTINUE;
                END IF;

                SELECT
                    count(*) FILTER (
                        WHERE member.status = 'ACTIVE'
                          AND member.workspace_role = 'OWNER'
                    ),
                    count(*) FILTER (
                        WHERE member.status = 'ACTIVE'
                          AND member.workspace_role = 'OWNER'
                          AND member.user_id = designated_owner_id
                    )
                INTO active_owner_count, matching_owner_count
                FROM public.workspace_members AS member
                WHERE member.workspace_id = affected_workspace_id;

                IF active_owner_count = 0 THEN
                    RAISE EXCEPTION USING
                        ERRCODE = '23514',
                        CONSTRAINT = 'ck_team_workspace_owner_invariant',
                        MESSAGE = 'TUNTAS_TEAM_OWNER_MISSING';
                ELSIF active_owner_count <> 1 THEN
                    RAISE EXCEPTION USING
                        ERRCODE = '23514',
                        CONSTRAINT = 'ck_team_workspace_owner_invariant',
                        MESSAGE = 'TUNTAS_TEAM_OWNER_DUPLICATE';
                ELSIF matching_owner_count <> 1 THEN
                    RAISE EXCEPTION USING
                        ERRCODE = '23514',
                        CONSTRAINT = 'ck_team_workspace_owner_invariant',
                        MESSAGE = 'TUNTAS_TEAM_OWNER_MISMATCH';
                END IF;
            END LOOP;

            RETURN NULL;
        END;
        $$;
        """
    )
    op.execute(
        """
        CREATE CONSTRAINT TRIGGER ctrg_team_workspaces_owner_invariant
        AFTER INSERT OR UPDATE OR DELETE ON public.team_workspaces
        DEFERRABLE INITIALLY DEFERRED
        FOR EACH ROW
        EXECUTE FUNCTION public.assert_team_workspace_owner_invariant();
        """
    )
    op.execute(
        """
        CREATE CONSTRAINT TRIGGER ctrg_workspace_members_owner_invariant
        AFTER INSERT OR UPDATE OR DELETE ON public.workspace_members
        DEFERRABLE INITIALLY DEFERRED
        FOR EACH ROW
        EXECUTE FUNCTION public.assert_team_workspace_owner_invariant();
        """
    )
    op.execute(
        """
        CREATE FUNCTION public.guard_closed_team_workspace_membership()
        RETURNS trigger
        LANGUAGE plpgsql
        SET search_path = pg_catalog, public
        AS $$
        DECLARE
            affected_workspace_ids uuid[];
            affected_workspace_id uuid;
            workspace_status varchar(32);
        BEGIN
            IF TG_OP = 'INSERT' THEN
                affected_workspace_ids := ARRAY[NEW.workspace_id];
            ELSIF TG_OP = 'DELETE' THEN
                affected_workspace_ids := ARRAY[OLD.workspace_id];
            ELSE
                affected_workspace_ids := ARRAY[OLD.workspace_id, NEW.workspace_id];
            END IF;

            FOR affected_workspace_id IN
                SELECT DISTINCT affected.id
                FROM unnest(affected_workspace_ids) AS affected(id)
                WHERE affected.id IS NOT NULL
                ORDER BY affected.id
            LOOP
                SELECT workspace.status
                INTO workspace_status
                FROM public.team_workspaces AS workspace
                WHERE workspace.id = affected_workspace_id
                FOR SHARE;

                IF FOUND AND workspace_status = 'CLOSED' THEN
                    RAISE EXCEPTION USING
                        ERRCODE = '23514',
                        CONSTRAINT = 'ck_team_workspace_closed_membership_change',
                        MESSAGE = 'TUNTAS_TEAM_WORKSPACE_CLOSED';
                END IF;
            END LOOP;

            IF TG_OP = 'DELETE' THEN
                RETURN OLD;
            END IF;
            RETURN NEW;
        END;
        $$;
        """
    )
    op.execute(
        """
        CREATE TRIGGER trg_guard_closed_team_workspace_membership
        BEFORE INSERT OR UPDATE OR DELETE ON public.workspace_members
        FOR EACH ROW
        EXECUTE FUNCTION public.guard_closed_team_workspace_membership();
        """
    )
    op.execute(
        """
        CREATE FUNCTION public.preserve_team_workspace_membership_history()
        RETURNS trigger
        LANGUAGE plpgsql
        SET search_path = pg_catalog, public
        AS $$
        BEGIN
            RAISE EXCEPTION USING
                ERRCODE = '23514',
                CONSTRAINT = 'ck_workspace_members_history_preserved',
                MESSAGE = 'TUNTAS_WORKSPACE_MEMBERSHIP_HISTORY_PRESERVED';
        END;
        $$;
        """
    )
    op.execute(
        """
        CREATE TRIGGER trg_preserve_workspace_membership_history
        BEFORE DELETE ON public.workspace_members
        FOR EACH ROW
        EXECUTE FUNCTION public.preserve_team_workspace_membership_history();
        """
    )
    op.execute(
        """
        CREATE TRIGGER trg_preserve_workspace_membership_history_truncate
        BEFORE TRUNCATE ON public.workspace_members
        FOR EACH STATEMENT
        EXECUTE FUNCTION public.preserve_team_workspace_membership_history();
        """
    )


def downgrade() -> None:
    op.execute(
        "DROP TRIGGER IF EXISTS trg_preserve_workspace_membership_history_truncate "
        "ON public.workspace_members"
    )
    op.execute(
        "DROP TRIGGER IF EXISTS trg_preserve_workspace_membership_history "
        "ON public.workspace_members"
    )
    op.execute(
        "DROP TRIGGER IF EXISTS trg_guard_closed_team_workspace_membership "
        "ON public.workspace_members"
    )
    op.execute(
        "DROP TRIGGER IF EXISTS ctrg_workspace_members_owner_invariant "
        "ON public.workspace_members"
    )
    op.execute(
        "DROP TRIGGER IF EXISTS ctrg_team_workspaces_owner_invariant "
        "ON public.team_workspaces"
    )
    op.execute("DROP FUNCTION IF EXISTS public.preserve_team_workspace_membership_history()")
    op.execute("DROP FUNCTION IF EXISTS public.guard_closed_team_workspace_membership()")
    op.execute("DROP FUNCTION IF EXISTS public.assert_team_workspace_owner_invariant()")
