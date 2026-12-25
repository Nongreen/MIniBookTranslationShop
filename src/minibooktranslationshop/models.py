from typing import Optional, List
from sqlalchemy import String, ForeignKey, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = 'users'

    id: Mapped[int] = mapped_column(primary_key=True)
    nickname: Mapped[str] = mapped_column(String(30), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(), nullable=False)

    translations: Mapped[List["Translation"]] = relationship(back_populates="translator",
                                                             cascade="all, delete-orphan")

    __table_args__ = (CheckConstraint("LENGTH(nickname) >= 3 AND LENGTH(nickname) <= 30"),)

    def __repr__(self):
        return f"{self.id} User {self.nickname}"


class Book(Base):
    __tablename__ = 'books'

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(255))
    description: Mapped[Optional[str]] = mapped_column(String())
    author: Mapped[str] = mapped_column(String(255))
    country: Mapped[str] = mapped_column(String(255))

    translations: Mapped[List["Translation"]] = relationship(back_populates="book",
                                                                 cascade="all, delete-orphan")

    __table_args__ = (
        CheckConstraint("LENGTH(name) < 256"),
        CheckConstraint("LENGTH(author) < 256"),
        CheckConstraint("LENGTH(country) < 256"),
    )

    def __repr__(self):
        return f"{self.id} Book {self.name}"


class Translation(Base):
    __tablename__ = 'translations'

    id: Mapped[int] = mapped_column(primary_key=True)
    language: Mapped[str] = mapped_column(String(50))
    book_id: Mapped[int] = mapped_column(ForeignKey(Book.id, ondelete="CASCADE"), nullable=False)
    translator_id: Mapped[int] = mapped_column(ForeignKey(User.id, ondelete="CASCADE"), nullable=False)

    book: Mapped[Book] = relationship(back_populates="translations")
    translator: Mapped[User] = relationship(back_populates="translations")

    __table_args__ = (CheckConstraint("LENGTH(language) <= 50"),)

    def __repr__(self):
        return f"{self.book.name} Translation {self.language} {self.translator}"
