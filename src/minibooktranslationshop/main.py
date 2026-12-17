from sqlalchemy import create_engine

from models import Base

if __name__ == '__main__':
    db_engine = create_engine('sqlite:///:memory:')

    Base.metadata.create_all(db_engine)
