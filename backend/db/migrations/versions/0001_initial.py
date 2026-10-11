"""initial public data schema"""
from alembic import op
import sqlalchemy as sa
revision='0001';down_revision=None
def upgrade():
    op.create_table('authors',sa.Column('id',sa.String(80),primary_key=True),sa.Column('name',sa.String(120),nullable=False),sa.Column('external_id',sa.String(80),unique=True),sa.Column('created_at',sa.DateTime(timezone=True),server_default=sa.func.now()))
    op.create_table('author_aliases',sa.Column('id',sa.Integer,primary_key=True),sa.Column('author_id',sa.String(80),sa.ForeignKey('authors.id',ondelete='CASCADE')),sa.Column('alias',sa.String(120)),sa.Column('kind',sa.String(30)),sa.UniqueConstraint('author_id','alias'))
    op.create_table('styles',sa.Column('id',sa.String(100),primary_key=True),sa.Column('author_id',sa.String(80),sa.ForeignKey('authors.id')),sa.Column('name',sa.String(120)),sa.Column('source_type',sa.String(30)),sa.Column('current_version',sa.Integer))
    op.create_table('style_versions',sa.Column('id',sa.Integer,primary_key=True),sa.Column('style_id',sa.String(100),sa.ForeignKey('styles.id',ondelete='CASCADE')),sa.Column('version',sa.Integer),sa.Column('profile',sa.JSON),sa.Column('source_metadata',sa.JSON),sa.Column('created_at',sa.DateTime(timezone=True),server_default=sa.func.now()),sa.UniqueConstraint('style_id','version'))
    op.create_table('system_metadata',sa.Column('key',sa.String(80),primary_key=True),sa.Column('value',sa.Text))
def downgrade():
    for x in ['system_metadata','style_versions','styles','author_aliases','authors']:op.drop_table(x)

