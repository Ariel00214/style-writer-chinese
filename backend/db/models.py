from datetime import datetime
from sqlalchemy import JSON,DateTime,ForeignKey,String,Text,UniqueConstraint,func
from sqlalchemy.orm import DeclarativeBase,Mapped,mapped_column
class Base(DeclarativeBase):pass
class Author(Base):
    __tablename__='authors';id:Mapped[str]=mapped_column(String(80),primary_key=True);name:Mapped[str]=mapped_column(String(120),index=True);external_id:Mapped[str|None]=mapped_column(String(80),unique=True);created_at:Mapped[datetime]=mapped_column(DateTime(timezone=True),server_default=func.now())
class AuthorAlias(Base):
    __tablename__='author_aliases';id:Mapped[int]=mapped_column(primary_key=True);author_id:Mapped[str]=mapped_column(ForeignKey('authors.id',ondelete='CASCADE'),index=True);alias:Mapped[str]=mapped_column(String(120),index=True);kind:Mapped[str]=mapped_column(String(30),default='alias');__table_args__=(UniqueConstraint('author_id','alias'),)
class Style(Base):
    __tablename__='styles';id:Mapped[str]=mapped_column(String(100),primary_key=True);author_id:Mapped[str|None]=mapped_column(ForeignKey('authors.id'));name:Mapped[str]=mapped_column(String(120));source_type:Mapped[str]=mapped_column(String(30));current_version:Mapped[int]=mapped_column(default=1)
class StyleVersion(Base):
    __tablename__='style_versions';id:Mapped[int]=mapped_column(primary_key=True);style_id:Mapped[str]=mapped_column(ForeignKey('styles.id',ondelete='CASCADE'));version:Mapped[int];profile:Mapped[dict]=mapped_column(JSON);source_metadata:Mapped[dict]=mapped_column(JSON);created_at:Mapped[datetime]=mapped_column(DateTime(timezone=True),server_default=func.now());__table_args__=(UniqueConstraint('style_id','version'),)
class SystemMetadata(Base):
    __tablename__='system_metadata';key:Mapped[str]=mapped_column(String(80),primary_key=True);value:Mapped[str]=mapped_column(Text)

