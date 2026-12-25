from sqlalchemy import create_engine

from minibooktranslationshop.models import Base
import minibooktranslationshop.db_sqllite

db_engine = create_engine('sqlite:///:memory:')

if __name__ == '__main__':
    Base.metadata.create_all(db_engine)
