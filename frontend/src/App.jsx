import { useState } from "react";
import "./App.css";

function App() {
  const [page, setPage] = useState("login");

  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");

  const [message, setMessage] = useState("");
  const [loggedIn, setLoggedIn] = useState(false);
  const [user, setUser] = useState(null);

  const [education, setEducation] = useState("");
  const [skills, setSkills] = useState("");
  const [interests, setInterests] = useState("");
  const [careerGoal, setCareerGoal] = useState("");

  const [recommendations, setRecommendations] = useState([]);
  const [skillsGap, setSkillsGap] = useState(null);
  const [jobRecommendations, setJobRecommendations] = useState([]);
  const [learningRoadmap, setLearningRoadmap] = useState([]);
  const roadmapProgress =
  learningRoadmap.length > 0
    ? Math.round(
        (learningRoadmap.filter(
          (item) => item.status === "Completed"
        ).length /
          learningRoadmap.length) *
          100
      )
    : 0;

  // PROFILE COMPLETENESS
  const profileFields = [
    education,
    skills,
    interests,
    careerGoal,
  ];

  const completedFields = profileFields.filter(
    (item) => item.trim() !== ""
  ).length;

  const profileCompletion = Math.round(
    (completedFields / profileFields.length) * 100
  );

  // REGISTER
  const registerUser = async () => {
    try {
      const response = await fetch(
        "http://127.0.0.1:8000/register",
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            name: name,
            email: email,
            password: password,
          }),
        }
      );

      const data = await response.json();
      setMessage(data.message);
    } catch (error) {
      setMessage("Backend connection failed!");
    }
  };

  // LOAD PROFILE
  const loadProfile = async (userId) => {
    try {
      const response = await fetch(
        `http://127.0.0.1:8000/profile/${userId}`
      );

      const data = await response.json();

      if (data.education) {
        setEducation(data.education);
        setSkills(data.skills);
        setInterests(data.interests);
        setCareerGoal(data.career_goal);
      }
    } catch (error) {
      setMessage("Could not load profile!");
    }
  };

  // LOGIN
  const loginUser = async () => {
    try {
      const response = await fetch(
        "http://127.0.0.1:8000/login",
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            email: email,
            password: password,
          }),
        }
      );

      const data = await response.json();

      if (data.user) {
        setUser(data.user);
        setLoggedIn(true);
        setPage("dashboard");
        setMessage("Login successful!");

        await loadProfile(data.user.id);
      } else {
        setMessage(data.message);
      }
    } catch (error) {
      setMessage("Backend connection failed!");
    }
  };

  // CREATE PROFILE
  const createProfile = async () => {
    try {
      const response = await fetch(
        `http://127.0.0.1:8000/create-profile?user_id=${
          user.id
        }&education=${encodeURIComponent(
          education
        )}&skills=${encodeURIComponent(
          skills
        )}&interests=${encodeURIComponent(
          interests
        )}&career_goal=${encodeURIComponent(
          careerGoal
        )}`,
        {
          method: "POST",
        }
      );

      const data = await response.json();
      setMessage(data.message);
    } catch (error) {
      setMessage("Backend connection failed!");
    }
  };

  // UPDATE PROFILE
  const updateProfile = async () => {
    try {
      const response = await fetch(
        `http://127.0.0.1:8000/profile/${user.id}?education=${encodeURIComponent(
          education
        )}&skills=${encodeURIComponent(
          skills
        )}&interests=${encodeURIComponent(
          interests
        )}&career_goal=${encodeURIComponent(
          careerGoal
        )}`,
        {
          method: "PUT",
        }
      );

      const data = await response.json();
      setMessage(data.message);
    } catch (error) {
      setMessage("Backend connection failed!");
    }
  };

  // DELETE PROFILE
  const deleteProfile = async () => {
    try {
      const response = await fetch(
        `http://127.0.0.1:8000/profile/${user.id}`,
        {
          method: "DELETE",
        }
      );

      const data = await response.json();

      setMessage(data.message);

      setRecommendations([]);
      setSkillsGap(null);
      setJobRecommendations([]);
      setLearningRoadmap([]);

      setEducation("");
      setSkills("");
      setInterests("");
      setCareerGoal("");
    } catch (error) {
      setMessage("Backend connection failed!");
    }
  };

  // AI CAREER RECOMMENDATIONS
  const getRecommendations = async () => {
    try {
      const response = await fetch(
        `http://127.0.0.1:8000/career-recommendation/${user.id}`
      );

      const data = await response.json();

      if (response.ok && data.recommended_careers) {
        setRecommendations(data.recommended_careers);

        setMessage(
          "Career recommendations generated successfully!"
        );
      } else {
        setRecommendations([]);
        setMessage(data.message);
      }
    } catch (error) {
      setMessage("Backend connection failed!");
    }
  };

  // SKILLS GAP ANALYSIS
  const getSkillsGap = async () => {
    try {
      const response = await fetch(
        `http://127.0.0.1:8000/skills-gap/${user.id}`
      );

      const data = await response.json();

      if (response.ok && data.missing_skills) {
        setSkillsGap(data);

        setMessage(
          "Skills gap analysis generated successfully!"
        );
      } else {
        setSkillsGap(null);
        setMessage(data.message);
      }
    } catch (error) {
      setMessage("Backend connection failed!");
    }
  };

  // JOB AND INTERNSHIP RECOMMENDATIONS
  const getJobRecommendations = async () => {
    try {
      const response = await fetch(
        `http://127.0.0.1:8000/job-recommendations/${user.id}`
      );

      const data = await response.json();

      if (response.ok && data.jobs) {
        setJobRecommendations(data.jobs);

        setMessage(
          "Personalized job recommendations generated successfully!"
        );
      } else {
        setJobRecommendations([]);
        setMessage(data.message);
      }
    } catch (error) {
      setMessage("Backend connection failed!");
    }
  };

  // LEARNING ROADMAP
  const getLearningRoadmap = async () => {
    try {
      const response = await fetch(
        `http://127.0.0.1:8000/learning-roadmap/${user.id}`
      );

      const data = await response.json();

      if (response.ok && data.roadmap) {
        setLearningRoadmap(data.roadmap);

        setMessage(
          "Learning roadmap generated successfully!"
        );
      } else {
        setLearningRoadmap([]);

        setMessage(
          data.message ||
            "Could not generate learning roadmap."
        );
      }
    } catch (error) {
      setMessage("Backend connection error.");
    }
  };
  // CHANGE ROADMAP STATUS

const changeRoadmapStatus = async (step, newStatus) => {
  try {
    const response = await fetch(
      `http://127.0.0.1:8000/roadmap-progress/${user.id}/${step}?status=${encodeURIComponent(newStatus)}`,
      {
        method: "PUT",
      }
    );

    const data = await response.json();

    if (!response.ok) {
      setMessage(data.detail || "Failed to update roadmap status.");
      return;
    }

    setLearningRoadmap((currentRoadmap) =>
      currentRoadmap.map((item) =>
        item.step === step
          ? { ...item, status: newStatus }
          : item
      )
    );

    setMessage(`Step ${step} status updated to ${newStatus}.`);
  } catch (error) {
    setMessage("Unable to connect to the backend.");
  }
};
  // LOGOUT
  const logout = () => {
    setLoggedIn(false);
    setUser(null);

    setRecommendations([]);
    setSkillsGap(null);
    setJobRecommendations([]);
    setLearningRoadmap([]);

    setMessage("");
    setPage("login");
  };

  // LOGIN PAGE
  if (!loggedIn && page === "login") {
    return (
      <div className="auth-page">
        <div className="auth-card">

          <div className="brand-icon">
            🤖
          </div>

          <h1>
            AI Career Assistant
          </h1>

          <p className="auth-subtitle">
            Discover the right career path for you.
          </p>

          <h2>
            Welcome Back
          </h2>

          <input
            type="email"
            placeholder="Email address"
            value={email}
            onChange={(e) =>
              setEmail(e.target.value)
            }
          />

          <input
            type="password"
            placeholder="Password"
            value={password}
            onChange={(e) =>
              setPassword(e.target.value)
            }
          />

          <button
            className="primary-button"
            onClick={loginUser}
          >
            Login
          </button>

          {message && (
            <p className="message">
              {message}
            </p>
          )}

          <p className="switch-text">
            Don't have an account?
          </p>

          <button
            className="secondary-button"
            onClick={() => {
              setPage("register");
              setMessage("");
            }}
          >
            Create Account
          </button>

        </div>
      </div>
    );
  }

  // REGISTER PAGE
  if (!loggedIn && page === "register") {
    return (
      <div className="auth-page">
        <div className="auth-card">

          <div className="brand-icon">
            🚀
          </div>

          <h1>
            AI Career Assistant
          </h1>

          <p className="auth-subtitle">
            Start building your career journey.
          </p>

          <h2>
            Create Account
          </h2>

          <input
            type="text"
            placeholder="Full name"
            value={name}
            onChange={(e) =>
              setName(e.target.value)
            }
          />

          <input
            type="email"
            placeholder="Email address"
            value={email}
            onChange={(e) =>
              setEmail(e.target.value)
            }
          />

          <input
            type="password"
            placeholder="Password"
            value={password}
            onChange={(e) =>
              setPassword(e.target.value)
            }
          />

          <button
            className="primary-button"
            onClick={registerUser}
          >
            Register
          </button>

          {message && (
            <p className="message">
              {message}
            </p>
          )}

          <p className="switch-text">
            Already have an account?
          </p>

          <button
            className="secondary-button"
            onClick={() => {
              setPage("login");
              setMessage("");
            }}
          >
            Back to Login
          </button>

        </div>
      </div>
    );
  }

  // DASHBOARD
  return (
    <div className="dashboard-page">

      {/* SIDEBAR */}
      <aside className="sidebar">

        <div className="sidebar-brand">

          <div className="small-brand-icon">
            🤖
          </div>

          <div>
            <strong>
              AI Career
            </strong>

            <span>
              Assistant
            </span>
          </div>

        </div>

        <nav>

          <button className="nav-item active">
            🏠 Dashboard
          </button>

          <button
            className="nav-item"
            onClick={() =>
              document
                .getElementById("profile-section")
                ?.scrollIntoView({
                  behavior: "smooth",
                })
            }
          >
            👤 My Profile
          </button>

          <button
            className="nav-item"
            onClick={() =>
              document
                .getElementById(
                  "recommendation-section"
                )
                ?.scrollIntoView({
                  behavior: "smooth",
                })
            }
          >
            🤖 Recommendations
          </button>

          <button
            className="nav-item"
            onClick={() =>
              document
                .getElementById(
                  "skills-gap-section"
                )
                ?.scrollIntoView({
                  behavior: "smooth",
                })
            }
          >
            🎯 Skills Gap
          </button>

          <button
            className="nav-item"
            onClick={() =>
              document
                .getElementById(
                  "job-recommendations-section"
                )
                ?.scrollIntoView({
                  behavior: "smooth",
                })
            }
          >
            💼 Jobs & Internships
          </button>

        </nav>

        <button
          className="logout-button"
          onClick={logout}
        >
          ↪ Logout
        </button>

      </aside>

      {/* MAIN CONTENT */}
      <main className="main-content">

        {/* HEADER */}
        <header className="dashboard-header">

          <div>

            <p className="header-label">
              DASHBOARD
            </p>

            <h1>
              Welcome back, {user.name} 👋
            </h1>

            <p>
              Let's build your career path together.
            </p>

          </div>

          <div className="user-badge">

            <div className="avatar">
              {user.name
                .charAt(0)
                .toUpperCase()}
            </div>

            <div>

              <strong>
                {user.name}
              </strong>

              <span>
                {user.email}
              </span>

            </div>

          </div>

        </header>

        {/* PROFILE COMPLETENESS */}
        <section className="section-card">

          <div className="section-heading">

            <div>

              <span className="section-icon">
                📊
              </span>

              <div>

                <h2>
                  Profile Completeness
                </h2>

                <p>
                  Complete your profile to get
                  better career recommendations.
                </p>

              </div>

            </div>

          </div>

          <div className="profile-progress">

            <div className="progress-info">

              <strong>
                {profileCompletion}%
              </strong>

              <span>
                Complete
              </span>

            </div>

            <div className="progress-bar">

              <div
                className="progress-fill"
                style={{
                  width: `${profileCompletion}%`,
                }}
              ></div>

            </div>

          </div>

        </section>

        {/* PROFILE SECTION */}
        <section
          id="profile-section"
          className="section-card"
        >

          <div className="section-heading">

            <div>

              <span className="section-icon">
                👤
              </span>

              <div>

                <h2>
                  Career Profile
                </h2>

                <p>
                  Tell us about your education,
                  skills and goals.
                </p>

              </div>

            </div>

          </div>

          <div className="profile-grid">

            <div className="input-group">

              <label>
                Education
              </label>

              <input
                type="text"
                placeholder="e.g. BS Software Engineering"
                value={education}
                onChange={(e) =>
                  setEducation(e.target.value)
                }
              />

            </div>

            <div className="input-group">

              <label>
                Skills
              </label>

              <input
                type="text"
                placeholder="e.g. Python, HTML, CSS"
                value={skills}
                onChange={(e) =>
                  setSkills(e.target.value)
                }
              />

            </div>

            <div className="input-group">

              <label>
                Interests
              </label>

              <input
                type="text"
                placeholder="e.g. AI, Web Development"
                value={interests}
                onChange={(e) =>
                  setInterests(e.target.value)
                }
              />

            </div>

            <div className="input-group">

              <label>
                Career Goal
              </label>

              <input
                type="text"
                placeholder="e.g. AI Engineer"
                value={careerGoal}
                onChange={(e) =>
                  setCareerGoal(e.target.value)
                }
              />

            </div>

          </div>

          <div className="action-buttons">

            <button
              className="primary-button"
              onClick={createProfile}
            >
              💾 Save Profile
            </button>

            <button
              className="secondary-button"
              onClick={updateProfile}
            >
              ✏️ Update
            </button>

            <button
              className="danger-button"
              onClick={deleteProfile}
            >
              🗑 Delete
            </button>

          </div>

          {message && (
            <div className="status-message">
              ✓ {message}
            </div>
          )}

        </section>

        {/* AI RECOMMENDATIONS SECTION */}
        <section
          id="recommendation-section"
          className="recommendation-section"
        >

          <div className="recommendation-header">

            <div>

              <p className="header-label">
                AI POWERED
              </p>

              <h2>
                🤖 Career Recommendations
              </h2>

              <p>
                Get personalized career suggestions
                based on your profile.
              </p>

            </div>

            <div className="recommendation-actions">

              <button
                className="ai-button"
                onClick={getRecommendations}
              >
                ✨ Analyze My Career
              </button>

              <button
                className="ai-button"
                onClick={getSkillsGap}
              >
                🎯 Analyze Skills Gap
              </button>

              <button
                className="ai-button"
                onClick={getLearningRoadmap}
              >
                🗺️ Learning Roadmap
              </button>

            </div>

          </div>

          {/* EMPTY RECOMMENDATIONS */}
          {recommendations.length === 0 && (
            <div className="empty-ai">

              <div>
                🧭
              </div>

              <h3>
                Ready to discover your career path?
              </h3>

              <p>
                Complete your profile and click
                <strong>
                  {" "}Analyze My Career{" "}
                </strong>
                to get personalized career
                suggestions.
              </p>

            </div>
          )}

          {/* RECOMMENDATION RESULTS */}
          {recommendations.length > 0 && (
            <div className="recommendation-grid">

              {recommendations.map(
                (career, index) => (

                  <div
                    className="career-card"
                    key={index}
                  >

                    <div className="career-number">
                      {String(index + 1).padStart(
                        2,
                        "0"
                      )}
                    </div>

                    <div className="career-card-content">

                      <span>
                        RECOMMENDED CAREER
                      </span>

                      <h3>
                        {career.title}
                      </h3>

                      <p>
                        {career.description}
                      </p>

                      <div className="career-detail">

                        <strong>
                          🛠️ Required Skills
                        </strong>

                        <p>
                          {career.skills}
                        </p>

                      </div>

                      <div className="career-detail">

                        <strong>
                          📚 What to Learn Next
                        </strong>

                        <p>
                          {career.next_steps}
                        </p>

                      </div>

                    </div>

                    <div className="career-arrow">
                      →
                    </div>

                  </div>

                )
              )}

            </div>
          )}

        </section>

        {/* LEARNING ROADMAP */}
        {learningRoadmap.length > 0 && (
          <section className="roadmap-section">

            <div className="roadmap-header">

              <p className="header-label">
                CAREER DEVELOPMENT
              </p>

              <div className="roadmap-header">
  <h2>🗺️ Learning Roadmap</h2>

  <p>
    Follow these steps to achieve your career goal.
  </p>

  <div className="roadmap-progress">
    <div className="roadmap-progress-top">
      <strong>Roadmap Progress</strong>
      <span>{roadmapProgress}%</span>
    </div>

    <div className="roadmap-progress-bar">
      <div
        className="roadmap-progress-fill"
        style={{ width: `${roadmapProgress}%` }}
      ></div>
    </div>
  </div>
</div>
            </div>

            <div className="roadmap-list">

              {learningRoadmap.map((item) => (

                <div
                  className="roadmap-card"
                  key={item.step}
                >

                  <div className="roadmap-number">
                    {item.step}
                  </div>

                  <div className="roadmap-content">

                    <h3>
                      {item.title}
                    </h3>

                    <p>
                      {item.description}
                    </p>

                    <div className="roadmap-details">

                      <div className="roadmap-detail">
                        <strong>
                          ⏱ Duration:
                        </strong>

                        <span>
                          {item.duration}
                        </span>
                      </div>

                      <div className="roadmap-detail">
                        <strong>
                          📊 Difficulty:
                        </strong>

                        <span>
                          {item.difficulty}
                        </span>
                      </div>

                      <div className="roadmap-detail">
                        <strong>
                          🛠 Project:
                        </strong>

                        <span>
                          {item.project}
                        </span>
                      </div>

                    </div>

                   <div className="roadmap-status">
  <strong>
    📌 Status:
  </strong>

  <select
    value={item.status}
    onChange={(e) =>
      changeRoadmapStatus(
        item.step,
        e.target.value
      )
    }
  >
    <option value="Not Started">
      Not Started
    </option>

    <option value="In Progress">
      In Progress
    </option>

    <option value="Completed">
      Completed
    </option>
  </select>
</div>

                  </div>

                </div>

              ))}

            </div>

          </section>
        )}

        {/* SKILLS GAP SECTION */}
        <section
          id="skills-gap-section"
          className="skills-gap-section"
        >

          <div className="skills-gap-header">

            <div>

              <p className="header-label">
                CAREER ANALYSIS
              </p>

              <h2>
                🎯 Skills Gap Analysis
              </h2>

              <p>
                Compare your current skills with
                the skills required for your career goal.
              </p>

            </div>

          </div>

          {/* SKILLS GAP RESULTS */}
          {skillsGap && (
            <div className="skills-gap-results">

              <div className="skills-gap-career">

                <span>
                  YOUR CAREER GOAL
                </span>

                <h3>
                  {skillsGap.career_goal}
                </h3>

              </div>

              <div className="skills-gap-grid">

                {/* REQUIRED SKILLS */}
                <div className="skills-box">

                  <h4>
                    📋 Required Skills
                  </h4>

                  <div className="skill-list">

                    {skillsGap.required_skills.map(
                      (skill, index) => (

                        <span
                          className="skill-tag"
                          key={index}
                        >
                          {skill}
                        </span>

                      )
                    )}

                  </div>

                </div>

                {/* MATCHED SKILLS */}
                <div className="skills-box">

                  <h4>
                    ✅ Your Matched Skills
                  </h4>

                  {skillsGap.matched_skills.length > 0 ? (

                    <div className="skill-list">

                      {skillsGap.matched_skills.map(
                        (skill, index) => (

                          <span
                            className="skill-tag matched"
                            key={index}
                          >
                            ✓ {skill}
                          </span>

                        )
                      )}

                    </div>

                  ) : (

                    <p className="no-skills">
                      No matching skills found yet.
                    </p>

                  )}

                </div>

                {/* MISSING SKILLS */}
                <div className="skills-box missing-box">

                  <h4>
                    ⚠️ Missing Skills
                  </h4>

                  {skillsGap.missing_skills.length > 0 ? (

                    <div className="skill-list">

                      {skillsGap.missing_skills.map(
                        (skill, index) => (

                          <span
                            className="skill-tag missing"
                            key={index}
                          >
                            + {skill}
                          </span>

                        )
                      )}

                    </div>

                  ) : (

                    <p className="no-skills">
                      🎉 No missing skills!
                    </p>

                  )}

                </div>

              </div>

            </div>
          )}

          {/* EMPTY SKILLS GAP */}
          {!skillsGap && (
            <div className="skills-gap-empty">

              <div>
                🎯
              </div>

              <h3>
                Check your skills gap
              </h3>

              <p>
                Click
                <strong>
                  {" "}Analyze Skills Gap{" "}
                </strong>
                above to see which skills you already
                have and which skills you need to learn.
              </p>

            </div>
          )}

        </section>

        {/* JOB RECOMMENDATIONS SECTION */}
        <section
          id="job-recommendations-section"
          className="job-recommendations-section"
        >

          <div className="job-header">

            <p className="header-label">
              AI POWERED
            </p>

            <h2>
              💼 Job & Internship Recommendations
            </h2>

            <p>
              Find job and internship opportunities
              that match your career goal and skills.
            </p>

          </div>

          {/* EMPTY JOB RESULTS */}
          {jobRecommendations.length === 0 && (
            <div className="job-empty">

              <div className="empty-icon">
                💼
              </div>

              <h3>
                Ready to find your opportunities?
              </h3>

              <p>
                Complete your career profile and
                click
                <strong>
                  {" "}Find Jobs & Internships{" "}
                </strong>
                to get personalized recommendations.
              </p>

              <button
                className="ai-button"
                onClick={getJobRecommendations}
              >
                🔎 Find Jobs & Internships
              </button>

            </div>
          )}

          {/* JOB RESULTS */}
          {jobRecommendations.length > 0 && (
            <div className="job-list">

              {jobRecommendations.map(
                (job, index) => (

                  <div
                    className="job-card"
                    key={index}
                  >

                    <div className="job-icon">
                      💼
                    </div>

                    <div className="job-content">

                      <h3>
                        {job.title}
                      </h3>

                      <span className="job-type">
                        {job.type}
                      </span>

                      <p>
                        {job.description}
                      </p>

                      {/* MATCH PERCENTAGE */}
                      <div className="job-match">

                        <div className="job-match-header">

                          <strong>
                            Match
                          </strong>

                          <strong>
                            {job.match_percentage}%
                          </strong>

                        </div>

                        <div className="job-match-bar">

                          <div
                            className="job-match-fill"
                            style={{
                              width: `${job.match_percentage}%`,
                            }}
                          ></div>

                        </div>

                      </div>

                      {/* REQUIRED SKILLS */}
                      <div className="job-skills">

                        <strong>
                          Required Skills:
                        </strong>{" "}

                        {job.required_skills}

                      </div>

                      {/* MATCHED SKILLS */}
                      <div className="job-matched">

                        <strong>
                          ✅ Matched Skills:
                        </strong>{" "}

                        {job.matched_skills.length > 0
                          ? job.matched_skills.join(", ")
                          : "None"}

                      </div>

                      {/* MISSING SKILLS */}
                      <div className="job-missing">

                        <strong>
                          ⚠️ Missing Skills:
                        </strong>{" "}

                        {job.missing_skills.length > 0
                          ? job.missing_skills.join(", ")
                          : "None"}

                      </div>

                      {/* SEARCH JOBS */}
                      <a
                        className="job-search-button"
                        href={`https://www.google.com/search?q=${encodeURIComponent(
                          job.title + " jobs"
                        )}`}
                        target="_blank"
                        rel="noopener noreferrer"
                      >
                        🔎 Search Jobs
                      </a>

                    </div>

                  </div>

                )
              )}

            </div>
          )}

        </section>

        {/* FOOTER */}
        <footer>

          <p>
            AI Career Assistant • Helping you
            discover your professional path
          </p>

        </footer>

      </main>

    </div>
  );
}

export default App;