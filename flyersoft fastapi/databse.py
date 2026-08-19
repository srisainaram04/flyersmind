from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
DB_URl = 'mysql+pymysql://root:Srisai%402004@localhost:3306/fastapi'
engine = create_engine(DB_URl)
session = sessionmaker(autoflush=False,autocommit= False,bind=engine)
