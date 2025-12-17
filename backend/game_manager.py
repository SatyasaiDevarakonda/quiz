import asyncio
import random
import json
from datetime import datetime
from typing import Dict, List, Optional, Set
from fastapi import WebSocket
from sqlalchemy.orm import Session
from models import Room, Player, PlayerAnswer, Question

class ConnectionManager:
    """Manages WebSocket connections and rooms"""
    
    def __init__(self):
        # socket_id -> WebSocket
        self.active_connections: Dict[str, WebSocket] = {}
        # room_code -> Set of socket_ids
        self.rooms: Dict[str, Set[str]] = {}
        # room_code -> asyncio.Task (timer)
        self.game_timers: Dict[str, asyncio.Task] = {}
        # socket_id -> room_code
        self.socket_to_room: Dict[str, str] = {}
    
    async def connect(self, websocket: WebSocket, socket_id: str):
        await websocket.accept()
        self.active_connections[socket_id] = websocket
    
    def disconnect(self, socket_id: str):
        if socket_id in self.active_connections:
            del self.active_connections[socket_id]
        
        # Remove from room
        room_code = self.socket_to_room.get(socket_id)
        if room_code and room_code in self.rooms:
            self.rooms[room_code].discard(socket_id)
            if not self.rooms[room_code]:
                del self.rooms[room_code]
        
        if socket_id in self.socket_to_room:
            del self.socket_to_room[socket_id]
    
    def join_room(self, socket_id: str, room_code: str):
        if room_code not in self.rooms:
            self.rooms[room_code] = set()
        self.rooms[room_code].add(socket_id)
        self.socket_to_room[socket_id] = room_code
    
    async def send_personal(self, socket_id: str, message: dict):
        if socket_id in self.active_connections:
            try:
                await self.active_connections[socket_id].send_json(message)
            except:
                pass
    
    async def broadcast_to_room(self, room_code: str, message: dict):
        if room_code in self.rooms:
            for socket_id in self.rooms[room_code]:
                await self.send_personal(socket_id, message)
    
    def get_room_code(self, socket_id: str) -> Optional[str]:
        return self.socket_to_room.get(socket_id)


class GameManager:
    """Handles all game logic"""
    
    def __init__(self, connection_manager: ConnectionManager):
        self.cm = connection_manager
    
    @staticmethod
    def generate_room_code(db: Session) -> str:
        """Generate unique 4-digit room code"""
        while True:
            code = str(random.randint(1000, 9999))
            existing = db.query(Room).filter(
                Room.room_code == code,
                Room.status != "finished"
            ).first()
            if not existing:
                return code
    
    async def create_room(self, db: Session, socket_id: str, player_name: str):
        """Create a new game room"""
        try:
            # Generate room code
            room_code = self.generate_room_code(db)
            
            # Get random questions
            all_questions = db.query(Question).all()
            if len(all_questions) < 5:
                await self.cm.send_personal(socket_id, {
                    "event": "error",
                    "data": {"message": "Not enough questions in database"}
                })
                return
            
            selected = random.sample(all_questions, 5)
            question_ids = [q.id for q in selected]
            
            # Create room
            room = Room(
                room_code=room_code,
                status="waiting",
                question_ids=question_ids
            )
            db.add(room)
            db.commit()
            db.refresh(room)
            
            # Create player
            player = Player(
                room_id=room.id,
                socket_id=socket_id,
                name=player_name
            )
            db.add(player)
            db.commit()
            
            # Join socket room
            self.cm.join_room(socket_id, room_code)
            
            # Send response
            await self.cm.send_personal(socket_id, {
                "event": "room_created",
                "data": {
                    "roomCode": room_code,
                    "player": {"name": player_name, "score": 0}
                }
            })
            
        except Exception as e:
            await self.cm.send_personal(socket_id, {
                "event": "error",
                "data": {"message": f"Failed to create room: {str(e)}"}
            })
    
    async def join_room(self, db: Session, socket_id: str, room_code: str, player_name: str):
        """Join an existing room"""
        try:
            room = db.query(Room).filter(
                Room.room_code == room_code,
                Room.status == "waiting"
            ).first()
            
            if not room:
                await self.cm.send_personal(socket_id, {
                    "event": "error",
                    "data": {"message": "Room not found or game already started"}
                })
                return
            
            if len(room.players) >= 2:
                await self.cm.send_personal(socket_id, {
                    "event": "error",
                    "data": {"message": "Room is full"}
                })
                return
            
            # Create player
            player = Player(
                room_id=room.id,
                socket_id=socket_id,
                name=player_name
            )
            db.add(player)
            db.commit()
            db.refresh(room)
            
            # Join socket room
            self.cm.join_room(socket_id, room_code)
            
            # Prepare players data
            players_data = [{"name": p.name, "score": p.score} for p in room.players]
            is_ready = len(room.players) == 2
            
            # Broadcast to room
            await self.cm.broadcast_to_room(room_code, {
                "event": "player_joined",
                "data": {
                    "roomCode": room_code,
                    "players": players_data,
                    "isReady": is_ready
                }
            })
            
            # Auto-start when 2 players
            if is_ready:
                await asyncio.sleep(3)
                await self.start_game(db, room_code)
                
        except Exception as e:
            await self.cm.send_personal(socket_id, {
                "event": "error",
                "data": {"message": f"Failed to join room: {str(e)}"}
            })
    
    async def start_game(self, db: Session, room_code: str):
        """Start the quiz game"""
        room = db.query(Room).filter(Room.room_code == room_code).first()
        if not room or len(room.players) != 2:
            return
        
        room.status = "playing"
        room.current_question_index = 0
        db.commit()
        
        await self.cm.broadcast_to_room(room_code, {
            "event": "start_quiz",
            "data": {
                "totalQuestions": len(room.question_ids),
                "timePerQuestion": room.time_per_question
            }
        })
        
        await asyncio.sleep(1)
        await self.send_question(db, room_code)
    
    async def send_question(self, db: Session, room_code: str):
        """Send current question to room"""
        room = db.query(Room).filter(Room.room_code == room_code).first()
        if not room or room.status != "playing":
            return
        
        question_id = room.question_ids[room.current_question_index]
        question = db.query(Question).filter(Question.id == question_id).first()
        
        await self.cm.broadcast_to_room(room_code, {
            "event": "next_question",
            "data": {
                "questionIndex": room.current_question_index,
                "totalQuestions": len(room.question_ids),
                "question": question.question,
                "options": question.options,
                "timeLimit": room.time_per_question
            }
        })
        
        # Start timer
        timer_task = asyncio.create_task(
            self.question_timer(db, room_code, room.time_per_question)
        )
        self.cm.game_timers[room_code] = timer_task
    
    async def question_timer(self, db: Session, room_code: str, seconds: int):
        """Timer for question - triggers time_up when expires"""
        try:
            await asyncio.sleep(seconds)
            await self.handle_time_up(db, room_code)
        except asyncio.CancelledError:
            pass
    
    async def handle_time_up(self, db: Session, room_code: str):
        """Handle timer expiration"""
        room = db.query(Room).filter(Room.room_code == room_code).first()
        if not room or room.status != "playing":
            return
        
        question_id = room.question_ids[room.current_question_index]
        question = db.query(Question).filter(Question.id == question_id).first()
        
        # Mark unanswered players
        for player in room.players:
            has_answered = db.query(PlayerAnswer).filter(
                PlayerAnswer.player_id == player.id,
                PlayerAnswer.question_index == room.current_question_index
            ).first()
            
            if not has_answered:
                answer = PlayerAnswer(
                    player_id=player.id,
                    question_index=room.current_question_index,
                    answer=None,
                    correct=False,
                    time_spent=room.time_per_question,
                    points_earned=0
                )
                db.add(answer)
        
        db.commit()
        db.refresh(room)
        
        players_data = [{"name": p.name, "score": p.score} for p in room.players]
        
        await self.cm.broadcast_to_room(room_code, {
            "event": "time_up",
            "data": {
                "correctAnswer": question.correct_answer,
                "players": players_data
            }
        })
        
        await asyncio.sleep(2)
        await self.next_question(db, room_code)
    
    async def submit_answer(self, db: Session, socket_id: str, room_code: str, 
                           answer: str, time_spent: float):
        """Process submitted answer"""
        room = db.query(Room).filter(Room.room_code == room_code).first()
        if not room or room.status != "playing":
            return
        
        player = db.query(Player).filter(
            Player.room_id == room.id,
            Player.socket_id == socket_id
        ).first()
        
        if not player:
            return
        
        # Check for double answer
        existing = db.query(PlayerAnswer).filter(
            PlayerAnswer.player_id == player.id,
            PlayerAnswer.question_index == room.current_question_index
        ).first()
        
        if existing:
            return
        
        # Get current question
        question_id = room.question_ids[room.current_question_index]
        question = db.query(Question).filter(Question.id == question_id).first()
        
        # Validate answer
        is_correct = answer == question.correct_answer
        
        # Calculate score
        points = 0
        if is_correct:
            time_bonus = max(0, room.time_per_question - time_spent)
            points = int(100 + (time_bonus * 10))
        
        # Record answer
        player_answer = PlayerAnswer(
            player_id=player.id,
            question_index=room.current_question_index,
            answer=answer,
            correct=is_correct,
            time_spent=time_spent,
            points_earned=points
        )
        db.add(player_answer)
        
        player.score += points
        db.commit()
        db.refresh(room)
        
        # Prepare players data with answered status
        players_data = []
        for p in room.players:
            answered = db.query(PlayerAnswer).filter(
                PlayerAnswer.player_id == p.id,
                PlayerAnswer.question_index == room.current_question_index
            ).first() is not None
            players_data.append({
                "name": p.name,
                "score": p.score,
                "answered": answered
            })
        
        # Broadcast score update
        await self.cm.broadcast_to_room(room_code, {
            "event": "score_update",
            "data": {"players": players_data}
        })
        
        # Send individual result
        await self.cm.send_personal(socket_id, {
            "event": "answer_result",
            "data": {
                "correct": is_correct,
                "correctAnswer": question.correct_answer,
                "pointsEarned": points
            }
        })
        
        # Check if both answered
        all_answered = all(
            db.query(PlayerAnswer).filter(
                PlayerAnswer.player_id == p.id,
                PlayerAnswer.question_index == room.current_question_index
            ).first() is not None
            for p in room.players
        )
        
        if all_answered:
            # Cancel timer
            if room_code in self.cm.game_timers:
                self.cm.game_timers[room_code].cancel()
                del self.cm.game_timers[room_code]
            
            await asyncio.sleep(2)
            await self.next_question(db, room_code)
    
    async def next_question(self, db: Session, room_code: str):
        """Move to next question or end game"""
        room = db.query(Room).filter(Room.room_code == room_code).first()
        if not room or room.status != "playing":
            return
        
        room.current_question_index += 1
        
        # Check if game over
        if room.current_question_index >= len(room.question_ids):
            room.status = "finished"
            db.commit()
            
            # Determine winner
            players = sorted(room.players, key=lambda p: p.score, reverse=True)
            winner = None
            is_draw = False
            
            if players[0].score > players[1].score:
                winner = players[0].name
            elif players[0].score == players[1].score:
                is_draw = True
            
            # Prepare final data
            players_data = []
            for p in room.players:
                correct_count = db.query(PlayerAnswer).filter(
                    PlayerAnswer.player_id == p.id,
                    PlayerAnswer.correct == True
                ).count()
                players_data.append({
                    "name": p.name,
                    "score": p.score,
                    "correctAnswers": correct_count,
                    "totalQuestions": len(room.question_ids)
                })
            
            await self.cm.broadcast_to_room(room_code, {
                "event": "game_over",
                "data": {
                    "winner": winner,
                    "isDraw": is_draw,
                    "players": players_data
                }
            })
            
            # Cleanup timer
            if room_code in self.cm.game_timers:
                self.cm.game_timers[room_code].cancel()
                del self.cm.game_timers[room_code]
            
            return
        
        db.commit()
        await self.send_question(db, room_code)
    
    async def handle_disconnect(self, db: Session, socket_id: str):
        """Handle player disconnection"""
        room_code = self.cm.get_room_code(socket_id)
        if not room_code:
            return
        
        room = db.query(Room).filter(Room.room_code == room_code).first()
        if room and room.status != "finished":
            # Cancel timer
            if room_code in self.cm.game_timers:
                self.cm.game_timers[room_code].cancel()
                del self.cm.game_timers[room_code]
            
            # Notify other player
            await self.cm.broadcast_to_room(room_code, {
                "event": "player_disconnected",
                "data": {"message": "Opponent disconnected. Game ended."}
            })
            
            room.status = "finished"
            db.commit()
        
        self.cm.disconnect(socket_id)


# Global instances
connection_manager = ConnectionManager()
game_manager = GameManager(connection_manager)
