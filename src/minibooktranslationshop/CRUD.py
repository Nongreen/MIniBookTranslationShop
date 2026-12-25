from typing import Optional, List

from sqlalchemy import select, delete
from sqlalchemy.orm import Session

from minibooktranslationshop.models import User, Book, Translation


# ---------- USER ----------

class UserCRUD:
    @staticmethod
    def create(session: Session, nickname: str, password_hash: str) -> User:
        user = User(nickname=nickname, password_hash=password_hash)
        session.add(user)
        session.commit()
        return user

    @staticmethod
    def get(session: Session, user_id: int) -> type[User] | None:
        user = session.get(User, user_id)
        return user

    @staticmethod
    def get_by_nickname(session: Session, nickname: str) -> type[User] | None:
        return session.scalar(select(User).where(User.nickname == nickname))

    @staticmethod
    def list(session: Session, skip: int = 0, limit: int = 100) -> List[type[User]]:
        return list(session.scalars(select(User).offset(skip).limit(limit)))

    @staticmethod
    def update(session: Session, user_id: int, **fields) -> type[User] | None:
        user = session.get(User, user_id)
        if user is None:
            return None
        for key in ("nickname", "password_hash"):
            if key in fields and fields[key] is not None:
                setattr(user, key, fields[key])
        session.commit()
        session.refresh(user)
        return user

    @staticmethod
    def delete(session: Session, user_id: int) -> bool:
        user = session.get(User, user_id)
        if user is None:
            return False
        session.delete(user)
        session.commit()
        return True


# ---------- BOOK ----------

class BookCRUD:
    @staticmethod
    def create(session: Session, *, name: str, description: str,
               author: str, country: str) -> Book:
        book = Book(name=name, description=description,
                    author=author, country=country)
        session.add(book)
        session.commit()
        return book

    @staticmethod
    def get(session: Session, book_id: int) -> type[Book] | None:
        return session.get(Book, book_id)

    @staticmethod
    def list(session: Session, skip: int = 0, limit: int = 100) -> List[Book]:
        return list(session.scalars(select(Book).offset(skip).limit(limit)))

    @staticmethod
    def update(session: Session, book_id: int, **fields) -> type[Book] | None:
        book = session.get(Book, book_id)
        if book is None:
            return None
        for key in ("name", "description", "author", "country"):
            if key in fields and fields[key] is not None:
                setattr(book, key, fields[key])
        session.commit()
        session.refresh(book)
        return book

    @staticmethod
    def delete(session: Session, book_id: int) -> bool:
        book = session.get(Book, book_id)
        if book is None:
            return False
        session.execute(delete(Book).where(Book.id == book_id))
        session.commit()
        return True


# ---------- TRANSLATION ----------

class TranslationCRUD:
    @staticmethod
    def create(session: Session, *, language: str,
               book_id: int, translator_id: int) -> Translation:
        book = session.get(Book, book_id)
        user = session.get(User, translator_id)

        if book is None:
            raise ValueError(f"Book id={book_id} not found")
        if user is None:
            raise ValueError(f"User id={translator_id} not found")

        translation = Translation(language=language, book=book, translator=user)
        session.add(translation)
        session.commit()
        session.refresh(translation)
        return translation

    @staticmethod
    def get(session: Session, translation_id: int) -> type[Translation] | None:
        return session.get(Translation, translation_id)

    @staticmethod
    def list_by_book(session: Session, book_id: int) -> List[Translation]:
        return list(session.scalars(
            select(Translation).where(Translation.book_id == book_id)
        ))

    @staticmethod
    def list_by_user(session: Session, user_id: int) -> List[Translation]:
        return list(session.scalars(
            select(Translation).where(Translation.translator_id == user_id)
        ))

    @staticmethod
    def list(session: Session, skip: int = 0, limit: int = 100) -> List[Translation]:
        return list(session.scalars(select(Translation).offset(skip).limit(limit)))

    @staticmethod
    def update(session: Session, translation_id: int,
               *, language: Optional[str] = None,
               book_id: Optional[int] = None,
               translator_id: Optional[int] = None) -> type[Translation] | None:
        translation = session.get(Translation, translation_id)
        if translation is None:
            return None

        if language is not None:
            translation.language = language
        if book_id is not None:
            book = session.get(Book, book_id)
            if book is None:
                raise ValueError(f"Book id={book_id} not found")
            translation.book_id = book.id
        if translator_id is not None:
            user = session.get(User, translator_id)
            if user is None:
                raise ValueError(f"User id={translator_id} not found")
            translation.translator_id = user.id
        session.commit()
        session.refresh(translation)
        return translation

    @staticmethod
    def delete(session: Session, translation_id: int) -> bool:
        translation = session.get(Translation, translation_id)
        if translation is None:
            return False
        session.delete(translation)
        session.commit()
        return True