from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel, field_validator

import models
from database import engine, get_db

models.Base.metadata.create_all(bind=engine)

app = FastAPI()


class Note(BaseModel):
    title: str
    content: str
    author: str
    author_phone: str
    attached_file: str | None = None

    @field_validator("author_phone")
    @classmethod
    def validate_phone(cls, value):
        if len(value) != 10:
            raise ValueError("Phone number must be 10 digits")
        return value


class NoteOut(BaseModel):
    id: int
    title: str
    content: str
    author: str
    author_phone: str
    attached_file: str | None = None

    class Config:
        from_attributes = True


@app.post("/notes/", response_model=NoteOut, status_code=201)
def create_note(note: Note, db: Session = Depends(get_db)):

    new_note = models.Note(**note.model_dump())

    db.add(new_note)
    db.commit()
    db.refresh(new_note)

    return new_note


@app.get("/notes/", response_model=list[NoteOut])
def get_notes(db: Session = Depends(get_db)):

    return db.query(models.Note).all()


@app.get("/notes/{note_id}", response_model=NoteOut)
def get_note(note_id: int, db: Session = Depends(get_db)):

    note = db.query(models.Note).filter(models.Note.id == note_id).first()

    if note is None:
        raise HTTPException(
            status_code=404,
            detail="Note not found"
        )

    return note


@app.put("/notes/{note_id}", response_model=NoteOut)
def update_note(note_id: int, note: Note, db: Session = Depends(get_db)):

    note_query = db.query(models.Note).filter(models.Note.id == note_id)

    existing_note = note_query.first()

    if existing_note is None:
        raise HTTPException(
            status_code=404,
            detail="Note not found"
        )

    note_query.update(note.model_dump())

    db.commit()

    return note_query.first()


@app.delete("/notes/{note_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_note(note_id: int, db: Session = Depends(get_db)):

    note_query = db.query(models.Note).filter(models.Note.id == note_id)

    existing_note = note_query.first()

    if existing_note is None:
        raise HTTPException(
            status_code=404,
            detail="Note not found"
        )

    note_query.delete()

    db.commit()

    return