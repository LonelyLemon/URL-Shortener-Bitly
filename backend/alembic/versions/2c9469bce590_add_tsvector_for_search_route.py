"""Add TSVECTOR for search route

Revision ID: 2c9469bce590
Revises: 2025e14a881f
Create Date: 2025-09-03 08:58:35.603434

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '2c9469bce590'
down_revision: Union[str, Sequence[str], None] = '2025e14a881f'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column('conversations', sa.Column('search_vector', sa.dialects.postgresql.TSVECTOR, nullable=True))
    op.add_column('messages', sa.Column('search_vector', sa.dialects.postgresql.TSVECTOR, nullable=True))

    op.execute(
        """
        UPDATE conversations 
        SET search_vector = to_tsvector('english', coalesce(title, ''));
        """
    )
    op.execute(
        """
        UPDATE messages 
        SET search_vector = to_tsvector('english', coalesce(content_text, ''));
        """
    )
    
    op.create_index(
        'ix_conversations_search_vector',
        'conversations', 
        ['search_vector'], 
        postgresql_using='gin'
    )

    op.create_index(
        'ix_messages_search_vector', 
        'messages', 
        ['search_vector'], 
        postgresql_using='gin'
    )
    
    op.execute(
        """
        CREATE TRIGGER tsvector_update_conversations
        BEFORE INSERT OR UPDATE ON conversations
        FOR EACH ROW
        EXECUTE FUNCTION
        tsvector_update_trigger(search_vector, 'pg_catalog.english', title);
        """
    )

    op.execute(
        """
        CREATE TRIGGER tsvector_update_messages
        BEFORE INSERT OR UPDATE ON messages
        FOR EACH ROW
        EXECUTE FUNCTION
        tsvector_update_trigger(search_vector, 'pg_catalog.english', content_text);
        """
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.execute("DROP TRIGGER IF EXISTS tsvector_update_messages ON messages;")
    op.execute("DROP TRIGGER IF EXISTS tsvector_update_conversations ON conversations;")

    op.drop_index("ix_messages_search_vector", table_name="messages")
    op.drop_index("ix_conversations_search_vector", table_name="conversations")

    op.drop_column("messages", "search_vector")
    op.drop_column("conversations", "search_vector")
