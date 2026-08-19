# from sqlalchemy.sql import column
# from sqlalchemy import Integer,String,ForeignKey

# from databse import Base

# class User(Base):
#     id = column(Integer,primary_key =True,index =True)
#     user_name = column(String)
#     email = column(String)
#     password = column(String)

# class Note(Base):
#     id = column(Integer)
#     title = column(String)
#     content = column(String)
from sqlalchemy import Column,Integer,String,Float
from sqlalchemy.ext.declarative import declarative_base
Base =declarative_base()

class Note(Base):

    __tablename__ = 'notes'

    id = Column(Integer,primary_key=True,index=True)
    title = Column(String(109))
    content = Column(String(256))
    author = Column(String(456))
    author_phone = Column(String(234))
    attached_file= Column(String(569))

