from unittest import TestCase
from sqlalchemy import create_engine, text

from minibooktranslationshop.models import Base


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