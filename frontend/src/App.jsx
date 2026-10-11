
import { useState } from "react";
import "./App.css";

const API = "http://127.0.0.1:8000";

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
  const [dashboardSummary, setDashboardSummary] = useState(null);

  const [assistantQuestion, setAssistantQuestion] = useState("");
  const [assistantAnswer, setAssistantAnswer] = useState("");
  const [assistantHistory, setAssistantHistory] = useState([]);
  const [assistantLoading, setAssistantLoading] = useState(false);

  const profileCompletion = Math.round(
    ([education, skills, interests, careerGoal].filter(
      (value) => value.trim() !== ""
    ).length / 4) * 100
  );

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

  // Common response handling
  const readResponse = async (response) => {
    const data = await response.json();

    if (!response.ok) {
      throw new Error(
        data.detail || data.message || "The request failed."
      );
    }

    return data;
  };

  // REGISTER
  const registerUser = async () => {
    if (!name.trim() || !email.trim() || !password) {
      setMessage("Please complete all registration fields.");
      return;
    }

    try {
      const response = await fetch(`${API}/register`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name, email, password }),
      });

      const data = await readResponse(response);
      setMessage(data.message || "Registration completed.");
    } catch (error) {
      setMessage(error.message || "Backend connection failed!");
    }
  };

  // LOAD PROFILE
  const loadProfile = async (userId) => {
    try {
      const response = await fetch(`${API}/profile/${userId}`);
      const data = await readResponse(response);

      if (data.education !== undefined) {
        setEducation(data.education || "");
        setSkills(data.skills || "");
        setInterests(data.interests || "");
        setCareerGoal(data.career_goal || "");
      } else {
        setEducation("");
        setSkills("");
        setInterests("");
        setCareerGoal("");
      }

      return data;
    } catch (error) {
      console.error("Load profile error:", error);
      setMessage(error.message || "Could not load profile.");
      return null;
    }
  };

  // LOAD ASSISTANT HISTORY
  const loadAssistantHistory = async (userId) => {
    try {
      const response = await fetch(
        `${API}/assistant-history/${userId}`
      );
      const data = await readResponse(response);
      setAssistantHistory(data.history || []);
    } catch (error) {
      console.error("Load assistant history error:", error);
    }
  };

  // DASHBOARD SUMMARY
  const getDashboardSummary = async (userId = user?.id) => {
    if (!userId) return;

    try {
      const response = await fetch(
        `${API}/dashboard-summary/${userId}`
      );
      const data = await readResponse(response);
      setDashboardSummary(data);
    } catch (error) {
      console.error("Dashboard summary error:", error);
      setDashboardSummary(null);
    }
  };

  // LOGIN
  const loginUser = async () => {
    if (!email.trim() || !password) {
      setMessage("Please enter your email and password.");
      return;
    }

    try {
      const response = await fetch(`${API}/login`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password }),
      });

      const data = await readResponse(response);

      if (!data.user) {
        setMessage(data.message || "Invalid email or password!");
        return;
      }

      setUser(data.user);
      setLoggedIn(true);
      setPage("dashboard");
      setMessage("Login successful!");

      await loadProfile(data.user.id);
      await loadAssistantHistory(data.user.id);
      await getDashboardSummary(data.user.id);
    } catch (error) {
      setMessage(error.message || "Backend connection failed!");
    }
  };

  // CREATE PROFILE
  const createProfile = async () => {
    if (!user?.id) {
      setMessage("Please log in first.");
      return;
    }

    if (!education.trim() || !skills.trim() ||
        !interests.trim() || !careerGoal.trim()) {
      setMessage("Please complete all career profile fields.");
      return;
    }

    try {
      const params = new URLSearchParams({
        user_id: String(user.id),
        education,
        skills,
        interests,
        career_goal: careerGoal,
      });

      const response = await fetch(
        `${API}/create-profile?${params.toString()}`,
        { method: "POST" }
      );

      const data = await readResponse(response);

      setMessage(data.message || "Profile saved.");

      if (
        (data.message || "").toLowerCase().includes("already has")
      ) {
        setMessage(
          "A profile already exists. Click Update to save your changes."
        );
      } else {
        await refreshProfileResults();
      }
    } catch (error) {
      setMessage(error.message || "Could not save profile.");
    }
  };

  // UPDATE PROFILE
  const updateProfile = async () => {
    if (!user?.id) {
      setMessage("Please log in first.");
      return;
    }

    if (!education.trim() || !skills.trim() ||
        !interests.trim() || !careerGoal.trim()) {
      setMessage("Please complete all career profile fields.");
      return;
    }

    try {
      const params = new URLSearchParams({
        education,
        skills,
        interests,
        career_goal: careerGoal,
      });

      const response = await fetch(
        `${API}/profile/${user.id}?${params.toString()}`,
        { method: "PUT" }
      );

      const data = await readResponse(response);

      if (data.message === "Profile not found!") {
        setMessage(
          "No saved profile exists. Click Save Profile first."
        );
        return;
      }

      setMessage(data.message || "Profile updated successfully.");
      await refreshProfileResults();
    } catch (error) {
      setMessage(error.message || "Could not update profile.");
    }
  };

  // REFRESH RESULTS AFTER PROFILE CHANGES
  const refreshProfileResults = async () => {
    if (!user?.id) return;

    setRecommendations([]);
    setSkillsGap(null);
    setJobRecommendations([]);
    setLearningRoadmap([]);

    await getDashboardSummary(user.id);
  };

  // DELETE PROFILE
  const deleteProfile = async () => {
    if (!user?.id) return;

    if (!window.confirm("Are you sure you want to delete your profile?")) {
      return;
    }

    try {
      const response = await fetch(
        `${API}/profile/${user.id}`,
        { method: "DELETE" }
      );

      const data = await readResponse(response);

      setMessage(data.message || "Profile deleted.");

      setEducation("");
      setSkills("");
      setInterests("");
      setCareerGoal("");

      setRecommendations([]);
      setSkillsGap(null);
      setJobRecommendations([]);
      setLearningRoadmap([]);
      setDashboardSummary(null);
    } catch (error) {
      setMessage(error.message || "Could not delete profile.");
    }
  };

  // CAREER RECOMMENDATIONS
  const getRecommendations = async () => {
    if (!user?.id) return;

    try {
      const response = await fetch(
        `${API}/career-recommendation/${user.id}`
      );
      const data = await readResponse(response);

      setRecommendations(data.recommended_careers || []);
      setMessage(
        "Career recommendations generated successfully!"
      );
    } catch (error) {
      setRecommendations([]);
      setMessage(error.message || "Could not load recommendations.");
    }
  };

  // SKILLS GAP
  const getSkillsGap = async () => {
    if (!user?.id) return;

    try {
      const response = await fetch(
        `${API}/skills-gap/${user.id}`
      );
      const data = await readResponse(response);

      if (!data.required_skills) {
        throw new Error(data.message || "Could not analyze skills.");
      }

      setSkillsGap(data);
      setMessage("Skills gap analysis generated successfully!");
    } catch (error) {
      setSkillsGap(null);
      setMessage(error.message || "Could not analyze skills.");
    }
  };

  // JOB RECOMMENDATIONS
  const getJobRecommendations = async () => {
    if (!user?.id) return;

    try {
      const response = await fetch(
        `${API}/job-recommendations/${user.id}`
      );
      const data = await readResponse(response);

      setJobRecommendations(data.jobs || []);
      setMessage(
        data.jobs?.length
          ? "Personalized job recommendations generated successfully!"
          : data.message || "No job recommendations found."
      );
    } catch (error) {
      setJobRecommendations([]);
      setMessage(error.message || "Could not load job recommendations.");
    }
  };

  // LEARNING ROADMAP
  const getLearningRoadmap = async () => {
    if (!user?.id) return;

    try {
      const response = await fetch(
        `${API}/learning-roadmap/${user.id}`
      );
      const data = await readResponse(response);

      setLearningRoadmap(data.roadmap || []);
      setMessage("Learning roadmap generated successfully!");
    } catch (error) {
      setLearningRoadmap([]);
      setMessage(error.message || "Could not load roadmap.");
    }
  };

  // UPDATE ROADMAP PROGRESS
  const changeRoadmapStatus = async (step, newStatus) => {
    if (!user?.id) return;

    try {
      const params = new URLSearchParams({ status: newStatus });

      const response = await fetch(
        `${API}/roadmap-progress/${user.id}/${step}?${params}`,
        { method: "PUT" }
      );

      const data = await readResponse(response);

      setLearningRoadmap((current) =>
        current.map((item) =>
          item.step === step
            ? { ...item, status: newStatus }
            : item
        )
      );

      setMessage(data.message || "Roadmap progress updated.");
      await getDashboardSummary(user.id);
    } catch (error) {
      setMessage(error.message || "Could not update roadmap.");
    }
  };

  // AI CAREER ASSISTANT
  const askCareerAssistant = async () => {
    if (!user?.id || !assistantQuestion.trim()) {
      setMessage("Please enter a question first.");
      return;
    }

    const question = assistantQuestion.trim();
    setAssistantLoading(true);
    setAssistantAnswer("");

    try {
      const params = new URLSearchParams({ question });

      const response = await fetch(
        `${API}/career-assistant/${user.id}?${params.toString()}`
      );

      const data = await readResponse(response);
      const answer = data.answer || data.message || "No answer received.";

      setAssistantAnswer(answer);
      setAssistantHistory((previous) => [
        {
          question: data.question || question,
          answer,
        },
        ...previous,
      ]);
      setAssistantQuestion("");
    } catch (error) {
      setAssistantAnswer(
        error.message || "Unable to connect to the Career Assistant."
      );
    } finally {
      setAssistantLoading(false);
    }
  };

  // CLEAR ASSISTANT HISTORY
  const clearAssistantHistory = async () => {
    if (!user?.id) return;

    const confirmed = window.confirm(
      "Are you sure you want to delete all your conversation history?"
    );

    if (!confirmed) return;

    try {
      const response = await fetch(
        `${API}/assistant-history/${user.id}`,
        { method: "DELETE" }
      );

      const data = await readResponse(response);

      setAssistantHistory([]);
      setAssistantAnswer("");
      setMessage(data.message || "Conversation history cleared.");
    } catch (error) {
      setMessage(error.message || "Could not clear history.");
    }
  };

  const startNewChat = () => {
    setAssistantQuestion("");
    setAssistantAnswer("");
  };

  // LOGOUT
  const logout = () => {
    setLoggedIn(false);
    setUser(null);
    setPage("login");

    setEducation("");
    setSkills("");
    setInterests("");
    setCareerGoal("");

    setRecommendations([]);
    setSkillsGap(null);
    setJobRecommendations([]);
    setLearningRoadmap([]);
    setDashboardSummary(null);

    setAssistantQuestion("");
    setAssistantAnswer("");
    setAssistantHistory([]);
    setMessage("");
  };

  // SCROLL TO SECTION
  const scrollTo = (id) => {
    document.getElementById(id)?.scrollIntoView({
      behavior: "smooth",
    });
  };

  // LOGIN PAGE
  if (!loggedIn && page === "login") {
    return (
      <div className="auth-page">
        <div className="auth-card">
          <div className="brand-icon">🤖</div>
          <h1>AI Career Assistant</h1>
          <p className="auth-subtitle">
            Discover the right career path for you.
          </p>
          <h2>Welcome Back</h2>

          <input
            type="email"
            placeholder="Email address"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
          />

          <input
            type="password"
            placeholder="Password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
          />

          <button className="primary-button" onClick={loginUser}>
            Login
          </button>

          {message && <p className="message">{message}</p>}

          <p className="switch-text">Don't have an account?</p>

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
          <div className="brand-icon">🚀</div>
          <h1>AI Career Assistant</h1>
          <p className="auth-subtitle">
            Start building your career journey.
          </p>
          <h2>Create Account</h2>

          <input
            type="text"
            placeholder="Full name"
            value={name}
            onChange={(e) => setName(e.target.value)}
          />

          <input
            type="email"
            placeholder="Email address"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
          />

          <input
            type="password"
            placeholder="Password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
          />

          <button className="primary-button" onClick={registerUser}>
            Register
          </button>

          {message && <p className="message">{message}</p>}

          <p className="switch-text">Already have an account?</p>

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
      <aside className="sidebar">
        <div className="sidebar-brand">
          <div className="small-brand-icon">🤖</div>
          <div>
            <strong>AI Career</strong>
            <span>Assistant</span>
          </div>
        </div>

        <nav>
          <button className="nav-item active" onClick={() => window.scrollTo({ top: 0, behavior: "smooth" })}>
            🏠 Dashboard
          </button>

          <button className="nav-item" onClick={() => scrollTo("profile-section")}>
            👤 My Profile
          </button>

          <button className="nav-item" onClick={() => scrollTo("recommendation-section")}>
            🤖 Recommendations
          </button>

          <button className="nav-item" onClick={() => scrollTo("skills-gap-section")}>
            🎯 Skills Gap
          </button>

          <button className="nav-item" onClick={() => scrollTo("job-recommendations-section")}>
            💼 Jobs & Internships
          </button>

          <button className="nav-item" onClick={() => scrollTo("roadmap-section")}>
            🗺️ Learning Roadmap
          </button>
        </nav>

        <button className="logout-button" onClick={logout}>
          ↪ Logout
        </button>
      </aside>

      <main className="main-content">
        <header className="dashboard-header">
          <div>
            <p className="header-label">DASHBOARD</p>
            <h1>Welcome back, {user?.name} 👋</h1>
            <p>Let's build your career path together.</p>
          </div>

          <div className="user-badge">
            <div className="avatar">
              {user?.name?.charAt(0)?.toUpperCase()}
            </div>
            <div>
              <strong>{user?.name}</strong>
              <span>{user?.email}</span>
            </div>
          </div>
        </header>

        {/* DASHBOARD SUMMARY */}
        {dashboardSummary && (
          <section className="dashboard-summary">
            <div className="summary-header">
              <div>
                <p className="header-label">AI CAREER OVERVIEW</p>
                <h2>📊 Career Dashboard Summary</h2>
                <p>A quick overview of your career progress.</p>
              </div>
            </div>

            <div className="summary-grid">
              <div className="summary-card">
                <h3>🎯 Career Goal</h3>
                <p>{dashboardSummary.career_goal}</p>
              </div>
              <div className="summary-card">
                <h3>👤 Profile Completion</h3>
                <p>{dashboardSummary.profile_completion}%</p>
              </div>
              <div className="summary-card">
                <h3>🗺️ Roadmap Progress</h3>
                <p>{dashboardSummary.roadmap_progress}%</p>
              </div>
              <div className="summary-card">
                <h3>💼 Recommended Jobs</h3>
                <p>{dashboardSummary.recommended_jobs}</p>
              </div>
            </div>
          </section>
        )}

        {/* AI ASSISTANT */}
        <section className="career-assistant">
          <div className="assistant-header">
            <p className="header-label">AI CAREER ASSISTANT</p>
            <h2>🤖 Ask Your Career Assistant</h2>
            <p>
              Ask questions about your career, skills, roadmap, jobs or internships.
            </p>
          </div>

          <div className="assistant-suggestions">
            <p className="suggestion-title">💡 Try asking:</p>

            <button onClick={() => setAssistantQuestion(`What skills should I learn to become a ${careerGoal}?`)}>
              🎯 Skills to learn
            </button>
            <button onClick={() => setAssistantQuestion(`What projects should I build for a ${careerGoal} career?`)}>
              💻 Project ideas
            </button>
            <button onClick={() => setAssistantQuestion(`How can I get an internship as a ${careerGoal}?`)}>
              💼 Internship advice
            </button>
            <button onClick={() => setAssistantQuestion(`What should I learn next to become a better ${careerGoal}?`)}>
              📚 What to learn next
            </button>
          </div>

          <div className="assistant-input">
            <input
              type="text"
              value={assistantQuestion}
              onChange={(e) => setAssistantQuestion(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === "Enter" && !assistantLoading) {
                  askCareerAssistant();
                }
              }}
              placeholder="Example: What skills should I learn?"
            />

            <button onClick={askCareerAssistant} disabled={assistantLoading}>
              {assistantLoading ? "🤔 Thinking..." : "Ask Assistant"}
            </button>

            <button type="button" onClick={startNewChat} disabled={assistantLoading}>
              ✨ New Chat
            </button>
          </div>

          {assistantAnswer && (
            <div className="assistant-answer">
              <h3>💡 Assistant Response</h3>
              <div className="assistant-answer-text">
  {assistantAnswer.split("\n").map((line, index) => (
    <p key={index}>
      {line.replace(/\*\*(.*?)\*\*/g, "$1")}
    </p>
  ))}
</div>
            </div>
          )}

          {assistantHistory.length > 0 && (
            <div className="assistant-history">
              <div className="assistant-history-header">
                <h3>🕘 Conversation History</h3>
                <button onClick={clearAssistantHistory}>🗑️ Clear History</button>
              </div>

              {assistantHistory.map((item, index) => (
                <div className="history-item" key={item.id || index}>
                  <p><strong>You:</strong> {item.question}</p>
                  <p><strong>Assistant:</strong> {item.answer}</p>
                </div>
              ))}
            </div>
          )}
        </section>

        {/* PROFILE COMPLETENESS */}
        <section className="section-card">
          <div className="section-heading">
            <div>
              <span className="section-icon">📊</span>
              <div>
                <h2>Profile Completeness</h2>
                <p>Complete your profile to get better career recommendations.</p>
              </div>
            </div>
          </div>

          <div className="profile-progress">
            <div className="progress-info">
              <strong>{profileCompletion}%</strong>
              <span>Complete</span>
            </div>
            <div className="progress-bar">
              <div className="progress-fill" style={{ width: `${profileCompletion}%` }} />
            </div>
          </div>
        </section>

        {/* CAREER PROFILE */}
        <section id="profile-section" className="section-card">
          <div className="section-heading">
            <div>
              <span className="section-icon">👤</span>
              <div>
                <h2>Career Profile</h2>
                <p>Tell us about your education, skills and goals.</p>
              </div>
            </div>
          </div>

          <div className="profile-grid">
            <div className="input-group">
              <label>Education</label>
              <input
                type="text"
                placeholder="e.g. BS Software Engineering"
                value={education}
                onChange={(e) => setEducation(e.target.value)}
              />
            </div>

            <div className="input-group">
              <label>Skills</label>
              <input
                type="text"
                placeholder="e.g. Python, HTML, CSS"
                value={skills}
                onChange={(e) => setSkills(e.target.value)}
              />
            </div>

            <div className="input-group">
              <label>Interests</label>
              <input
                type="text"
                placeholder="e.g. AI, Web Development"
                value={interests}
                onChange={(e) => setInterests(e.target.value)}
              />
            </div>

            <div className="input-group">
              <label>Career Goal</label>
              <select value={careerGoal} onChange={(e) => setCareerGoal(e.target.value)}>
                <option value="">Select your career goal</option>
                <option value="Python Developer">Python Developer</option>
                <option value="AI Engineer">AI Engineer</option>
                <option value="Web Developer">Web Developer</option>
                <option value="Full Stack Developer">Full Stack Developer</option>
                <option value="Software Engineer">Software Engineer</option>
              </select>
            </div>
          </div>

          <div className="action-buttons">
            <button className="primary-button" onClick={createProfile}>
              💾 Save Profile
            </button>
            <button className="secondary-button" onClick={updateProfile}>
              ✏️ Update
            </button>
            <button className="danger-button" onClick={deleteProfile}>
              🗑 Delete
            </button>
          </div>

          {message && <div className="status-message">✓ {message}</div>}
        </section>

        {/* CAREER RECOMMENDATIONS */}
        <section id="recommendation-section" className="recommendation-section">
          <div className="recommendation-header">
            <div>
              <p className="header-label">AI POWERED</p>
              <h2>🤖 Career Recommendations</h2>
              <p>Get personalized career suggestions based on your profile.</p>
            </div>

            <div className="recommendation-actions">
              <button className="ai-button" onClick={getRecommendations}>✨ Analyze My Career</button>
              <button className="ai-button" onClick={getSkillsGap}>🎯 Analyze Skills Gap</button>
              <button className="ai-button" onClick={getLearningRoadmap}>🗺️ Learning Roadmap</button>
            </div>
          </div>

          {recommendations.length === 0 && (
            <div className="empty-ai">
              <div>🧭</div>
              <h3>Ready to discover your career path?</h3>
              <p>Complete your profile and click <strong>Analyze My Career</strong> to get personalized suggestions.</p>
            </div>
          )}

          {recommendations.length > 0 && (
            <div className="recommendation-grid">
              {recommendations.map((career, index) => (
                <div className="career-card" key={`${career.title}-${index}`}>
                  <div className="career-match-score">
                    {Number.isFinite(Number(career.match_score))
                      ? `${Number(career.match_score)}% Match`
                      : "Score unavailable"}
                  </div>
                  <div className="career-number">{String(index + 1).padStart(2, "0")}</div>

                  <div className="career-card-content">
                    <span>RECOMMENDED CAREER</span>
                    <h3>{career.title}</h3>
                    <p>{career.description}</p>

                    <div className="career-detail">
                      <strong>🛠️ Required Skills</strong>
                      <p>{career.skills}</p>
                    </div>

                    <div className="career-detail">
                      <strong>📚 What to Learn Next</strong>
                      <p>{career.next_steps}</p>
                      {career.matching_skills?.length > 0 && (
                        <div className="matching-skills">
                          <strong>Matching Skills:</strong>{" "}
                          {career.matching_skills.join(", ")}
                        </div>
                      )}
                      {career.missing_skills?.length > 0 && (
                        <div className="missing-skills">
                          <strong>Skills to Learn:</strong>{" "}
                          {career.missing_skills.join(", ")}
                        </div>
                      )}
                    </div>
                  </div>
                  <div className="career-arrow">→</div>
                </div>
              ))}
            </div>
          )}
        </section>

        {/* LEARNING ROADMAP */}
        {learningRoadmap.length > 0 && (
          <section id="roadmap-section" className="roadmap-section">
            <div className="roadmap-header">
              <p className="header-label">CAREER DEVELOPMENT</p>
              <h2>🗺️ Learning Roadmap</h2>
              <p>Follow these steps to achieve your career goal.</p>

              <div className="roadmap-progress">
                <div className="roadmap-progress-top">
                  <strong>Roadmap Progress</strong>
                  <span>{roadmapProgress}%</span>
                </div>
                <div className="roadmap-progress-bar">
                  <div className="roadmap-progress-fill" style={{ width: `${roadmapProgress}%` }} />
                </div>
              </div>
            </div>

            <div className="roadmap-list">
              {learningRoadmap.map((item) => (
                <div className="roadmap-card" key={item.step}>
                  <div className="roadmap-number">{item.step}</div>
                  <div className="roadmap-content">
                    <h3>{item.title}</h3>
                    <p>{item.description}</p>

                    <div className="roadmap-details">
                      <div className="roadmap-detail"><strong>⏱ Duration:</strong> <span>{item.duration}</span></div>
                      <div className="roadmap-detail"><strong>📊 Difficulty:</strong> <span>{item.difficulty}</span></div>
                      <div className="roadmap-detail"><strong>🛠 Project:</strong> <span>{item.project}</span></div>
                    </div>

                    <div className="roadmap-status">
                      <strong>📌 Status:</strong>
                      <select
                        value={item.status}
                        onChange={(e) => changeRoadmapStatus(item.step, e.target.value)}
                      >
                        <option value="Not Started">Not Started</option>
                        <option value="In Progress">In Progress</option>
                        <option value="Completed">Completed</option>
                      </select>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </section>
        )}

        {/* SKILLS GAP */}
        <section id="skills-gap-section" className="skills-gap-section">
          <div className="skills-gap-header">
            <div>
              <p className="header-label">CAREER ANALYSIS</p>
              <h2>🎯 Skills Gap Analysis</h2>
              <p>Compare your current skills with the skills required for your career goal.</p>
            </div>
          </div>

          {skillsGap && (
            <div className="skills-gap-results">
              <div className="skills-gap-career">
                <span>YOUR CAREER GOAL</span>
                <h3>{skillsGap.career_goal}</h3>
              </div>

              <div className="skills-gap-grid">
                <div className="skills-box">
                  <h4>📋 Required Skills</h4>
                  <div className="skill-list">
                    {(skillsGap.required_skills || []).map((skill, index) => (
                      <span className="skill-tag" key={index}>{skill}</span>
                    ))}
                  </div>
                </div>

                <div className="skills-box">
                  <h4>✅ Your Matched Skills</h4>
                  {(skillsGap.matched_skills || []).length > 0 ? (
                    <div className="skill-list">
                      {skillsGap.matched_skills.map((skill, index) => (
                        <span className="skill-tag matched" key={index}>✓ {skill}</span>
                      ))}
                    </div>
                  ) : <p className="no-skills">No matching skills found yet.</p>}
                </div>

                <div className="skills-box missing-box">
                  <h4>⚠️ Missing Skills</h4>
                  {(skillsGap.missing_skills || []).length > 0 ? (
                    <div className="skill-list">
                      {skillsGap.missing_skills.map((skill, index) => (
                        <span className="skill-tag missing" key={index}>+ {skill}</span>
                      ))}
                    </div>
                  ) : <p className="no-skills">🎉 No missing skills!</p>}
                </div>
              </div>
            </div>
          )}

          {!skillsGap && (
            <div className="skills-gap-empty">
              <div>🎯</div>
              <h3>Check your skills gap</h3>
              <p>Click <strong>Analyze Skills Gap</strong> above to see which skills you have and which you need to learn.</p>
            </div>
          )}
        </section>

        {/* JOB RECOMMENDATIONS */}
        <section id="job-recommendations-section" className="job-recommendations-section">
          <div className="job-header">
            <p className="header-label">AI POWERED</p>
            <h2>💼 Job & Internship Recommendations</h2>
            <p>Find job and internship opportunities that match your career goal and skills.</p>
          </div>

          {jobRecommendations.length === 0 && (
            <div className="job-empty">
              <div className="empty-icon">💼</div>
              <h3>Ready to find your opportunities?</h3>
              <p>Update your career profile, then find personalized recommendations.</p>
              <button className="ai-button" onClick={getJobRecommendations}>
                🔎 Find Jobs & Internships
              </button>
            </div>
          )}

          {jobRecommendations.length > 0 && (
            <div className="job-list">
              {jobRecommendations.map((job, index) => {
                const requiredSkills = Array.isArray(job.required_skills)
                  ? job.required_skills
                  : typeof job.required_skills === "string"
                    ? job.required_skills.split(",").map((skill) => skill.trim()).filter(Boolean)
                    : [];

                const matchingSkills = Array.isArray(job.matched_skills)
                  ? job.matched_skills
                  : Array.isArray(job.matching_skills)
                    ? job.matching_skills
                    : [];

                const missingSkills = Array.isArray(job.missing_skills)
                  ? job.missing_skills
                  : requiredSkills.filter(
                      (skill) => !matchingSkills.some(
                        (matched) => matched.toLowerCase() === skill.toLowerCase()
                      )
                    );

                const matchScore = Math.max(
                  0,
                  Math.min(100, Number(job.match_percentage ?? job.match_score) || 0)
                );

                return (
                  <div className="job-card" key={`${job.title}-${index}`}>
                    <div className="job-icon">💼</div>
                    <div className="job-content">
                      <h3>{job.title}</h3>
                      <span className="job-type">
                        {job.type || job.experience || "Opportunity"}
                      </span>
                      <p>{job.description}</p>

                      <div className="job-match">
                        <div className="job-match-header">
                          <strong>Profile Skills Match</strong>
                          <strong>{matchScore}%</strong>
                        </div>
                        <div className="job-match-bar">
                          <div className="job-match-fill" style={{ width: `${matchScore}%` }} />
                        </div>
                      </div>

                      <div className="job-skills">
                        <strong>Required Skills:</strong>{" "}
                        {requiredSkills.length ? requiredSkills.join(", ") : "Not available"}
                      </div>

                      <div className="job-matched">
                        <strong>✅ Matched Skills:</strong>{" "}
                        {matchingSkills.length ? matchingSkills.join(", ") : "None"}
                      </div>

                      <div className="job-missing">
                        <strong>⚠️ Skills to Learn:</strong>{" "}
                        {missingSkills.length ? missingSkills.join(", ") : "None"}
                      </div>

                      <a
                        className="job-search-button"
                        href={`https://www.google.com/search?q=${encodeURIComponent(`${job.title} jobs`)}`}
                        target="_blank"
                        rel="noopener noreferrer"
                      >
                        🔎 Search Jobs
                      </a>
                    </div>
                  </div>
                );
              })}
            </div>
          )}
        </section>

        <footer>
          <p>AI Career Assistant • Helping you discover your professional path</p>
        </footer>
      </main>
    </div>
  );
}

export default App;
