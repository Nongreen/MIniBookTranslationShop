import unittest

from sqlalchemy import create_engine, StaticPool
from sqlalchemy.orm import Session

import minibooktranslationshop.db_sqllite
from minibooktranslationshop.CRUD import UserCRUD, BookCRUD, TranslationCRUD
from minibooktranslationshop.models import Base


class TestBase(unittest.TestCase):
    """Master class for other tests"""
    def setUp(self):
        self.engine = create_engine(
            "sqlite:///:memory:",
            connect_args={"check_same_thread": False},
            poolclass=StaticPool,
        )
        Base.metadata.create_all(self.engine)
        self.session = Session(self.engine)

    def tearDown(self):
        self.__created_users = 0
        self.session.close()
        Base.metadata.drop_all(self.engine)
        self.engine.dispose()

    # ------------------Fabrics------------------ #
    __created_users = 0
    def make_user(self, nickname="", password_hash="hash"):
        if nickname == "":
            nickname = f"alice{self.__created_users}"
        self.__created_users += 1
        return UserCRUD.create(self.session, nickname, password_hash)

    def make_book(self, name="War and Peace", description="Epic",
                  author="Leo Tolstoy", country="Russia"):
        return BookCRUD.create(
            self.session, name=name, description=description,
            author=author, country=country,
        )

    def make_translation(self, language="en", book_id=None, translator_id=None):
        if book_id is None:
            book_id = self.make_book().id
        if translator_id is None:
            translator_id = self.make_user().id
        return TranslationCRUD.create(
            self.session, language=language,
            book_id=book_id, translator_id=translator_id,
        )
