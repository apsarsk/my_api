from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

import models
import schemas
from database import engine, get_db

models.Base.metadata.create_all(bind=engine)

app= FastAPI(title="My User Api", version="1.0")


@app.get("/")
def root():
    return {"message": "Welcome to My User API", "version": "1.0", "docs": "/docs"}


@app.post(
    "/user",
    response_model=schemas.UserResponse,
    status_code=status.HTTP_201_CREATED
)
def create_user(
    user:schemas.UserCreate,
    db:Session=Depends(get_db)
):
    existing_user=db.query(models.User)\
                    .filter(models.User.email == user.email)\
                    .first()
    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Email already registered!"
        )
    new_user=models.User(
        name=user.name,
        email=user.email,
        age=user.age

    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user

@app.get(
    "/users",
    response_model=List[schemas.UserResponse]
)

def get_all_users(
    skip:int=0,
    limit:int=10,
    db:Session=Depends(get_db)
):
    users=db.query(models.User)\
    .offset(skip)\
    .limit(limit)\
    .all()

    return users

@app.get(
    "/users/{user_id}",response_model=schemas.UserResponse
)

def get_user(user_id:int,db:Session=Depends(get_db)):
    user=db.query(models.User)\
    .filter(models.User.id==user_id)\
    .first()
    if not user:
        raise HTTPException(
            status_code=404,
            detail=f"User with id {user_id} not found"

        )
    
    return user

# UPDATE USER — PUT /users/{id}
# ─────────────────────────────────────────
@app.put(
    "/users/{user_id}",
    response_model=schemas.UserResponse
)
def update_user(
    user_id: int,
    updated_data: schemas.UserCreate,
    db: Session = Depends(get_db)
):
    # Find the user
    user = db.query(models.User)\
             .filter(models.User.id == user_id)\
             .first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail=f"User with id {user_id} not found!"
        )

    # Update fields
    user.name  = updated_data.name
    user.email = updated_data.email
    user.age   = updated_data.age

    db.commit()        # Save changes
    db.refresh(user)   # Get updated data back

    return user

# ─────────────────────────────────────────
# DELETE USER — DELETE /users/{id}
# ─────────────────────────────────────────
@app.delete(
    "/users/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_user(
    user_id: int,
    db: Session = Depends(get_db)
):
    user = db.query(models.User)\
             .filter(models.User.id == user_id)\
             .first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail=f"User with id {user_id} not found!"
        )

    db.delete(user)   # Mark for deletion
    db.commit()       # Actually delete from PostgreSQL

    return None
