from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from mysql.connector import IntegrityError
from pwdlib import PasswordHash
import mysql.connector
import os
from dotenv import load_dotenv

from google import genai

load_dotenv()

gemini_api_key = os.getenv("GEMINI_API_KEY")

if not gemini_api_key:
    print("Warning: GEMINI_API_KEY was not found in the .env file.")

gemini_client = genai.Client(api_key=gemini_api_key) if gemini_api_key else None

print("Gemini API key loaded:", bool(gemini_api_key))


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


CAREER_OPTIONS = [
    {
        "title": "Full-Stack Web Developer",
        "keywords": [
            "html", "css", "javascript", "react",
            "web", "frontend", "backend", "full stack"
        ],
        "description": "Build complete web applications, from user interfaces to backend APIs and databases.",
        "skills": "HTML, CSS, JavaScript, React, Python, FastAPI, MySQL",
        "next_steps": "Build a React website, connect a FastAPI backend, use MySQL, and deploy the application."
    },
    {
        "title": "Python Developer",
        "keywords": [
            "python", "automation", "backend",
            "api", "fastapi", "django"
        ],
        "description": "Develop applications, APIs, backend systems, and automation tools using Python.",
        "skills": "Python, OOP, SQL, REST APIs, FastAPI or Django, Git",
        "next_steps": "Strengthen Python and OOP, build APIs, connect a database, and complete practical projects."
    },
    {
        "title": "AI / Machine Learning Engineer",
        "keywords": [
            "ai", "artificial intelligence", "machine learning",
            "ml", "nlp", "data science", "deep learning"
        ],
        "description": "Develop intelligent applications using data, machine learning, and AI techniques.",
        "skills": "Python, NumPy, Pandas, statistics, machine learning, NLP",
        "next_steps": "Learn data analysis, study machine learning fundamentals, and build an AI project."
    },
    {
        "title": "Software Engineer",
        "keywords": [
            "software", "programming", "oop",
            "algorithms", "problem solving", "software engineering"
        ],
        "description": "Design, build, test, and maintain reliable software applications.",
        "skills": "Programming, OOP, DSA, databases, Git, software testing",
        "next_steps": "Strengthen programming fundamentals, practise DSA, use Git, and build a complete application."
    },
    {
        "title": "Data Analyst",
        "keywords": [
            "data", "data analysis", "analytics",
            "statistics", "excel", "sql", "visualization"
        ],
        "description": "Analyse data to discover patterns and help organisations make informed decisions.",
        "skills": "SQL, Python, Pandas, Excel, statistics, data visualization",
        "next_steps": "Learn SQL and Excel, practise Python data analysis, and build a data dashboard."
    }
]

def calculate_career_score(profile, career):
    skills = (profile.get("skills") or "").lower()
    interests = (profile.get("interests") or "").lower()
    career_goal = (profile.get("career_goal") or "").lower()
    title = career["title"].lower()

    # Give the selected career goal the strongest influence.
    score = 0

    if career_goal and (
        career_goal in title or title in career_goal
    ):
        score += 60

    # Related terms for better skill matching.
    skill_groups = {
        "python": ["python", "fastapi", "django", "automation"],
        "web": [
            "html", "css", "javascript", "react",
            "web development", "frontend", "backend"
        ],
        "ai": [
            "ai", "artificial intelligence",
            "machine learning", "ml", "nlp", "deep learning"
        ],
        "software": [
            "software engineering", "programming",
            "oop", "algorithms", "problem solving"
        ],
        "data": [
            "data analysis", "data science", "pandas",
            "numpy", "statistics", "sql", "excel"
        ]
    }

    keywords = career.get("keywords", [])

    skill_matches = 0
    interest_matches = 0

    for keyword in keywords:
        if keyword in skills:
            skill_matches += 1

        if keyword in interests:
            interest_matches += 1

    # Recognize broader related terms.
    combined_profile = skills + " " + interests

    for group, terms in skill_groups.items():
        if any(term in combined_profile for term in terms):
            if any(
                keyword in terms or term in keyword
                for keyword in keywords
                for term in terms
            ):
                skill_matches += 1

    score += min(skill_matches * 5, 25)
    score += min(interest_matches * 3, 15)

    return min(score, 100)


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
            "message": "Career profile not found!",
            "recommended_careers": []
        }

    recommendations = []

    for career in CAREER_OPTIONS:
        score = calculate_career_score(profile, career)

        if score > 0:
            recommendations.append({
                "title": career["title"],
                "description": career["description"],
                
"skills": career["skills"],
"next_steps": career["next_steps"],
"matching_skills": [
    skill.strip()
    for skill in (profile.get("skills") or "").split(",")
    if skill.strip().lower() in career["keywords"]
],

"missing_skills": [
    skill.strip()
    for skill in career["skills"].split(",")
    if skill.strip().lower() not in (
        profile.get("skills") or ""
    ).lower()
],

"match_score": score

            })

    recommendations.sort(
        key=lambda career: career["match_score"],
        reverse=True
    )

    if not recommendations:
        recommendations.append({
            "title": "Software Engineer",
            "description": (
                "Develop, test, and maintain software applications."
            ),
            "skills": "Programming, OOP, DSA, Git, databases",
            "next_steps": (
                "Strengthen programming fundamentals and build projects."
            ),
            "match_score": 0
        })

    return {
        "message": "Personalized career recommendations generated successfully!",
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

    # Convert saved profile skills into a normalized set
    user_skill_set = {
        skill.strip().lower()
        for skill in (profile["skills"] or "").split(",")
        if skill.strip()
    }

    # Calculate the skill match for each job
    for job in jobs:
        matched_skills = []
        missing_skills = []

        for skill in job["skills"]:
            normalized_skill = skill.strip().lower()

            if normalized_skill in user_skill_set:
                matched_skills.append(skill)
            else:
                missing_skills.append(skill)

        total_skills = len(job["skills"])

        job["required_skills"] = ", ".join(job["skills"])
        job["matched_skills"] = matched_skills
        job["missing_skills"] = missing_skills
        job["match_percentage"] = (
            round(len(matched_skills) / total_skills * 100)
            if total_skills > 0
            else 0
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
    # 1. Load the student's profile and roadmap progress.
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
            "message": "Please create your career profile first.",
            "answer": "Please create your career profile first."
        }

    career_goal = profile.get("career_goal") or "Software Developer"
    skills = profile.get("skills") or ""
    education = profile.get("education") or "Not added yet"
    interests = profile.get("interests") or "Not added yet"

    question_lower = question.lower().strip()

    # 2. Identify the student's existing skills.
    existing_skills = [
        item.strip()
        for item in skills.replace(";", ",").split(",")
        if item.strip()
    ]

    normalized_skills = {item.lower() for item in existing_skills}

    # 3. Identify the career the student is asking about.
    detected_career = career_goal

    if "ai engineer" in question_lower or "artificial intelligence" in question_lower:
        detected_career = "AI Engineer"
    elif "web developer" in question_lower or "web development" in question_lower:
        detected_career = "Web Developer"
    elif "python developer" in question_lower:
        detected_career = "Python Developer"
    elif "data scientist" in question_lower or "data science" in question_lower:
        detected_career = "Data Scientist"
    elif "devops" in question_lower:
        detected_career = "DevOps Engineer"

    roadmap_summary = "\n".join(
        f"Step {item['step']}: {item['status']}"
        for item in roadmap_progress
    ) or "No roadmap progress recorded yet."

    # 4. Prepare personalized instructions for Gemini.
    ai_instructions = f"""
You are a practical, personalized AI Career Assistant for university students.

Answer the student's actual question directly using simple English.
Give specific, actionable advice instead of generic motivational advice.

STUDENT PROFILE
Education: {education}
Saved career goal: {career_goal}
Career relevant to the question: {detected_career}
Existing skills: {", ".join(existing_skills) if existing_skills else "Not provided"}
Interests: {interests}

ROADMAP PROGRESS
{roadmap_summary}

PERSONALIZATION RULES
1. Respect the student's existing skills. Suggest improvements rather than
   teaching every existing skill from scratch.
2. Distinguish existing skills from skills to learn next.
3. Prioritize skills useful for the stated career.
4. Include practical exercises and projects where relevant.
5. Never invent qualifications or work experience.
6. Do not claim to have checked live job listings.
7. For learning-plan questions, give an ordered plan and a project idea.
8. For specific questions, answer the actual question.
9. Consider the student's education and roadmap progress when relevant.
10. Avoid repeating generic advice in every response.
"""

    # 5. Generate an answer using Gemini.
    try:
        if gemini_client is None:
            raise RuntimeError(
                "GEMINI_API_KEY is missing. Check your backend .env file."
            )

        response = gemini_client.models.generate_content(
            model="gemini-3.8-flash",
            contents=(
                f"{ai_instructions}\n\n"
                f"STUDENT'S QUESTION:\n{question}"
            )
        )

        answer = (response.text or "").strip()

        if not answer:
            answer = (
                "Gemini returned an empty response. "
                "Please try asking your question again."
            )

    except Exception as error:
        print("Gemini Career Assistant error:", repr(error))

        # 6. Provide a fallback answer if Gemini is unavailable.
        if (
            "skill" in question_lower
            or "learn" in question_lower
            or "next" in question_lower
        ):
            if "python" in detected_career.lower():
                next_skills = [
                    (
                        "Python fundamentals",
                        "Practise functions, classes, exceptions, and file handling."
                        if "python" in normalized_skills
                        else "Learn variables, functions, collections, and problem solving."
                    ),
                    (
                        "Git and GitHub",
                        "Practise commits, branches, and uploading a project."
                    ),
                    (
                        "SQL and databases",
                        "Create tables and practise SELECT, INSERT, UPDATE, and JOIN."
                    ),
                    (
                        "APIs and FastAPI",
                        "Build API endpoints and validate request data."
                    ),
                    (
                        "Testing",
                        "Write tests for Python functions and API endpoints."
                    )
                ]

                answer_lines = [
                    f"Your next steps toward becoming a {detected_career}",
                    "",
                    "Based on your saved profile, follow this order:"
                ]

                for index, (topic, detail) in enumerate(
                    next_skills, start=1
                ):
                    answer_lines.append(
                        f"{index}. {topic}: {detail}"
                    )

                answer_lines.extend([
                    "",
                    "Practice project: Build a task manager using "
                    "FastAPI and SQL, with endpoints to create, view, "
                    "update, and delete tasks.",
                    "",
                    "Focus on building working projects rather than "
                    "only watching tutorials."
                ])

                answer = "\n".join(answer_lines)

            else:
                answer = (
                    f"Your next steps toward {detected_career}\n\n"
                    f"1. Review your existing skills: "
                    f"{skills or 'Add your skills to your profile'}.\n"
                    "2. Identify the core skills required for your career.\n"
                    "3. Practise one topic at a time.\n"
                    "4. Build a practical project related to your goal.\n"
                    "5. Upload the project to GitHub and document it.\n\n"
                    "Ask about a particular skill or project for more detail."
                )

        elif "project" in question_lower:
            answer = (
                f"For your {detected_career} goal, build a project "
                "that solves a real problem. Start small, add a database "
                "or API where relevant, test it, and document it on GitHub."
            )

        elif "interview" in question_lower:
            answer = (
                f"For a {detected_career} interview, practise explaining "
                "your projects, revise programming fundamentals, and "
                "prepare examples of how you solved problems."
            )

        elif "internship" in question_lower or "job" in question_lower:
            answer = (
                f"For a {detected_career} opportunity, prepare a focused "
                "CV, include relevant projects, organize your GitHub "
                "profile, and practise explaining your technical skills. "
                "Check reputable job sites for current openings."
            )

        else:
            answer = (
                f"Your saved career goal is {career_goal}. "
                f"Your question is about {detected_career}. "
                "The AI service is currently unavailable. "
                "Please try again later or ask about skills, projects, "
                "or internships."
            )

    # 7. Save the question and answer in assistant history.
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

    # 8. Return the answer to the frontend.
    return {
        "message": "Career Assistant response generated successfully!",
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
