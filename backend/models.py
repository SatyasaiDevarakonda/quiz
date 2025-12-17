from sqlalchemy import Column, Integer, String, JSON, DateTime, ForeignKey, Boolean, Float
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base

class Question(Base):
    __tablename__ = "questions"
    
    id = Column(Integer, primary_key=True, index=True)
    question = Column(String, nullable=False)
    options = Column(JSON, nullable=False)  # List of 4 options
    correct_answer = Column(String, nullable=False)
    subject = Column(String, default="General")
    difficulty = Column(String, default="medium")
    created_at = Column(DateTime, default=datetime.utcnow)


class Room(Base):
    __tablename__ = "rooms"
    
    id = Column(Integer, primary_key=True, index=True)
    room_code = Column(String, unique=True, index=True, nullable=False)
    status = Column(String, default="waiting")  # waiting, playing, finished
    current_question_index = Column(Integer, default=0)
    questions_per_game = Column(Integer, default=5)
    time_per_question = Column(Integer, default=15)
    question_ids = Column(JSON, default=list)  # List of question IDs
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    players = relationship("Player", back_populates="room", cascade="all, delete-orphan")


class Player(Base):
    __tablename__ = "players"
    
    id = Column(Integer, primary_key=True, index=True)
    room_id = Column(Integer, ForeignKey("rooms.id"), nullable=False)
    socket_id = Column(String, nullable=False)
    name = Column(String, nullable=False)
    score = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    room = relationship("Room", back_populates="players")
    answers = relationship("PlayerAnswer", back_populates="player", cascade="all, delete-orphan")


class PlayerAnswer(Base):
    __tablename__ = "player_answers"
    
    id = Column(Integer, primary_key=True, index=True)
    player_id = Column(Integer, ForeignKey("players.id"), nullable=False)
    question_index = Column(Integer, nullable=False)
    answer = Column(String, nullable=True)
    correct = Column(Boolean, default=False)
    time_spent = Column(Float, default=0)
    points_earned = Column(Integer, default=0)
    
    player = relationship("Player", back_populates="answers")
