from database import SessionLocal, init_db
from models import Question

sample_questions = [
    # Physics
    {
        "question": "What is Newton's First Law of Motion?",
        "options": [
            "Force equals mass times acceleration",
            "An object at rest stays at rest unless acted upon by a force",
            "For every action there is an equal and opposite reaction",
            "Energy cannot be created or destroyed"
        ],
        "correct_answer": "An object at rest stays at rest unless acted upon by a force",
        "subject": "Physics",
        "difficulty": "easy"
    },
    {
        "question": "What is the SI unit of electric current?",
        "options": ["Volt", "Watt", "Ampere", "Ohm"],
        "correct_answer": "Ampere",
        "subject": "Physics",
        "difficulty": "easy"
    },
    {
        "question": "What is the speed of light in vacuum (approximately)?",
        "options": ["3 × 10⁶ m/s", "3 × 10⁸ m/s", "3 × 10¹⁰ m/s", "3 × 10⁴ m/s"],
        "correct_answer": "3 × 10⁸ m/s",
        "subject": "Physics",
        "difficulty": "medium"
    },
    {
        "question": "Which particle has a negative charge?",
        "options": ["Proton", "Neutron", "Electron", "Positron"],
        "correct_answer": "Electron",
        "subject": "Physics",
        "difficulty": "easy"
    },
    {
        "question": "What is the formula for kinetic energy?",
        "options": ["KE = mv", "KE = ½mv²", "KE = mgh", "KE = mv²"],
        "correct_answer": "KE = ½mv²",
        "subject": "Physics",
        "difficulty": "medium"
    },
    # Computer Science
    {
        "question": "What does CPU stand for?",
        "options": [
            "Central Processing Unit",
            "Computer Personal Unit",
            "Central Program Utility",
            "Computer Processing Unit"
        ],
        "correct_answer": "Central Processing Unit",
        "subject": "Computer Science",
        "difficulty": "easy"
    },
    {
        "question": "What is the time complexity of binary search?",
        "options": ["O(n)", "O(n²)", "O(log n)", "O(1)"],
        "correct_answer": "O(log n)",
        "subject": "Computer Science",
        "difficulty": "medium"
    },
    {
        "question": "Which data structure uses LIFO (Last In First Out)?",
        "options": ["Queue", "Stack", "Array", "Linked List"],
        "correct_answer": "Stack",
        "subject": "Computer Science",
        "difficulty": "easy"
    },
    {
        "question": "What does HTML stand for?",
        "options": [
            "Hyper Text Markup Language",
            "High Tech Modern Language",
            "Hyper Transfer Markup Language",
            "Home Tool Markup Language"
        ],
        "correct_answer": "Hyper Text Markup Language",
        "subject": "Computer Science",
        "difficulty": "easy"
    },
    {
        "question": "Which sorting algorithm has the best average-case time complexity?",
        "options": ["Bubble Sort", "Insertion Sort", "Quick Sort", "Selection Sort"],
        "correct_answer": "Quick Sort",
        "subject": "Computer Science",
        "difficulty": "medium"
    },
    # Mathematics
    {
        "question": "What is the value of π (pi) to two decimal places?",
        "options": ["3.12", "3.14", "3.16", "3.18"],
        "correct_answer": "3.14",
        "subject": "Mathematics",
        "difficulty": "easy"
    },
    {
        "question": "What is the derivative of x²?",
        "options": ["x", "2x", "x²", "2x²"],
        "correct_answer": "2x",
        "subject": "Mathematics",
        "difficulty": "medium"
    },
    {
        "question": "What is the sum of angles in a triangle?",
        "options": ["90°", "180°", "270°", "360°"],
        "correct_answer": "180°",
        "subject": "Mathematics",
        "difficulty": "easy"
    },
    {
        "question": "What is the integral of 2x?",
        "options": ["x", "x²", "2x²", "x² + C"],
        "correct_answer": "x² + C",
        "subject": "Mathematics",
        "difficulty": "medium"
    },
    {
        "question": "What is log₁₀(1000)?",
        "options": ["2", "3", "4", "10"],
        "correct_answer": "3",
        "subject": "Mathematics",
        "difficulty": "medium"
    },
    # Chemistry
    {
        "question": "What is the chemical symbol for Gold?",
        "options": ["Go", "Gd", "Au", "Ag"],
        "correct_answer": "Au",
        "subject": "Chemistry",
        "difficulty": "easy"
    },
    {
        "question": "What is the pH of pure water?",
        "options": ["0", "7", "14", "1"],
        "correct_answer": "7",
        "subject": "Chemistry",
        "difficulty": "easy"
    },
    {
        "question": "How many electrons are in a neutral Hydrogen atom?",
        "options": ["0", "1", "2", "3"],
        "correct_answer": "1",
        "subject": "Chemistry",
        "difficulty": "easy"
    },
    {
        "question": "What is the most abundant gas in Earth's atmosphere?",
        "options": ["Oxygen", "Carbon Dioxide", "Nitrogen", "Hydrogen"],
        "correct_answer": "Nitrogen",
        "subject": "Chemistry",
        "difficulty": "medium"
    },
    {
        "question": "What type of bond is formed when electrons are shared?",
        "options": ["Ionic bond", "Covalent bond", "Metallic bond", "Hydrogen bond"],
        "correct_answer": "Covalent bond",
        "subject": "Chemistry",
        "difficulty": "medium"
    },
    # General Knowledge
    {
        "question": "What is the capital of Japan?",
        "options": ["Seoul", "Beijing", "Tokyo", "Bangkok"],
        "correct_answer": "Tokyo",
        "subject": "General",
        "difficulty": "easy"
    },
    {
        "question": "In what year did World War II end?",
        "options": ["1943", "1944", "1945", "1946"],
        "correct_answer": "1945",
        "subject": "General",
        "difficulty": "easy"
    },
    {
        "question": "Who painted the Mona Lisa?",
        "options": ["Michelangelo", "Leonardo da Vinci", "Raphael", "Donatello"],
        "correct_answer": "Leonardo da Vinci",
        "subject": "General",
        "difficulty": "easy"
    },
    {
        "question": "What is the largest planet in our solar system?",
        "options": ["Saturn", "Neptune", "Jupiter", "Uranus"],
        "correct_answer": "Jupiter",
        "subject": "General",
        "difficulty": "easy"
    },
    {
        "question": "What is the largest organ in the human body?",
        "options": ["Heart", "Liver", "Brain", "Skin"],
        "correct_answer": "Skin",
        "subject": "General",
        "difficulty": "medium"
    }
]


def seed_database():
    """Seed the database with sample questions"""
    init_db()
    db = SessionLocal()
    
    try:
        # Clear existing questions
        db.query(Question).delete()
        db.commit()
        print("Cleared existing questions")
        
        # Insert new questions
        for q_data in sample_questions:
            question = Question(**q_data)
            db.add(question)
        
        db.commit()
        print(f"Inserted {len(sample_questions)} questions")
        print("Database seeded successfully!")
        
    except Exception as e:
        print(f"Error seeding database: {e}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
