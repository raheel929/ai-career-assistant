from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from mysql.connector import IntegrityError
from pwdlib import PasswordHash
import mysql.connector
from dotenv import load_dotenv
from openai import OpenAI
load_dotenv()
client = OpenAI()
import os

print("OpenAI API key loaded:", bool(os.getenv("OPENAI_API_KEY")))

load_dotenv()

password_hash = PasswordHash.recommended()

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# =========================
# REQUEST MODELS
# =========================

class RegisterRequest(BaseModel):
    name: str
    email: str
    password: str


class LoginRequest(BaseModel):
    email: str
    password: str


# =========================
# DATABASE CONNECTION
# =========================

def get_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )


# =========================
# HOME
# =========================

@app.get("/")
def home():
    return {
        "message": "AI Career Assistant API is running!"
    }


# =========================
# DATABASE TEST
# =========================

@app.get("/database-test")
def database_test():
    connection = get_connection()

    try:
        return {
            "message": "MySQL database connected successfully!"
        }
    finally:
        connection.close()


# =========================
# REGISTER
# =========================

@app.post("/register")
def register_user(data: RegisterRequest):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        hashed_password = password_hash.hash(data.password)

        query = """
            INSERT INTO users (name, email, password)
            VALUES (%s, %s, %s)
        """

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


# =========================
# LOGIN
# =========================
@app.post("/login")
def login_user(data: LoginRequest):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        query = """
            SELECT id, name, email, password
            FROM users
            WHERE email = %s
        """

        cursor.execute(query, (data.email,))
        user = cursor.fetchone()

        if not user:
            return {
                "message": "Invalid email or password!"
            }

        stored_password = user["password"]
        password_is_valid = False

        # First, try verifying a secure password hash.
        try:
            password_is_valid = password_hash.verify(
                data.password,
                stored_password
            )
        except Exception:
            password_is_valid = False

        # Support legacy plain-text passwords temporarily.
        # Hash them immediately after a successful login.
        if (
            not password_is_valid
            and stored_password == data.password
            and not stored_password.startswith("$")
        ):
            password_is_valid = True

            new_password_hash = password_hash.hash(data.password)

            cursor.execute(
                "UPDATE users SET password = %s WHERE id = %s",
                (new_password_hash, user["id"])
            )
            connection.commit()

        if password_is_valid:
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

    finally:
        cursor.close()
        connection.close()

# =========================
# CREATE CAREER PROFILE
# =========================

@app.post("/create-profile")
def create_profile(
    user_id: int,
    education: str,
    skills: str,
    interests: str,
    career_goal: str
):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        query = """
            INSERT INTO career_profiles
            (user_id, education, skills, interests, career_goal)
            VALUES (%s, %s, %s, %s, %s)
        """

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


# =========================
# GET PROFILE
# =========================

@app.get("/profile/{user_id}")
def get_profile(user_id: int):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        query = """
            SELECT user_id, education, skills, interests, career_goal
            FROM career_profiles
            WHERE user_id = %s
        """

        cursor.execute(query, (user_id,))
        profile = cursor.fetchone()

        if profile:
            return profile

        return {
            "message": "Profile not found!"
        }

    finally:
        cursor.close()
        connection.close()


# =========================
# UPDATE PROFILE
# =========================

@app.put("/profile/{user_id}")
def update_profile(
    user_id: int,
    education: str,
    skills: str,
    interests: str,
    career_goal: str
):
    connection = get_connection()
    cursor = connection.cursor()

    try:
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

        check_cursor = connection.cursor()
        check_cursor.execute(
            "SELECT user_id FROM career_profiles WHERE user_id = %s",
            (user_id,)
        )
        profile_exists = check_cursor.fetchone()
        check_cursor.close()

        if not profile_exists:
            return {
                "message": "Profile not found!"
            }

        return {
            "message": "Career profile updated successfully!"
        }

    finally:
        cursor.close()
        connection.close()


# =========================
# DELETE PROFILE
# =========================

@app.delete("/profile/{user_id}")
def delete_profile(user_id: int):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            "DELETE FROM career_profiles WHERE user_id = %s",
            (user_id,)
        )

        connection.commit()

        if cursor.rowcount == 0:
            return {
                "message": "Profile not found!"
            }

        return {
            "message": "Career profile deleted successfully!"
        }

    finally:
        cursor.close()
        connection.close()


# =========================
# CAREER RECOMMENDATIONS
# =========================

@app.get("/career-recommendation/{user_id}")
def career_recommendation(user_id: int):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT education, skills, interests, career_goal
            FROM career_profiles
            WHERE user_id = %s
            """,
            (user_id,)
        )

        profile = cursor.fetchone()

    finally:
        cursor.close()
        connection.close()

    if not profile:
        return {
            "message": "Career profile not found!"
        }

    skills = (profile["skills"] or "").lower()
    interests = (profile["interests"] or "").lower()
    career_goal = (profile["career_goal"] or "").lower()
    education = (profile["education"] or "").lower()

    recommendations = []

    if (
        "html" in skills
        or "css" in skills
        or "javascript" in skills
        or "web" in interests
        or "web developer" in career_goal
        or "full stack" in career_goal
    ):
        recommendations.append({
            "title": "Full-Stack Web Developer",
            "description": (
                "Build complete web applications with frontend, "
                "backend APIs, and databases."
            ),
            "skills": (
                "HTML, CSS, JavaScript, React, Python, FastAPI, MySQL"
            ),
            "next_steps": (
                "Learn React → Build APIs → Connect MySQL → "
                "Deploy web applications"
            )
        })

    if (
        "python" in skills
        or "python" in interests
        or "python" in career_goal
    ):
        recommendations.append({
            "title": "Python Developer",
            "description": (
                "Develop applications, backend systems, APIs, "
                "and automation tools using Python."
            ),
            "skills": "Python, OOP, SQL, APIs, FastAPI, Django",
            "next_steps": (
                "Improve Python → Learn APIs → Learn FastAPI/Django "
                "→ Build projects"
            )
        })

    if (
        "ai" in skills
        or "ai" in interests
        or "artificial intelligence" in interests
        or "machine learning" in interests
        or "ai engineer" in career_goal
    ):
        recommendations.append({
            "title": "AI / Machine Learning Engineer",
            "description": (
                "Create intelligent systems that learn from data."
            ),
            "skills": (
                "Python, NumPy, Pandas, Machine Learning, NLP, TensorFlow"
            ),
            "next_steps": (
                "Learn Python → Data Processing → ML Algorithms "
                "→ Build AI Projects"
            )
        })

    if (
        "software" in education
        or "software engineer" in career_goal
        or "software development" in interests
    ):
        recommendations.append({
            "title": "Software Engineer",
            "description": (
                "Design, develop, test, and maintain software applications."
            ),
            "skills": (
                "Programming, OOP, DSA, Databases, Git, Software Design"
            ),
            "next_steps": (
                "Strengthen programming → DSA → Build projects "
                "→ Learn software architecture"
            )
        })

    if not recommendations:
        recommendations.append({
            "title": "Software Developer",
            "description": (
                "Develop software applications based on user requirements."
            ),
            "skills": "Programming, Git, Databases, APIs, Problem Solving",
            "next_steps": (
                "Choose a programming language → Build projects "
                "→ Learn databases → Build a portfolio"
            )
        })

    return {
        "message": "Career recommendations generated successfully!",
        "profile": profile,
        "recommended_careers": recommendations
    }


# =========================
# SKILLS GAP ANALYSIS
# =========================

@app.get("/skills-gap/{user_id}")
def skills_gap(user_id: int):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT skills, career_goal
            FROM career_profiles
            WHERE user_id = %s
            """,
            (user_id,)
        )

        profile = cursor.fetchone()

    finally:
        cursor.close()
        connection.close()

    if not profile:
        return {
            "message": "Career profile not found!"
        }

    user_skills = (profile["skills"] or "").lower()
    career_goal = (profile["career_goal"] or "").lower()

    if "python" in career_goal:
        required_skills = [
            "Python", "OOP", "SQL", "APIs", "FastAPI"
        ]

    elif "ai" in career_goal or "artificial intelligence" in career_goal:
        required_skills = [
            "Python", "NumPy", "Pandas", "Machine Learning", "NLP"
        ]

    elif (
        "web" in career_goal
        or "full stack" in career_goal
    ):
        required_skills = [
            "HTML", "CSS", "JavaScript", "React", "Python", "SQL"
        ]

    else:
        required_skills = [
            "Programming", "OOP", "DSA", "SQL", "Git"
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


# =========================
# LEARNING ROADMAP
# =========================

@app.get("/learning-roadmap/{user_id}")
def learning_roadmap(user_id: int):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT career_goal
            FROM career_profiles
            WHERE user_id = %s
            """,
            (user_id,)
        )

        profile = cursor.fetchone()

        if not profile:
            return {
                "message": "Career profile not found!"
            }

        cursor.execute(
            """
            SELECT step, status
            FROM roadmap_progress
            WHERE user_id = %s
            """,
            (user_id,)
        )

        saved_progress = cursor.fetchall()

    finally:
        cursor.close()
        connection.close()

    career_goal = (profile["career_goal"] or "").lower()

    # Python roadmap
    if "python" in career_goal:
        titles = [
            (
                "Learn Python",
                "Strengthen Python fundamentals, functions, modules, and errors.",
                "2 weeks", "Beginner", "Build a Python Calculator"
            ),
            (
                "Learn OOP",
                "Understand classes, objects, inheritance, and encapsulation.",
                "2 weeks", "Intermediate", "Build a Student Management System"
            ),
            (
                "Learn SQL",
                "Learn databases, queries, joins, and CRUD operations.",
                "2 weeks", "Intermediate", "Build a Student Database"
            ),
            (
                "Learn APIs",
                "Understand REST APIs, HTTP methods, and JSON.",
                "1 week", "Intermediate", "Build a Simple REST API"
            ),
            (
                "Learn FastAPI",
                "Build backend APIs and connect them to databases.",
                "3 weeks", "Intermediate", "Build a Career Assistant API"
            ),
            (
                "Build Projects",
                "Create real-world Python projects for your portfolio.",
                "3 weeks", "Advanced", "Build a Python Web Application"
            )
        ]

    # AI roadmap
    elif "ai" in career_goal or "artificial intelligence" in career_goal:
        titles = [
            (
                "Learn Python",
                "Build strong Python programming fundamentals.",
                "3 weeks", "Beginner", "Build a Python Data Processing App"
            ),
            (
                "Learn NumPy and Pandas",
                "Learn data processing and manipulation.",
                "2 weeks", "Intermediate", "Analyze a Real Dataset"
            ),
            (
                "Learn Machine Learning",
                "Understand supervised and unsupervised learning.",
                "4 weeks", "Intermediate", "Build a Student Performance Predictor"
            ),
            (
                "Learn NLP",
                "Learn how computers process human language.",
                "3 weeks", "Advanced", "Build a Simple NLP Chatbot"
            ),
            (
                "Build AI Projects",
                "Create practical AI applications using real datasets.",
                "4 weeks", "Advanced", "Build an AI Career Assistant"
            )
        ]

    # Web / full-stack roadmap
    elif "web" in career_goal or "full stack" in career_goal:
        titles = [
            (
                "Learn HTML & CSS",
                "Build and style web pages.",
                "2 weeks", "Beginner", "Build a Personal Portfolio"
            ),
            (
                "Learn JavaScript",
                "Add logic and interactivity to websites.",
                "3 weeks", "Intermediate", "Build an Interactive To-Do App"
            ),
            (
                "Learn React",
                "Build modern frontend applications.",
                "3 weeks", "Intermediate", "Build a React Dashboard"
            ),
            (
                "Learn Backend APIs",
                "Understand servers, APIs, and backend development.",
                "3 weeks", "Intermediate", "Build a REST API"
            ),
            (
                "Learn SQL",
                "Store and manage application data.",
                "2 weeks", "Intermediate", "Build a Web App Database"
            ),
            (
                "Build Full-Stack Projects",
                "Connect frontend, backend, and database.",
                "4 weeks", "Advanced", "Build a Complete Full-Stack Application"
            )
        ]

    # General software roadmap
    else:
        titles = [
            (
                "Strengthen Programming",
                "Choose a language and improve your fundamentals.",
                "3 weeks", "Beginner", "Build a Basic Programming Project"
            ),
            (
                "Learn OOP",
                "Understand classes, objects, inheritance, and encapsulation.",
                "2 weeks", "Intermediate", "Build a Student Management System"
            ),
            (
                "Learn DSA",
                "Practise data structures and algorithms.",
                "4 weeks", "Intermediate", "Build a DSA Practice Project"
            ),
            (
                "Learn SQL",
                "Understand databases and SQL queries.",
                "2 weeks", "Intermediate", "Build a Database Application"
            ),
            (
                "Learn Git",
                "Learn version control and manage your projects.",
                "1 week", "Beginner", "Upload a Project to GitHub"
            ),
            (
                "Build Projects",
                "Create projects that demonstrate your skills.",
                "4 weeks", "Advanced", "Build a Complete Software Project"
            )
        ]

    progress_map = {
        item["step"]: item["status"]
        for item in saved_progress
    }

    roadmap = []

    for index, item in enumerate(titles, start=1):
        title, description, duration, difficulty, project = item

        roadmap.append({
            "step": index,
            "title": title,
            "description": description,
            "duration": duration,
            "difficulty": difficulty,
            "project": project,
            "status": progress_map.get(index, "Not Started")
        })

    return {
        "message": "Learning roadmap generated successfully!",
        "career_goal": profile["career_goal"],
        "roadmap": roadmap
    }


# =========================
# UPDATE ROADMAP PROGRESS
# Only one definition
# =========================

@app.put("/roadmap-progress/{user_id}/{step}")
def update_roadmap_progress(
    user_id: int,
    step: int,
    status: str
):
    allowed_statuses = [
        "Not Started",
        "In Progress",
        "Completed"
    ]

    if status not in allowed_statuses:
        return {
            "message": "Invalid status!"
        }

    connection = get_connection()
    cursor = connection.cursor()

    try:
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

        return {
            "message": "Roadmap progress updated successfully!",
            "step": step,
            "status": status
        }

    finally:
        cursor.close()
        connection.close()


# =========================
# JOB AND INTERNSHIP RECOMMENDATIONS
# =========================

@app.get("/job-recommendations/{user_id}")
def job_recommendations(user_id: int):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT education, skills, interests, career_goal
            FROM career_profiles
            WHERE user_id = %s
            """,
            (user_id,)
        )

        profile = cursor.fetchone()

    finally:
        cursor.close()
        connection.close()

    if not profile:
        return {
            "message": "Career profile not found!"
        }

    career_goal = (profile["career_goal"] or "").lower()
    user_skills = (profile["skills"] or "").lower()

    if "python" in career_goal:
        jobs = [
            {
                "title": "Python Developer Intern",
                "type": "Internship",
                "skills": ["Python", "OOP", "SQL", "APIs"],
                "description": "Work on Python applications, backend systems, and APIs."
            },
            {
                "title": "Backend Developer Intern",
                "type": "Internship",
                "skills": ["Python", "FastAPI", "SQL", "Git"],
                "description": "Build backend services and database integrations."
            },
            {
                "title": "Junior Python Developer",
                "type": "Job",
                "skills": ["Python", "SQL", "APIs", "Git"],
                "description": "Develop and maintain Python applications."
            }
        ]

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
                "description": "Develop practical AI applications."
            }
        ]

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
                "description": "Develop interactive frontend applications."
            },
            {
                "title": "Full Stack Developer Intern",
                "type": "Internship",
                "skills": ["React", "Python", "SQL", "APIs"],
                "description": "Work on frontend and backend applications."
            }
        ]

    else:
        jobs = [
            {
                "title": "Software Developer Intern",
                "type": "Internship",
                "skills": ["Programming", "OOP", "SQL", "Git"],
                "description": "Gain practical software development experience."
            },
            {
                "title": "Software Engineering Intern",
                "type": "Internship",
                "skills": ["Programming", "DSA", "Git", "SQL"],
                "description": "Work on real software projects with a team."
            },
            {
                "title": "Junior Software Developer",
                "type": "Job",
                "skills": ["Programming", "OOP", "DSA", "SQL"],
                "description": "Develop software and solve programming problems."
            }
        ]

    for job in jobs:
        matched_skills = []
        missing_skills = []

        for skill in job["skills"]:
            if skill.lower() in user_skills:
                matched_skills.append(skill)
            else:
                missing_skills.append(skill)

        total_skills = len(job["skills"])

        job["required_skills"] = ", ".join(job["skills"])
        job["matched_skills"] = matched_skills
        job["missing_skills"] = missing_skills
        job["match_percentage"] = round(
            len(matched_skills) / total_skills * 100
        )

        del job["skills"]

    jobs.sort(
        key=lambda item: item["match_percentage"],
        reverse=True
    )

    return {
        "message": "Personalized job recommendations generated successfully!",
        "career_goal": profile["career_goal"],
        "jobs": jobs
    }


# =========================
# DASHBOARD SUMMARY
# =========================

@app.get("/dashboard-summary/{user_id}")
def dashboard_summary(user_id: int):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT education, skills, interests, career_goal
            FROM career_profiles
            WHERE user_id = %s
            """,
            (user_id,)
        )

        profile = cursor.fetchone()

        if not profile:
            return {
                "message": "Career profile not found!"
            }

        profile_fields = [
            profile["education"],
            profile["skills"],
            profile["interests"],
            profile["career_goal"]
        ]

        completed_fields = sum(
            1 for field in profile_fields
            if field and field.strip()
        )

        profile_completion = round(
            completed_fields / 4 * 100
        )

        cursor.execute(
            """
            SELECT COUNT(*) AS total,
                   COALESCE(
                       SUM(status = 'Completed'), 0
                   ) AS completed
            FROM roadmap_progress
            WHERE user_id = %s
            """,
            (user_id,)
        )

        roadmap = cursor.fetchone()

        total_steps = roadmap["total"] or 0
        completed_steps = roadmap["completed"] or 0

        roadmap_progress = (
            round(completed_steps / total_steps * 100)
            if total_steps > 0 else 0
        )

        return {
            "message": "Dashboard summary generated successfully!",
            "career_goal": profile["career_goal"],
            "profile_completion": profile_completion,
            "roadmap_progress": roadmap_progress,
            "recommended_jobs": 3
        }

    finally:
        cursor.close()
        connection.close()


# =========================
# AI CAREER ASSISTANT
# =========================

@app.get("/career-assistant/{user_id}")
def career_assistant(user_id: int, question: str):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT education, skills, interests, career_goal
            FROM career_profiles
            WHERE user_id = %s
            """,
            (user_id,)
        )
        profile = cursor.fetchone()

        cursor.execute(
            """
            SELECT step, status
            FROM roadmap_progress
            WHERE user_id = %s
            ORDER BY step
            """,
            (user_id,)
        )
        roadmap_progress = cursor.fetchall()

    finally:
        cursor.close()
        connection.close()

    if not profile:
        return {
            "message": "Please create your career profile first."
        }

    career_goal = profile["career_goal"] or "Software Developer"
    skills = profile["skills"] or "Not added yet"
    education = profile["education"] or "Not added yet"
    interests = profile["interests"] or "Not added yet"

    # Read the question and detect the career mentioned by the user.
    question_lower = question.lower().strip()
    detected_career = career_goal

    if "ai engineer" in question_lower or "artificial intelligence" in question_lower:
        detected_career = "AI Engineer"
    elif "web developer" in question_lower or "web development" in question_lower:
        detected_career = "Web Developer"
    elif "python developer" in question_lower:
        detected_career = "Python Developer"
    elif "data scientist" in question_lower or "data science" in question_lower:
        detected_career = "Data Scientist"
    elif "devops" in question_lower or "devop" in question_lower:
        detected_career = "DevOps Engineer"

    ai_instructions = f"""
You are an intelligent AI Career Assistant for university students.

Give practical, accurate, beginner-friendly answers.
Answer the user's actual question.
Personalize advice using the profile and roadmap when relevant.
Use numbered steps when useful.
Do not invent qualifications or experience.

USER PROFILE:
Saved career goal: {career_goal}
Career mentioned in the question, if detected: {detected_career}
Education: {education}
Skills: {skills}
Interests: {interests}

SAVED ROADMAP PROGRESS:
{roadmap_progress}
"""

    try:
        response = client.responses.create(
            model="gpt-4.1-mini",
            instructions=ai_instructions,
            input=question
        )

        answer = response.output_text

        if not answer:
            answer = "Sorry, the AI did not return an answer. Please try again."

    except Exception as error:
        print("OpenAI Career Assistant error:", error)

        # Use helpful fallback answers when the AI API is unavailable.
        if "interview" in question_lower:
            answer = (
                f"For your {detected_career} interview, prepare a short "
                "introduction, revise programming fundamentals, practise "
                "technical questions, and explain your projects."
            )

        elif "roadmap" in question_lower or "next step" in question_lower:
            in_progress = [
                item for item in roadmap_progress
                if item["status"] == "In Progress"
            ]
            completed = [
                item for item in roadmap_progress
                if item["status"] == "Completed"
            ]

            if in_progress:
                answer = (
                    f"Your current roadmap step is Step "
                    f"{in_progress[0]['step']}. Focus on completing it first."
                )
            else:
                answer = (
                    f"You have completed {len(completed)} roadmap steps. "
                    f"Continue learning toward your {detected_career} goal."
                )

        elif "skill" in question_lower:
            answer = (
                f"To improve your skills for {detected_career}, start with "
                f"your current skills: {skills}. Strengthen programming "
                "fundamentals, practise coding exercises, learn the tools "
                "used in your chosen field, and build a practical project."
            )

        elif "project" in question_lower:
            answer = (
                f"For {detected_career}, build a practical project that "
                "solves a real problem. Upload it to GitHub, write a README, "
                "and explain the technologies you used."
            )

        elif (
            "internship" in question_lower
            or "job" in question_lower
            or "apply" in question_lower
        ):
            answer = (
                f"For a {detected_career} internship, prepare a focused CV, "
                f"highlight your education ({education}) and skills ({skills}), "
                "organize your GitHub projects, and practise interviews."
            )

        elif (
            "learn" in question_lower
            or "study" in question_lower
            or "improve" in question_lower
        ):
            answer = (
                f"To progress toward {detected_career}, study one topic "
                "at a time, practise regularly, build small projects, "
                f"and review your mistakes. Your current skills are: {skills}."
            )

        elif "career" in question_lower or "goal" in question_lower:
            answer = (
                f"Your saved career goal is {career_goal}. "
                f"You are asking about {detected_career}. Your education is "
                f"{education}, your skills are {skills}, and your interests "
                f"are {interests}. Build relevant skills and practical projects."
            )

        else:
            answer = (
                f"I can help you plan your path toward {detected_career}. "
                "Ask me about skills, projects, interviews, internships, "
                "learning plans, or your roadmap."
            )
    history_connection = get_connection()
    history_cursor = history_connection.cursor()

    try:
        history_cursor.execute(
            """
            INSERT INTO assistant_history (user_id, question, answer)
            VALUES (%s, %s, %s)
            """,
            (user_id, question, answer)
        )

        history_connection.commit()

    finally:
        history_cursor.close()
        history_connection.close()

    return {
        "message": "AI Career Assistant response generated successfully!",
        "question": question,
        "answer": answer
    }

@app.get("/assistant-history/{user_id}")
def get_assistant_history(user_id: int):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT id, question, answer, created_at
            FROM assistant_history
            WHERE user_id = %s
            ORDER BY created_at DESC, id DESC
            """,
            (user_id,)
        )

        history = cursor.fetchall()

        return {
            "message": "Conversation history loaded successfully!",
            "history": history
        }

    finally:
        cursor.close()
        connection.close()

@app.delete("/assistant-history/{user_id}")
def delete_assistant_history(user_id: int):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            "DELETE FROM assistant_history WHERE user_id = %s",
            (user_id,)
        )
        connection.commit()

        return {
            "message": "Conversation history cleared successfully!"
        }

    finally:
        cursor.close()
        connection.close()
