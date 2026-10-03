from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import mysql.connector
from mysql.connector import IntegrityError
from dotenv import load_dotenv
import os

load_dotenv()

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    return {"message": "AI Career &Assistant API is running!"}


@app.get("/database-test")
def database_test():
    connection = mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )

    connection.close()

    return {"message": "MySQL database connected successfully!"}


@app.post("/register")
def register_user(name: str, email: str, password: str):
    connection = mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )

    cursor = connection.cursor()

    query = """
        INSERT INTO users (name, email, password)
        VALUES (%s, %s, %s)
    """

    try:
        cursor.execute(query, (name, email, password))
        connection.commit()

        return {"message": "User registered successfully!"}

    except IntegrityError:
        connection.rollback()
        return {"message": "Email already registered!"}

    finally:
        cursor.close()
        connection.close()
@app.post("/login")
def login_user(email: str, password: str):
    connection = mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )

    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT id, name, email
        FROM users
        WHERE email = %s AND password = %s
    """

    cursor.execute(query, (email, password))
    user = cursor.fetchone()

    cursor.close()
    connection.close()

    if user:
        return {
            "message": "Login successful!",
            "user": user
        }

    return {
        "message": "Invalid email or password!"
    }
@app.post("/create-profile")
def create_profile(
    user_id: int,
    education: str,
    skills: str,
    interests: str,
    career_goal: str
):
    connection = mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )

    cursor = connection.cursor()

    query = """
        INSERT INTO career_profiles
        (user_id, education, skills, interests, career_goal)
        VALUES (%s, %s, %s, %s, %s)
    """

    try:
        cursor.execute(
            query,
            (user_id, education, skills, interests, career_goal)
        )

        connection.commit()

        return {
            "message": "Career profile saved successfully!"
        }

    except IntegrityError:
        connection.rollback()

        return {
            "message": "User already has a career profile!"
        }

    finally:
        cursor.close()
        connection.close()
@app.get("/profile/{user_id}")
def get_profile(user_id: int):
    connection = mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )

    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT user_id, education, skills, interests, career_goal
        FROM career_profiles
        WHERE user_id = %s
    """

    cursor.execute(query, (user_id,))
    profile = cursor.fetchone()

    cursor.close()
    connection.close()

    if profile:
        return profile

    return {"message": "Profile not found!"}
@app.put("/profile/{user_id}")
def update_profile(
    user_id: int,
    education: str,
    skills: str,
    interests: str,
    career_goal: str
):
    connection = mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )

    cursor = connection.cursor()

    query = """
        UPDATE career_profiles
        SET education = %s,
            skills = %s,
            interests = %s,
            career_goal = %s
        WHERE user_id = %s
    """

    cursor.execute(
        query,
        (education, skills, interests, career_goal, user_id)
    )

    connection.commit()

    if cursor.rowcount == 0:
        cursor.close()
        connection.close()
        return {"message": "Profile not found!"}

    cursor.close()
    connection.close()

    return {"message": "Career profile updated successfully!"}
@app.delete("/profile/{user_id}")
def delete_profile(user_id: int):
    connection = mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )

    cursor = connection.cursor()

    query = """
        DELETE FROM career_profiles
        WHERE user_id = %s
    """

    cursor.execute(query, (user_id,))
    connection.commit()

    if cursor.rowcount == 0:
        cursor.close()
        connection.close()
        return {"message": "Profile not found!"}

    cursor.close()
    connection.close()

    return {"message": "Career profile deleted successfully!"}
# AI CAREER RECOMMENDATION
@app.get("/career-recommendation/{user_id}")
def career_recommendation(user_id: int):
    connection = mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )

    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT education, skills, interests, career_goal
        FROM career_profiles
        WHERE user_id = %s
    """

    cursor.execute(query, (user_id,))
    profile = cursor.fetchone()

    cursor.close()
    connection.close()

    if not profile:
        return {
            "message": "Career profile not found!"
        }

    skills = profile["skills"].lower()
    interests = profile["interests"].lower()
    career_goal = profile["career_goal"].lower()
    education = profile["education"].lower()

    recommendations = []

    # Full-Stack Web Developer
    if (
        "html" in skills
        or "css" in skills
        or "javascript" in skills
        or "web" in interests
        or "web development" in career_goal
    ):
        recommendations.append({
            "title": "Full-Stack Web Developer",
            "description": "Build complete web applications including frontend interfaces, backend APIs, and databases.",
            "skills": "HTML, CSS, JavaScript, React, Python, FastAPI, MySQL",
            "next_steps": "Learn React → Build APIs → Connect MySQL → Deploy web applications"
        })

    # Python Developer
    if (
        "python" in skills
        or "python" in interests
        or "python developer" in career_goal
    ):
        recommendations.append({
            "title": "Python Developer",
            "description": "Develop applications, backend systems, APIs, and automation tools using Python.",
            "skills": "Python, OOP, SQL, APIs, FastAPI, Django",
            "next_steps": "Improve Python → Learn APIs → Learn FastAPI/Django → Build projects"
        })

    # AI / Machine Learning Engineer
    if (
        "ai" in skills
        or "ai" in interests
        or "artificial intelligence" in interests
        or "machine learning" in interests
        or "ai engineer" in career_goal
    ):
        recommendations.append({
            "title": "AI / Machine Learning Engineer",
            "description": "Create intelligent systems that learn from data and solve real-world problems.",
            "skills": "Python, NumPy, Pandas, Machine Learning, NLP, TensorFlow",
            "next_steps": "Learn Python → Data Processing → ML Algorithms → Build AI Projects"
        })

    # Software Engineer
    if (
        "software" in education
        or "software engineer" in career_goal
        or "software development" in interests
    ):
        recommendations.append({
            "title": "Software Engineer",
            "description": "Design, develop, test, and maintain software applications and systems.",
            "skills": "Programming, OOP, DSA, Databases, Git, Software Design",
            "next_steps": "Strengthen programming → DSA → Build projects → Learn software architecture"
        })

    # Default recommendation
    if not recommendations:
        recommendations.append({
            "title": "Software Developer",
            "description": "Develop software applications based on user requirements and business needs.",
            "skills": "Programming, Git, Databases, APIs, Problem Solving",
            "next_steps": "Choose a programming language → Build projects → Learn databases → Build a portfolio"
        })

    return {
        "message": "Career recommendations generated successfully!",
        "profile": profile,
        "recommended_careers": recommendations
    }
    # Web Development
    if (
        "html" in skills
        or "css" in skills
        or "javascript" in skills
        or "web" in interests
        or "web development" in career_goal
    ):
        recommendations.append("Full-Stack Web Developer")

    # Python
    if (
        "python" in skills
        or "python" in interests
        or "python developer" in career_goal
    ):
        recommendations.append("Python Developer")

    # AI / Machine Learning
    if (
        "ai" in skills
        or "ai" in interests
        or "artificial intelligence" in interests
        or "machine learning" in interests
        or "ai engineer" in career_goal
    ):
        recommendations.append("AI / Machine Learning Engineer")

    # Software Engineering
    if (
        "software" in profile["education"].lower()
        or "software engineer" in career_goal
        or "software development" in interests
    ):
        recommendations.append("Software Engineer")

    # Default recommendation
    if not recommendations:
        recommendations.append("Software Developer")

    return {
        "message": "Career recommendations generated successfully!",
        "profile": profile,
        "recommended_careers": recommendations
    }
# SKILLS GAP ANALYSIS
@app.get("/skills-gap/{user_id}")
def skills_gap(user_id: int):
    connection = mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )

    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT skills, career_goal
        FROM career_profiles
        WHERE user_id = %s
    """

    cursor.execute(query, (user_id,))
    profile = cursor.fetchone()

    cursor.close()
    connection.close()

    if not profile:
        return {"message": "Career profile not found!"}

    user_skills = (profile["skills"] or "").lower()
    career_goal = (profile["career_goal"] or "").lower()

    required_skills = []

    if "python" in career_goal:
        required_skills = [
            "Python",
            "OOP",
            "SQL",
            "APIs",
            "FastAPI"
        ]

    elif (
        "ai" in career_goal
        or "artificial intelligence" in career_goal
    ):
        required_skills = [
            "Python",
            "NumPy",
            "Pandas",
            "Machine Learning",
            "NLP"
        ]

    elif (
        "web" in career_goal
        or "full stack" in career_goal
    ):
        required_skills = [
            "HTML",
            "CSS",
            "JavaScript",
            "React",
            "Python",
            "SQL"
        ]

    else:
        required_skills = [
            "Programming",
            "OOP",
            "DSA",
            "SQL",
            "Git"
        ]

    matched_skills = []
    missing_skills = []

    for skill in required_skills:

        if skill.lower() in user_skills:
            matched_skills.append(skill)

        else:
            missing_skills.append(skill)

    return {
        "message": "Skills gap analysis generated successfully!",
        "career_goal": profile["career_goal"],
        "required_skills": required_skills,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills
    }