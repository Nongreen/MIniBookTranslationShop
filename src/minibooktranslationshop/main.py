from typing import Optional

from sqlalchemy import create_engine
from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.orm import DeclarativeBase

class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = 'users'

    id: Mapped[int] = mapped_column(primary_key=True)
    nickname: Mapped[str] = mapped_column(String(30))
    password_hash: Mapped[str] = mapped_column(String())

    translations: Mapped[Optional["Translation"]] = relationship(back_populates="translator")

    def __repr__(self):
        return f"{self.id} User {self.nickname}"


class Book(Base):
    __tablename__ = 'books'

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(255))
    description: Mapped[str] = mapped_column(String())
    author: Mapped[str] = mapped_column(String(255))
    country: Mapped[str] = mapped_column(String(255))

    translations: Mapped[Optional["Translation"]] = relationship(back_populates="book")

    def __repr__(self):
        return f"{self.id} Book {self.name}"


class Translation(Base):
    __tablename__ = 'translations'

    id: Mapped[int] = mapped_column(primary_key=True)
    language: Mapped[str] = mapped_column(String())
    book_id: Mapped[Book] = relationship(back_populates="translations")
    translator: Mapped[User] = relationship(back_populates="translations")

    def __repr__(self):
        return f"{self.book_id} Translation {self.language} {self.translator}"


if __name__ == '__main__':
    db_engine = create_engine('sqlite:///:memory:')

    Base.metadata.create_all(db_engine)
