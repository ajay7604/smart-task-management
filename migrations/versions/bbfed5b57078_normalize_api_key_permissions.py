
"""normalize api key permissions

Revision ID: bbfed5b57078
Revises: 84ff18c17d25
Create Date: 2026-12-15 15:42:14.222856
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'bbfed5b57078'
down_revision: Union[str, Sequence[str], None] = '84ff18c17d25'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:

    # 1. Create permissions table
    op.create_table(
        "permissions",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("name", sa.String(length=100), nullable=False),
        sa.Column("description", sa.String(length=255), nullable=True),
        sa.UniqueConstraint("name", name="uq_permissions_name")
    )

    op.create_index(
        "ix_permissions_id",
        "permissions",
        ["id"],
        unique=False
    )

    op.create_index(
        "ix_permissions_name",
        "permissions",
        ["name"],
        unique=False
    )

    # 2. Create association table
    op.create_table(
        "api_key_permissions",
        sa.Column(
            "api_key_id",
            sa.Integer(),
            sa.ForeignKey("api_keys.id", ondelete="CASCADE"),
            primary_key=True
        ),
        sa.Column(
            "permission_id",
            sa.Integer(),
            sa.ForeignKey("permissions.id", ondelete="CASCADE"),
            primary_key=True
        )
    )

    # 3. Transfer unique permission names from existing JSON data
    op.execute("""
        INSERT INTO permissions (name)
        SELECT DISTINCT permission
        FROM api_keys,
             LATERAL json_array_elements_text(api_keys.permissions)
                 AS p(permission)
        ON CONFLICT (name) DO NOTHING;
    """)

    # 4. Create API key-to-permission relationships
    op.execute("""
        INSERT INTO api_key_permissions (api_key_id, permission_id)
        SELECT DISTINCT
            ak.id,
            p.id
        FROM api_keys AS ak
        CROSS JOIN LATERAL
            json_array_elements_text(ak.permissions) AS item(permission)
        JOIN permissions AS p
            ON p.name = item.permission
        ON CONFLICT DO NOTHING;
    """)

    # 5. Drop the old JSON permissions column
    op.drop_column("api_keys", "permissions")


def downgrade() -> None:

    # 1. Restore the old JSON permissions column
    op.add_column(
        "api_keys",
        sa.Column(
            "permissions",
            sa.JSON(),
            nullable=False,
            server_default=sa.text("'[]'::json")
        )
    )

    # 2. Restore permission data into JSON
    op.execute("""
        UPDATE api_keys AS ak
        SET permissions = COALESCE(
            (
                SELECT json_agg(p.name ORDER BY p.name)
                FROM api_key_permissions AS akp
                JOIN permissions AS p
                    ON p.id = akp.permission_id
                WHERE akp.api_key_id = ak.id
            ),
            '[]'::json
        );
    """)

    # 3. Remove relational tables
    op.drop_table("api_key_permissions")
    op.drop_index("ix_permissions_name", table_name="permissions")
    op.drop_index("ix_permissions_id", table_name="permissions")
    op.drop_table("permissions")
