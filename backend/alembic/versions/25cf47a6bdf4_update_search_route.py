"""update search route

Revision ID: 25cf47a6bdf4
Revises: 2c9469bce590
Create Date: 2025-09-03 19:56:13.260027

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '25cf47a6bdf4'
down_revision: Union[str, Sequence[str], None] = '2c9469bce590'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # enable extension (safe to run; CREATE EXTENSION IF NOT EXISTS is idempotent)
    op.execute("CREATE EXTENSION IF NOT EXISTS pg_trgm;")

    # indexes on lowercase expressions to match our query
    op.execute("CREATE INDEX IF NOT EXISTS ix_conversations_title_trgm ON conversations USING gin (lower(title) gin_trgm_ops);")
    op.execute("CREATE INDEX IF NOT EXISTS ix_messages_content_trgm ON messages USING gin (lower(content_text) gin_trgm_ops);")


def downgrade() -> None:
    """Downgrade schema."""
    op.execute("DROP INDEX IF EXISTS ix_messages_content_trgm;")
    op.execute("DROP INDEX IF EXISTS ix_conversations_title_trgm;")
