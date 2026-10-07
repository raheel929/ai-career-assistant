from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
import mysql.connector
from mysql.connector import IntegrityError
from dotenv import load_dotenv
import os
from pwdlib import PasswordHash
load_dotenv()
password_hash = PasswordHash.recommended()
class RegisterRequest(BaseModel):
    name: str
    email: str
    password: str


class LoginRequest(BaseModel):
    email: str
    password: str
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
def register_user(data: RegisterRequest):
    connection = mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )

    cursor = connection.cursor()

    hashed_password = password_hash.hash(data.password)

    query = """
        INSERT INTO users (name, email, password)
        VALUES (%s, %s, %s)
    """

    try:
        cursor.execute(
            query,
            (data.name, data.email, hashed_password)
        )

        connection.commit()

        return {
            "message": "User registered successfully!"
        }

    except IntegrityError:
        connection.rollback()

        return {
            "message": "Email already registered!"
        }

    finally:
        cursor.close()
        connection.close()
@app.post("/login")
def login_user(data: LoginRequest):
    connection = mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )

    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT id, name, email, password
        FROM users
        WHERE email = %s
    """

    cursor.execute(query, (data.email,))
    user = cursor.fetchone()

    cursor.close()
    connection.close()

    if not user:
        return {
            "message": "Invalid email or password!"
        }

    stored_password = user["password"]

    # Check hashed password
    if password_hash.verify(data.password, stored_password):

        return {
            "message": "Login successful!",
            "user": {
                "id": user["id"],
                "name": user["name"],
                "email": user["email"]
            }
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
# CAREER LEARNING ROADMAP

@app.get("/learning-roadmap/{user_id}")
def learning_roadmap(user_id: int):

    connection = mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )

    cursor = connection.cursor(dictionary=True)

    # Get user's career goal
    query = """
        SELECT career_goal
        FROM career_profiles
        WHERE user_id = %s
    """

    cursor.execute(query, (user_id,))
    profile = cursor.fetchone()

    cursor.close()

    if not profile:
        connection.close()
        return {"message": "Career profile not found!"}

    career_goal = (profile["career_goal"] or "").lower()

    roadmap = []

    # PYTHON ROADMAP
    if "python" in career_goal:

        roadmap = [
            {
                "step": 1,
                "title": "Learn Python",
                "description": "Strengthen Python fundamentals, functions, modules and error handling.",
                "duration": "2 weeks",
                "difficulty": "Beginner",
                "project": "Build a Python Calculator",
                "status": "Not Started"
            },
            {
                "step": 2,
                "title": "Learn OOP",
                "description": "Understand classes, objects, inheritance and encapsulation.",
                "duration": "2 weeks",
                "difficulty": "Intermediate",
                "project": "Build a Student Management System",
                "status": "Not Started"
            },
            {
                "step": 3,
                "title": "Learn SQL",
                "description": "Learn databases, queries, joins and CRUD operations.",
                "duration": "2 weeks",
                "difficulty": "Intermediate",
                "project": "Build a Student Database",
                "status": "Not Started"
            },
            {
                "step": 4,
                "title": "Learn APIs",
                "description": "Understand REST APIs, HTTP methods and JSON.",
                "duration": "1 week",
                "difficulty": "Intermediate",
                "project": "Build a Simple REST API",
                "status": "Not Started"
            },
            {
                "step": 5,
                "title": "Learn FastAPI",
                "description": "Build backend APIs using FastAPI and connect them with databases.",
                "duration": "3 weeks",
                "difficulty": "Intermediate",
                "project": "Build a Career Assistant API",
                "status": "Not Started"
            },
            {
                "step": 6,
                "title": "Build Projects",
                "description": "Create real-world Python projects and add them to your portfolio.",
                "duration": "3 weeks",
                "difficulty": "Advanced",
                "project": "Build a Complete Python Web Application",
                "status": "Not Started"
            }
        ]

    # AI ROADMAP
    elif "ai" in career_goal or "artificial intelligence" in career_goal:

        roadmap = [
            {
                "step": 1,
                "title": "Learn Python",
                "description": "Build strong Python programming fundamentals.",
                "duration": "3 weeks",
                "difficulty": "Beginner",
                "project": "Build a Python Data Processing App",
                "status": "Not Started"
            },
            {
                "step": 2,
                "title": "Learn NumPy and Pandas",
                "description": "Learn data processing and manipulation.",
                "duration": "2 weeks",
                "difficulty": "Intermediate",
                "project": "Analyze a Real Dataset",
                "status": "Not Started"
            },
            {
                "step": 3,
                "title": "Learn Machine Learning",
                "description": "Understand supervised and unsupervised learning algorithms.",
                "duration": "4 weeks",
                "difficulty": "Intermediate",
                "project": "Build a Student Performance Predictor",
                "status": "Not Started"
            },
            {
                "step": 4,
                "title": "Learn NLP",
                "description": "Learn how computers process and understand human language.",
                "duration": "3 weeks",
                "difficulty": "Advanced",
                "project": "Build a Simple NLP Chatbot",
                "status": "Not Started"
            },
            {
                "step": 5,
                "title": "Build AI Projects",
                "description": "Create practical AI applications using real datasets.",
                "duration": "4 weeks",
                "difficulty": "Advanced",
                "project": "Build an AI Career Assistant",
                "status": "Not Started"
            }
        ]

    # WEB / FULL STACK ROADMAP
    elif "web" in career_goal or "full stack" in career_goal:

        roadmap = [
            {
                "step": 1,
                "title": "Learn HTML & CSS",
                "description": "Build and style web pages.",
                "duration": "2 weeks",
                "difficulty": "Beginner",
                "project": "Build a Personal Portfolio",
                "status": "Not Started"
            },
            {
                "step": 2,
                "title": "Learn JavaScript",
                "description": "Add logic and interactivity to websites.",
                "duration": "3 weeks",
                "difficulty": "Intermediate",
                "project": "Build an Interactive To-Do App",
                "status": "Not Started"
            },
            {
                "step": 3,
                "title": "Learn React",
                "description": "Build modern frontend applications.",
                "duration": "3 weeks",
                "difficulty": "Intermediate",
                "project": "Build a React Dashboard",
                "status": "Not Started"
            },
            {
                "step": 4,
                "title": "Learn Backend APIs",
                "description": "Understand servers, APIs and backend development.",
                "duration": "3 weeks",
                "difficulty": "Intermediate",
                "project": "Build a REST API",
                "status": "Not Started"
            },
            {
                "step": 5,
                "title": "Learn SQL",
                "description": "Store and manage application data using databases.",
                "duration": "2 weeks",
                "difficulty": "Intermediate",
                "project": "Build a Web App Database",
                "status": "Not Started"
            },
            {
                "step": 6,
                "title": "Build Full-Stack Projects",
                "description": "Connect frontend, backend and database into complete applications.",
                "duration": "4 weeks",
                "difficulty": "Advanced",
                "project": "Build a Complete Full-Stack Application",
                "status": "Not Started"
            }
        ]

    # GENERAL ROADMAP
    else:

        roadmap = [
            {
                "step": 1,
                "title": "Strengthen Programming",
                "description": "Choose a programming language and improve your fundamentals.",
                "duration": "3 weeks",
                "difficulty": "Beginner",
                "project": "Build a Basic Programming Project",
                "status": "Not Started"
            },
            {
                "step": 2,
                "title": "Learn OOP",
                "description": "Understand classes, objects, inheritance and encapsulation.",
                "duration": "2 weeks",
                "difficulty": "Intermediate",
                "project": "Build a Student Management System",
                "status": "Not Started"
            },
            {
                "step": 3,
                "title": "Learn DSA",
                "description": "Practice data structures and algorithms.",
                "duration": "4 weeks",
                "difficulty": "Intermediate",
                "project": "Build a Data Structures Practice Project",
                "status": "Not Started"
            },
            {
                "step": 4,
                "title": "Learn SQL",
                "description": "Understand databases and SQL queries.",
                "duration": "2 weeks",
                "difficulty": "Intermediate",
                "project": "Build a Database Application",
                "status": "Not Started"
            },
            {
                "step": 5,
                "title": "Learn Git",
                "description": "Learn version control and manage your projects.",
                "duration": "1 week",
                "difficulty": "Beginner",
                "project": "Upload a Project to GitHub",
                "status": "Not Started"
            },
            {
                "step": 6,
                "title": "Build Projects",
                "description": "Create projects to demonstrate your programming skills.",
                "duration": "4 weeks",
                "difficulty": "Advanced",
                "project": "Build a Complete Software Project",
                "status": "Not Started"
            }
        ]

    # LOAD SAVED ROADMAP PROGRESS
    progress_cursor = connection.cursor(dictionary=True)

    progress_query = """
        SELECT step, status
        FROM roadmap_progress
        WHERE user_id = %s
    """

    progress_cursor.execute(progress_query, (user_id,))
    saved_progress = progress_cursor.fetchall()

    progress_cursor.close()
    connection.close()

    # APPLY SAVED STATUS
    progress_map = {
        item["step"]: item["status"]
        for item in saved_progress
    }

    for item in roadmap:
        if item["step"] in progress_map:
            item["status"] = progress_map[item["step"]]

    return {
        "message": "Learning roadmap generated successfully!",
        "career_goal": profile["career_goal"],
        "roadmap": roadmap
    }


# UPDATE ROADMAP PROGRESS

@app.put("/roadmap-progress/{user_id}/{step}")
def update_roadmap_progress(user_id: int, step: int, status: str):

    connection = mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )

    cursor = connection.cursor()

    query = """
        INSERT INTO roadmap_progress (user_id, step, status)
        VALUES (%s, %s, %s)
        ON DUPLICATE KEY UPDATE status = %s
    """

    cursor.execute(
        query,
        (user_id, step, status, status)
    )

    connection.commit()

    cursor.close()
    connection.close()

    return {
        "message": "Roadmap progress updated successfully!",
        "step": step,
        "status": status
    }
@app.put("/roadmap-progress/{user_id}/{step}")
def update_roadmap_progress(user_id: int, step: int, status: str):
    connection = mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )

    cursor = connection.cursor()

    query = """
        INSERT INTO roadmap_progress (user_id, step, status)
        VALUES (%s, %s, %s)
        ON DUPLICATE KEY UPDATE status = %s
    """

    cursor.execute(
        query,
        (user_id, step, status, status)
    )

    connection.commit()

    cursor.close()
    connection.close()

    return {
        "message": "Roadmap progress updated successfully!",
        "step": step,
        "status": status
    }
# JOB AND INTERNSHIP RECOMMENDATIONS
@app.get("/job-recommendations/{user_id}")
def job_recommendations(user_id: int):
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
        return {"message": "Career profile not found!"}

    career_goal = (profile["career_goal"] or "").lower()
    user_skills = (profile["skills"] or "").lower()

    jobs = []

    # Python jobs
    if "python" in career_goal:
        jobs = [
            {
                "title": "Python Developer Intern",
                "type": "Internship",
                "skills": ["Python", "OOP", "SQL", "APIs"],
                "description": "Work on Python applications, backend systems and APIs."
            },
            {
                "title": "Backend Developer Intern",
                "type": "Internship",
                "skills": ["Python", "FastAPI", "SQL", "Git"],
                "description": "Build backend services and connect applications with databases."
            },
            {
                "title": "Junior Python Developer",
                "type": "Job",
                "skills": ["Python", "SQL", "APIs", "Git"],
                "description": "Develop and maintain Python-based software applications."
            }
        ]

    # AI jobs
    elif "ai" in career_goal or "artificial intelligence" in career_goal:
        jobs = [
            {
                "title": "AI Intern",
                "type": "Internship",
                "skills": ["Python", "Machine Learning", "NumPy", "Pandas"],
                "description": "Assist with AI and machine learning projects."
            },
            {
                "title": "Machine Learning Intern",
                "type": "Internship",
                "skills": ["Python", "Machine Learning", "Data Analysis"],
                "description": "Work with datasets and machine learning models."
            },
            {
                "title": "Junior AI Developer",
                "type": "Job",
                "skills": ["Python", "Machine Learning", "NLP"],
                "description": "Develop practical AI applications and intelligent software."
            }
        ]

    # Web development jobs
    elif "web" in career_goal or "full stack" in career_goal:
        jobs = [
            {
                "title": "Web Developer Intern",
                "type": "Internship",
                "skills": ["HTML", "CSS", "JavaScript"],
                "description": "Build and maintain responsive websites."
            },
            {
                "title": "Frontend Developer Intern",
                "type": "Internship",
                "skills": ["HTML", "CSS", "JavaScript", "React"],
                "description": "Develop modern and interactive frontend applications."
            },
            {
                "title": "Full Stack Developer Intern",
                "type": "Internship",
                "skills": ["React", "Python", "SQL", "APIs"],
                "description": "Work on both frontend and backend parts of web applications."
            }
        ]

    # General software jobs
    else:
        jobs = [
            {
                "title": "Software Developer Intern",
                "type": "Internship",
                "skills": ["Programming", "OOP", "SQL", "Git"],
                "description": "Gain practical experience developing software applications."
            },
            {
                "title": "Software Engineering Intern",
                "type": "Internship",
                "skills": ["Programming", "DSA", "Git", "SQL"],
                "description": "Work with a development team on real software projects."
            },
            {
                "title": "Junior Software Developer",
                "type": "Job",
                "skills": ["Programming", "OOP", "DSA", "SQL"],
                "description": "Develop software applications and solve programming problems."
            }
        ]

    # Calculate match percentage
    for job in jobs:

        matched_skills = []
        missing_skills = []

        for skill in job["skills"]:

            if skill.lower() in user_skills:
                matched_skills.append(skill)
            else:
                missing_skills.append(skill)

        total_skills = len(job["skills"])

        match_percentage = round(
            (len(matched_skills) / total_skills) * 100
        )

        job["required_skills"] = ", ".join(job["skills"])
        job["matched_skills"] = matched_skills
        job["missing_skills"] = missing_skills
        job["match_percentage"] = match_percentage

        del job["skills"]

    # Highest matching jobs first
    jobs.sort(
        key=lambda job: job["match_percentage"],
        reverse=True
    )

    return {
        "message": "Personalized job recommendations generated successfully!",
        "career_goal": profile["career_goal"],
        "jobs": jobs
    }