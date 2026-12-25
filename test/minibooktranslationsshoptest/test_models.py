from sqlalchemy.exc import IntegrityError
from minibooktranslationsshoptest.base import TestBase
from unittest import TestCase
from sqlalchemy import create_engine, text

from minibooktranslationshop.models import Base, Translation


class ModelsTest(TestCase):
    def setUp(self):
        self.engine = create_engine('sqlite:///:memory:')
        Base.metadata.create_all(self.engine)

    def test_creation_tables_for_models(self):
        with self.engine.connect() as conn:
            result = conn.execute(text("SELECT name FROM sqlite_master WHERE type='table'")).fetchall()
            excepted_tables = [("users",), ("books",), ("translations",)]
            for excepted_table in excepted_tables:
                self.assertTrue(excepted_table in result, f"{excepted_table} does not exist")


class UserModelTest(TestBase):
    def test_nickname_unique(self):
        nickname = "Alice"
        self.make_user(nickname=nickname)
        with self.assertRaises(IntegrityError):
            self.make_user(nickname=nickname)
        self.session.rollback()

    def test_nickname_nullable(self):
        with self.assertRaises(IntegrityError):
            self.make_user(nickname=None)

    def test_nickname_too_short(self):
        with self.assertRaises(IntegrityError):
            self.make_user(nickname="bo")

    def test_nickname_too_long(self):
        with self.assertRaises(IntegrityError):
            self.make_user(nickname="b"*31)

    def test_password_nullable(self):
        with self.assertRaises(IntegrityError):
            self.make_user(password_hash=None)

    def test_translates_get(self):
        user = self.make_user()
        self.assertEqual(0, len(user.translations))
        translation = self.make_translation(translator_id=user.id)
        self.assertEqual(1, len(user.translations))
        self.assertEqual(translation.id, user.translations[0].id)


class BookModelTest(TestBase):
    def test_name_too_long(self):
        with self.assertRaises(IntegrityError):
            self.make_book(name="a"*256)

    def test_author_too_long(self):
        with self.assertRaises(IntegrityError):
            self.make_book(author="a"*256)

    def test_country_too_long(self):
        with self.assertRaises(IntegrityError):
            self.make_book(author="a"*256)

    def test_translates_get(self):
        book = self.make_book()
        self.assertEqual(0, len(book.translations))
        translation = self.make_translation(book_id=book.id)
        self.assertEqual(1, len(book.translations))
        self.assertEqual(translation.id, book.translations[0].id)


class TranslationModelTest(TestBase):
    def test_language_too_long(self):
        with self.assertRaises(IntegrityError):
            self.make_translation(language="a"*51)

    def test_translator_id_nullable(self):
        with self.assertRaises(IntegrityError):
            book_id = self.make_book().id
            translation = Translation(language="en", book_id=book_id, translator=None)
            self.session.add(translation)
            self.session.commit()

    def test_book_id_nullable(self):
        with self.assertRaises(IntegrityError):
            translator_id = self.make_user().id
            translation = Translation(language="en", book_id=None, translator_id=translator_id)
            self.session.add(translation)
            self.session.commit()

    def test_book_id_unexisting(self):
        with self.assertRaises(IntegrityError):
            translator_id = self.make_user().id
            translation = Translation(language="en", book_id=999, translator_id=translator_id)
            self.session.add(translation)
            self.session.commit()

    def test_translator_id_unexisting(self):
        with self.assertRaises(IntegrityError):
            book_id = self.make_book().id
            translation = Translation(language="en", book_id=book_id, translator_id=999)
            self.session.add(translation)
            self.session.commit()

    def test_relation_book_get(self):
        book = self.make_book()
        translation = self.make_translation(book_id=book.id)
        self.assertEqual(translation.book.id, book.id)

    def test_relation_translator_get(self):
        user = self.make_user()
        translation = self.make_translation(translator_id=user.id)
        self.assertEqual(translation.translator.id, user.id)
