
import { useState } from "react";
import "./App.css";
import { AuthScreen, Workspace } from "./components/workspace";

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

  const app = {
    page,
    setPage,
    name,
    setName,
    email,
    setEmail,
    password,
    setPassword,
    message,
    setMessage,
    user,
    education,
    setEducation,
    skills,
    setSkills,
    interests,
    setInterests,
    careerGoal,
    setCareerGoal,
    recommendations,
    skillsGap,
    jobRecommendations,
    learningRoadmap,
    dashboardSummary,
    assistantQuestion,
    setAssistantQuestion,
    assistantAnswer,
    assistantHistory,
    assistantLoading,
    profileCompletion,
    roadmapProgress,
    registerUser,
    loginUser,
    createProfile,
    updateProfile,
    deleteProfile,
    getRecommendations,
    getSkillsGap,
    getJobRecommendations,
    getLearningRoadmap,
    changeRoadmapStatus,
    askCareerAssistant,
    clearAssistantHistory,
    startNewChat,
    logout,
    scrollTo,
  };

  if (!loggedIn) {
    return <AuthScreen app={app} />;
  }

  return <Workspace app={app} />;

}

export default App;
