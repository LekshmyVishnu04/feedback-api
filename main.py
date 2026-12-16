
from typing_extensions import Annotated

from fastapi import FastAPI, Depends, Form, HTTPException, UploadFile, File, status
from pydantic import BaseModel, Field, WithJsonSchema
from sqlalchemy.orm import Session
from sqlalchemy import text

from database import engine, Base, get_db
from models import Feedback as FeedbackModel


# Pydantic schema for feedback validation
class FeedbackCreate(BaseModel):
    message: str = Field(min_length=5)
    user: str = Field(min_length=3)
    rating: int = Field(ge=1, le=5)


# Pydantic schema for practice feedback
class FeedbackResponse(BaseModel):
    message: str = Field(min_length=5)
    user: str = Field(min_length=3)
    rating: int = Field(ge=1, le=5)


app = FastAPI()

UploadFile = Annotated[
    UploadFile,
    WithJsonSchema({
        "type": "string",
        "format": "binary"
    })
]


feedbacks = [
    "Excellent service",
    "Fast delivery",
    "Friendly support"
]

products = [
    "Laptops",
    "Keyboard",
    "Mouse"
]


# Create database tables when application starts
@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)


# Home
@app.get("/")
def home():
    return {
        "message": "Hello from FastAPI"
    }


# Student routes
@app.get("/student")
def get_student():
    return {
        "id": 101,
        "name": "Arun",
        "age": 22,
        "course": "Python"
    }


@app.get("/welcome")
def welcome():
    return {
        "message": "Welcome to the Home Page"
    }


@app.get("/student/{student_id}")
def get_student_by_id(student_id: int):
    return {
        "student_id": student_id,
        "message": "Student details retrieved"
    }


# Product routes
@app.get("/products")
def get_products(category: str, price: int, color: str):
    return {
        "category": category,
        "price": price,
        "color": color
    }


@app.get("/productList")
def get_product_list():
    return products


@app.get("/product/{product_id}")
def get_product_by_id(product_id: int):
    if product_id < 0 or product_id >= len(products):
        return {"message": "Product not found"}

    return products[product_id]


@app.get("/search")
def search_products(category: str):
    return {
        "category": category,
        "products": products if category.lower() == "laptops" else []
    }


# Mathematical routes
@app.get("/add/{a}/{b}")
def add_numbers(a: int, b: int):
    return {
        "a": a,
        "b": b,
        "result": a + b
    }


@app.get("/subtract")
def subtract_numbers(a: int, b: int):
    return {
        "a": a,
        "b": b,
        "result": a - b
    }


@app.get("/evenorodd/{number}")
def even_or_odd(number: int):
    return {
        "number": number,
        "result": "Even" if number % 2 == 0 else "Odd"
    }


# Feedback practice route (does not save to database)
@app.get("/feedbacks")
def get_feedbacks():
    return feedbacks


@app.post("/feedback")
def create_feedback(feedback: FeedbackResponse):
    return {
        "status": "success",
        "message": feedback.message,
        "user": feedback.user,
        "rating": feedback.rating
    }


@app.get("/test-db")
def test_database_connection():
    try:
        with engine.connect() as connection:

            result = connection.execute(
                text("SELECT current_database()")
            )

            db_name = result.scalar()

            return {
                "status": "success",
                "message": "Database connected successfully!",
                "database": db_name
            }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


# Feedback database insertion route
@app.post("/feedback_insert", status_code=status.HTTP_201_CREATED)
def insert_feedback(
    feedback: FeedbackCreate,
    db: Session = Depends(get_db)
):
    new_feedback = FeedbackModel(
        message=feedback.message,
        user=feedback.user,
        rating=feedback.rating
    )

    db.add(new_feedback)
    db.commit()
    db.refresh(new_feedback)

    return {
        "status": "success",
        "message": "Feedback saved successfully",
        "feedback_id": new_feedback.id,
        "feedback": {
            "message": new_feedback.message,
            "user": new_feedback.user,
            "rating": new_feedback.rating
        }
    }


# Retrieve all feedback from database
@app.get("/feedbacklist")
def get_all_feedback(db: Session = Depends(get_db)):
    return db.query(FeedbackModel).all()


@app.get("/feedbackselected/{feedback_id}")
def get_selected_feedback(feedback_id: int, db: Session = Depends(get_db)):
    return db.query(FeedbackModel).filter(FeedbackModel.id == feedback_id).first()


@app.put("/feedbackupdate/{feedback_id}")
def update_feedback(
    feedback_id: int,
    feedback: FeedbackCreate,
    db: Session = Depends(get_db)
):
    existing_feedback = db.query(FeedbackModel).filter(
        FeedbackModel.id == feedback_id).first()

    if not existing_feedback:
        raise HTTPException(
            status_code=404,
            detail="Feedback not found"
        )

    existing_feedback.message = feedback.message
    existing_feedback.user = feedback.user
    existing_feedback.rating = feedback.rating

    db.commit()
    db.refresh(existing_feedback)

    return {
        "status": "success",
        "message": "Feedback updated successfully",
        "feedback": {
            "id": existing_feedback.id,
            "message": existing_feedback.message,
            "user": existing_feedback.user,
            "rating": existing_feedback.rating
        }
    }


@app.delete("/feedbackdelete/{feedback_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_feedback(feedback_id: int, db: Session = Depends(get_db)):
    existing_feedback = db.query(FeedbackModel).filter(
        FeedbackModel.id == feedback_id).first()

    if not existing_feedback:
        raise HTTPException(
            status_code=404,
            detail="Feedback not found/available"
        )

    db.delete(existing_feedback)
    db.commit()

    return {
        "status": "success",
        "message": "Feedback deleted successfully"
    }


@app.post("/upload")
def upload_file(file: UploadFile = File(...), name: str = Form(...), category: str = Form(...)):
    allowed_extensions = ["jpg", "jpeg", "png", "gif"]
    file_extension = file.filename.split(".")[-1].lower()

    if file_extension not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail="Invalid file extension"
        )

    return {
        "message": "Upload file endpoint",
        "file_name": file.filename,
        "name": name,
        "category": category,
        "file": file.file
    }


@app.post("/upload-multiple")
async def upload_multiple_files(
    files: list[UploadFile] = File(...)
):
    return {
        "files": [
            file.filename
            for file in files
        ]
    }
