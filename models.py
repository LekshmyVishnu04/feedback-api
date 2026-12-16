
from sqlalchemy import Column, Integer, String
from database import Base


class Feedback(Base):

    __tablename__ = "feedback"

    id = Column(Integer, primary_key=True, index=True)

    message = Column(String(255), nullable=False)

    user = Column(String(100), nullable=False)

    rating = Column(Integer, nullable=False)
