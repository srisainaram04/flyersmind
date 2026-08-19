from fastapi import FastAPI,HTTPException,UploadFile,File,Depends
from fastapi.responses import JSONResponse
from pydantic import BaseModel,field_validator
import os
from databse import session
from databse import engine
import models
from sqlalchemy.orm import Session
app =FastAPI()

models.Base.metadata.create_all(bind=engine)

fake_notes_db = [
    {
        "id": 1,
        "title": "Shopping List",
        "content": "Buy milk, eggs, bread, and fruits"
    },
    {
        "id": 2,
        "title": "Meeting Notes",
        "content": "Project meeting at 10 AM on Monday"
    },
    {
        "id": 3,
        "title": "Python Practice",
        "content": "Complete FastAPI CRUD operations"
    },
    {
        "id": 4,
        "title": "Workout Plan",
        "content": "30 minutes running and 20 push-ups"
    },
    {
        "id": 5,
        "title": "Books to Read",
        "content": "Atomic Habits, Clean Code"
    }
]


def db_init():
    db = session()
    count = db.query(models.Note).count
    if count ==0:
        for i in fake_notes_db:
            db.add(models.Note(**i))

    db.commit()
db_init()

class Note(BaseModel):
    id : int
    title : str
    content : str
    author :str
    author_phone :int 
    attached_file : str | None =None

    @field_validator('author_phone')
    @classmethod
    def validate_phone(cls,num):
        if  len(str(num)) !=10:
            raise ValueError('phone number must be 10 digits')
        return num


class NoteIn(Note):
    pass

class NoteOut(BaseModel):
    id : int
    title : str
    content : str
    author :str | None =None


@app.post('/notes/',response_model=NoteOut,status_code=201)
def post_details(note : NoteIn):
    for i in fake_notes_db:
        if i['id'] ==note.id:
            raise HTTPException(
                status_code=404,
                detail='Id is already exited'
            )
    fake_notes_db.append(note)
    return note

@app.get("/notes/", response_model=list[NoteOut])
def geting_list(title: str | None = None):
    if title is None:
        return fake_notes_db
    res = []
    for i in fake_notes_db:
        if i.title == title:
            res.append(i)
    if not res:
        raise HTTPException(
            status_code=404,
            detail="Title not found"
        )
    return res

@app.put('/notes/{note_id}')
def update(note_id :int,note: Note):
    for i in fake_notes_db:
        if i.id == note_id:
            i.title=note.title
            i.content =note.content
            i.author= note.author
            i.author_phone=note.author_phone
            return {'mess': 'updated sucefully'}
    raise HTTPException(
        status_code=404,
        detail="id is not listed"
    )
@app.delete('/notes/{note_id}')
def delete(note_id: int):
    for i in fake_notes_db:
        if  i.id == note_id:
            fake_notes_db.remove(i)
            return { 'mess': 'deleted suceffully'}
    raise HTTPException(
        status_code=404,
        detail="id is not listed"
        )

@app.post('/notes/{note_id}/attachment')
def upload_files(note_id : int,file : UploadFile=File(...)):
    for i in fake_notes_db:
        if i.id ==note_id:
            i.attached_file=file.filename

            return {
                'message' : 'file name added suceffully'
            }
    raise HTTPException(
        status_code=404,
        detail='id is not there in the database'
    )

def get_db():
    db = session()
    try:
        yield db
    finally:
        db.close()

@app.get('/notess')
def get_all_database(db : Session=Depends(get_db)):

    db_notes = db.query(models.Note).all()

    return db_notes


@app.post('/notess')
def add_notes_database(note : NoteIn ,db: Session= Depends(get_db)):
    db.add(models.Note(**note.model_dump()))
    db.commit()
    return note
@app.get('/notess/{note_id}')
def get_id_database(note_id : int,db : Session=Depends(get_db)):
    db_note = db.query(models.Note).filter(models.Note.id == note_id).first()
    return db_note


@app.put('/notess/{note_id}')
def update_note_database(note_id : int,note : NoteIn,db: Session=Depends(get_db)):
    db_note = db.query(models.Note).filter(models.Note.id == note_id).first()

    if db_note:
        db_note.title=note.title
        db_note.content =note.content
        db_note.author= note.author
        db_note.author_phone=note.author_phone

        db.commit()
    else:
        return 'id not not found'

@app.delete('/notess/{note_id}')
def delete_id_databse(note_id : int,db : Session =Depends(get_db)):
    db_note = db.query(models.Note).filter(models.Note.id == note_id).first()
    if db_note:
        db.delete(db_note)
        db.commit()
        return 'deleted sucesfully'
    else:
        return 'id not found'
