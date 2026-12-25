from sqlalchemy.exc import IntegrityError

from minibooktranslationshop.CRUD import UserCRUD, BookCRUD, TranslationCRUD
from minibooktranslationsshoptest.base import TestBase


# ============================================================ #
#                        USER CRUD                             #
# ============================================================ #

class TestUserCRUD(TestBase):

    # ---------- CREATE ---------- #
    def test_create_returns_persisted_user_with_id(self):
        nickname = "bob"
        password_hash = "hash"

        user = UserCRUD.create(self.session, nickname, password_hash)

        self.assertIsNotNone(user.id)
        self.assertEqual(user.nickname, nickname)
        self.assertEqual(user.password_hash, password_hash)

        self.assertIsNotNone(UserCRUD.get(self.session, user.id))

    def test_create_unicode_nickname(self):
        user = UserCRUD.create(self.session, "алиса", "h")
        self.assertEqual(UserCRUD.get(self.session, user.id).nickname, "алиса")
        user = UserCRUD.create(self.session, "앨리스", "h")
        self.assertEqual(UserCRUD.get(self.session, user.id).nickname, "앨리스")

    # ---------- READ ----------

    def test_get_existing(self):
        user = self.make_user()
        fetched = UserCRUD.get(self.session, user.id)
        self.assertIsNotNone(fetched)
        self.assertEqual(fetched.id, user.id)

    def test_get_nonexistent_returns_none(self):
        self.assertIsNone(UserCRUD.get(self.session, 999))

    def test_get_negative_id_returns_none(self):
        self.assertIsNone(UserCRUD.get(self.session, -1))

    def test_get_by_nickname_existing(self):
        user = self.make_user("alice")
        fetched = UserCRUD.get_by_nickname(self.session, "alice")
        self.assertEqual(fetched.id, user.id)

    def test_get_by_nickname_nonexistent(self):
        self.assertIsNone(UserCRUD.get_by_nickname(self.session, "ghost"))

    # ---------- LIST ----------

    def test_list_empty(self):
        self.assertEqual(UserCRUD.list(self.session), [])

    def test_list_returns_all(self):
        for i in range(5):
            UserCRUD.create(self.session, f"user{i}", f"h{i}")
        self.assertEqual(len(UserCRUD.list(self.session)), 5)

    def test_list_pagination_no_overlap(self):
        for i in range(10):
            UserCRUD.create(self.session, f"user{i}", f"h{i}")
        p1 = UserCRUD.list(self.session, skip=0, limit=3)
        p2 = UserCRUD.list(self.session, skip=3, limit=3)
        p3 = UserCRUD.list(self.session, skip=6, limit=3)
        p4 = UserCRUD.list(self.session, skip=9, limit=3)
        self.assertEqual([len(p1), len(p2), len(p3), len(p4)], [3, 3, 3, 1])
        all_ids = {user.id for page in (p1, p2, p3, p4) for user in page}
        self.assertEqual(len(all_ids), 10)

    def test_list_limit_zero_returns_empty(self):
        self.make_user()
        self.assertEqual(UserCRUD.list(self.session, skip=0, limit=0), [])

    def test_list_skip_past_end_returns_empty(self):
        self.make_user()
        self.assertEqual(UserCRUD.list(self.session, skip=100, limit=10), [])

    # ---------- UPDATE ----------

    def test_update_nickname_only(self):
        user = self.make_user("alice", "h")
        updated = UserCRUD.update(self.session, user.id, nickname="alice2")
        self.assertEqual(updated.nickname, "alice2")
        self.assertEqual(updated.password_hash, "h")

    def test_update_password_only(self):
        user = self.make_user("alice", "old")
        updated = UserCRUD.update(self.session, user.id, password_hash="new")
        self.assertEqual(updated.password_hash, "new")
        self.assertEqual(updated.nickname, "alice")

    def test_update_both_fields(self):
        user = self.make_user("alice", "old")
        updated = UserCRUD.update(
            self.session, user.id, nickname="bob", password_hash="new"
        )
        self.assertEqual(updated.nickname, "bob")
        self.assertEqual(updated.password_hash, "new")

    def test_update_nonexistent_returns_none(self):
        self.assertIsNone(UserCRUD.update(self.session, 999, nickname="xyz"))

    def test_update_none_values_are_ignored(self):
        user = self.make_user("alice", "h")
        updated = UserCRUD.update(
            self.session, user.id, nickname=None, password_hash=None
        )
        self.assertEqual(updated.nickname, "alice")
        self.assertEqual(updated.password_hash, "h")

    def test_update_with_no_fields_returns_unchanged(self):
        user = self.make_user("alice", "h")
        updated = UserCRUD.update(self.session, user.id)
        self.assertEqual(updated.nickname, "alice")

    def test_update_to_existing_nickname_raises(self):
        u1 = self.make_user("alice", "h1")
        self.make_user("bob", "h2")
        with self.assertRaises(IntegrityError):
            UserCRUD.update(self.session, u1.id, nickname="bob")
        self.session.rollback()

    # ---------- DELETE ----------

    def test_delete_existing(self):
        user = self.make_user()
        uid = user.id
        self.assertTrue(UserCRUD.delete(self.session, uid))
        self.assertIsNone(UserCRUD.get(self.session, uid))

    def test_delete_nonexistent_returns_false(self):
        self.assertFalse(UserCRUD.delete(self.session, 999))

    def test_delete_cascades_translations(self):
        user = self.make_user()
        book = self.make_book()
        translate = TranslationCRUD.create(
            self.session, language="en",
            book_id=book.id, translator_id=user.id,
        )

        translate_id = translate.id
        UserCRUD.delete(self.session, user.id)
        self.assertIsNone(TranslationCRUD.get(self.session, translate_id))
        self.assertIsNotNone(BookCRUD.get(self.session, book.id))


# ============================================================
#                        BOOK CRUD
# ============================================================

class TestBookCRUD(TestBase):

    # ---------- CREATE ----------

    def test_create_returns_persisted_book(self):
        book = BookCRUD.create(
            self.session,
            name="1984", description="Dystopia",
            author="George Orwell", country="UK",
        )
        self.assertIsNotNone(book.id)
        self.assertEqual(book.name, "1984")
        self.assertEqual(book.description, "Dystopia")
        self.assertEqual(book.author, "George Orwell")
        self.assertEqual(book.country, "UK")
        self.assertIsNotNone(BookCRUD.get(self.session, book.id))

    # ---------- READ ----------

    def test_get_existing(self):
        book = self.make_book()
        self.assertEqual(BookCRUD.get(self.session, book.id).name, book.name)

    def test_get_nonexistent_returns_none(self):
        self.assertIsNone(BookCRUD.get(self.session, 999))

    def test_get_negative_id_returns_none(self):
        self.assertIsNone(BookCRUD.get(self.session, -1))

    # ---------- LIST ----------

    def test_list_empty(self):
        self.assertEqual(BookCRUD.list(self.session), [])

    def test_list_returns_all(self):
        for i in range(5):
            self.make_book()
        self.assertEqual(len(BookCRUD.list(self.session)), 5)

    def test_list_pagination_no_overlap(self):
        for i in range(10):
            self.make_book()
        p1 = BookCRUD.list(self.session, skip=0, limit=3)
        p2 = BookCRUD.list(self.session, skip=3, limit=3)
        p3 = BookCRUD.list(self.session, skip=6, limit=3)
        p4 = BookCRUD.list(self.session, skip=9, limit=3)
        self.assertEqual([len(p1), len(p2), len(p3), len(p4)], [3, 3, 3, 1])
        all_ids = {book.id for page in (p1, p2, p3, p4) for book in page}
        self.assertEqual(len(all_ids), 10)

    # ---------- UPDATE ----------

    def test_update_partial_fields(self):
        book = self.make_book(author="Leo Tolstoy")
        updated = BookCRUD.update(
            self.session, book.id, name="New name", country="US"
        )
        self.assertEqual(updated.name, "New name")
        self.assertEqual(updated.country, "US")
        self.assertEqual(updated.author, "Leo Tolstoy")

    def test_update_nonexistent_returns_none(self):
        self.assertIsNone(BookCRUD.update(self.session, 999, name="x"))

    def test_update_none_values_are_ignored(self):
        book = self.make_book()
        updated = BookCRUD.update(self.session, book.id, name=None, author=None)
        self.assertEqual(updated.name, book.name)
        self.assertEqual(updated.author, book.author)

    def test_update_with_no_fields_returns_unchanged(self):
        book = self.make_book(name="Test name")
        updated = BookCRUD.update(self.session, book.id)
        self.assertEqual(updated.name, "Test name")

    # ---------- DELETE ----------

    def test_delete_existing(self):
        book = self.make_book()
        bid = book.id
        self.assertTrue(BookCRUD.delete(self.session, bid))
        self.assertIsNone(BookCRUD.get(self.session, bid))

    def test_delete_nonexistent_returns_false(self):
        self.assertFalse(BookCRUD.delete(self.session, 999))

    def test_delete_cascades_translations(self):
        book = self.make_book()
        user = self.make_user()
        translate = TranslationCRUD.create(
            self.session, language="en",
            book_id=book.id, translator_id=user.id,
        )
        translate_id = translate.id
        BookCRUD.delete(self.session, book.id)
        self.assertIsNone(TranslationCRUD.get(self.session, translate_id))
        self.assertIsNotNone(UserCRUD.get(self.session, user.id))


# ============================================================
#                     TRANSLATION CRUD
# ============================================================

class TestTranslationCRUD(TestBase):

    # ---------- CREATE ----------

    def test_create_returns_persisted_translate(self):
        user = self.make_user()
        book = self.make_book()
        translate = TranslationCRUD.create(
            self.session, language="en",
            book_id=book.id, translator_id=user.id,
        )
        self.assertIsNotNone(translate.id)
        self.assertEqual(translate.language, "en")
        self.assertEqual(translate.book_id, book.id)
        self.assertEqual(translate.translator_id, user.id)

    # ---------- READ ----------

    def test_get_existing(self):
        translate = self.make_translation(language="en")
        self.assertEqual(TranslationCRUD.get(self.session, translate.id).language, "en")

    def test_get_nonexistent_returns_none(self):
        self.assertIsNone(TranslationCRUD.get(self.session, 999))

    def test_list_by_book_filters(self):
        book = self.make_book()
        u1 = self.make_user("user1", "h1")
        u2 = self.make_user("user2", "h2")
        TranslationCRUD.create(self.session, language="en",
                               book_id=book.id, translator_id=u1.id)
        TranslationCRUD.create(self.session, language="de",
                               book_id=book.id, translator_id=u2.id)
        other = self.make_book(name="Other")
        TranslationCRUD.create(self.session, language="fr",
                               book_id=other.id, translator_id=u1.id)

        result = TranslationCRUD.list_by_book(self.session, book.id)
        self.assertEqual(len(result), 2)
        self.assertTrue(all(t.book_id == book.id for t in result))

    def test_list_by_book_empty(self):
        book = self.make_book()
        self.assertEqual(TranslationCRUD.list_by_book(self.session, book.id), [])

    def test_list_by_book_nonexistent(self):
        self.assertEqual(TranslationCRUD.list_by_book(self.session, 999), [])

    def test_list_by_user_filters(self):
        user = self.make_user()
        other_user = self.make_user("bob", "h")
        b1 = self.make_book(name="B1")
        b2 = self.make_book(name="B2")
        TranslationCRUD.create(self.session, language="en",
                               book_id=b1.id, translator_id=user.id)
        TranslationCRUD.create(self.session, language="de",
                               book_id=b2.id, translator_id=user.id)
        TranslationCRUD.create(self.session, language="fr",
                               book_id=b1.id, translator_id=other_user.id)

        result = TranslationCRUD.list_by_user(self.session, user.id)
        self.assertEqual(len(result), 2)
        self.assertTrue(all(t.translator_id == user.id for t in result))

    def test_list_by_user_empty(self):
        user = self.make_user()
        self.assertEqual(TranslationCRUD.list_by_user(self.session, user.id), [])

    def test_list_pagination(self):
        for i in range(5):
            self.make_translation(language=f"l{i}")
        p1 = TranslationCRUD.list(self.session, skip=0, limit=2)
        p2 = TranslationCRUD.list(self.session, skip=2, limit=2)
        p3 = TranslationCRUD.list(self.session, skip=4, limit=2)
        self.assertEqual([len(p1), len(p2), len(p3)], [2, 2, 1])
        ids = {t.id for p in (p1, p2, p3) for t in p}
        self.assertEqual(len(ids), 5)

    # ---------- UPDATE ----------

    def test_update_language_only(self):
        translate = self.make_translation()
        updated = TranslationCRUD.update(self.session, translate.id, language="de")
        self.assertEqual(updated.language, "de")
        self.assertEqual(updated.book_id, translate.book_id)
        self.assertEqual(updated.translator_id, translate.translator_id)

    def test_update_book_id(self):
        translate = self.make_translation()
        new_book = self.make_book(name="Other")
        updated = TranslationCRUD.update(self.session, translate.id, book_id=new_book.id)
        self.assertEqual(updated.book_id, new_book.id)

    def test_update_translator_id(self):
        translate = self.make_translation()
        new_user = self.make_user("bob", "h")
        updated = TranslationCRUD.update(
            self.session, translate.id, translator_id=new_user.id
        )
        self.assertEqual(updated.translator_id, new_user.id)

    def test_update_nonexistent_returns_none(self):
        self.assertIsNone(
            TranslationCRUD.update(self.session, 999, language="de")
        )

    def test_update_invalid_book_id_raises_value_error(self):
        translate = self.make_translation()
        with self.assertRaises(ValueError):
            TranslationCRUD.update(self.session, translate.id, book_id=999)

    def test_update_invalid_translator_id_raises_value_error(self):
        translate = self.make_translation()
        with self.assertRaises(ValueError):
            TranslationCRUD.update(self.session, translate.id, translator_id=999)

    def test_update_with_no_fields_returns_unchanged(self):
        translate = self.make_translation()
        updated = TranslationCRUD.update(self.session, translate.id)
        self.assertEqual(updated.language, "en")

    # ---------- DELETE ----------

    def test_delete_existing(self):
        translate = self.make_translation()
        tid = translate.id
        self.assertTrue(TranslationCRUD.delete(self.session, tid))
        self.assertIsNone(TranslationCRUD.get(self.session, tid))

    def test_delete_nonexistent_returns_false(self):
        self.assertFalse(TranslationCRUD.delete(self.session, 999))

    def test_delete_does_not_touch_book_or_user(self):
        translate = self.make_translation()
        book_id, user_id = translate.book_id, translate.translator_id
        TranslationCRUD.delete(self.session, translate.id)
        self.assertIsNotNone(BookCRUD.get(self.session, book_id))
        self.assertIsNotNone(UserCRUD.get(self.session, user_id))
