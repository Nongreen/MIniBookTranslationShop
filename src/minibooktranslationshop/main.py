from sqlalchemy import create_engine

from minibooktranslationshop.models import Base

db_engine = create_engine('sqlite:///:memory:')

if __name__ == '__main__':
    Base.metadata.create_all(db_engine)
