import {
  Badge,
  Button,
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
  Input,
  Label,
  Progress,
  Textarea,
} from "./ui";
import { Icon } from "./icon";

function Brand({ compact = false }) {
  return (
    <div className={`brand ${compact ? "brand-compact" : ""}`}>
      <span className="brand-mark">
        <Icon name="activity" size={20} strokeWidth={2} />
      </span>
      <span className="brand-copy">
        <strong>Careerpath</strong>
        {!compact && <span>Career development</span>}
      </span>
    </div>
  );
}

export function AuthScreen({ app }) {
  const isRegister = app.page === "register";

  const submit = (event) => {
    event.preventDefault();
    if (isRegister) {
      app.registerUser();
    } else {
      app.loginUser();
    }
  };

  return (
    <main className="auth-shell">
      <section className="auth-panel">
        <Brand />
        <div className="auth-form-wrap">
          <Badge variant="outline" className="auth-kicker">
            YOUR NEXT CHAPTER
          </Badge>
          <h1>{isRegister ? "Build a career with direction." : "Welcome back."}</h1>
          <p className="auth-intro">
            {isRegister
              ? "Create your account to get a clearer view of the opportunities ahead."
              : "Sign in to pick up where you left off and keep moving toward your goals."}
          </p>

          <form className="auth-form" onSubmit={submit}>
            {isRegister && (
              <div className="field">
                <Label htmlFor="auth-name">Full name</Label>
                <Input
                  autoComplete="name"
                  id="auth-name"
                  placeholder="Your name"
                  value={app.name}
                  onChange={(event) => app.setName(event.target.value)}
                />
              </div>
            )}
            <div className="field">
              <Label htmlFor="auth-email">Email address</Label>
              <Input
                autoComplete="email"
                id="auth-email"
                type="email"
                placeholder="name@example.com"
                value={app.email}
                onChange={(event) => app.setEmail(event.target.value)}
              />
            </div>
            <div className="field">
              <div className="field-label-row">
                <Label htmlFor="auth-password">Password</Label>
                <span className="field-note">Your account stays private</span>
              </div>
              <Input
                autoComplete={isRegister ? "new-password" : "current-password"}
                id="auth-password"
                type="password"
                placeholder="Enter your password"
                value={app.password}
                onChange={(event) => app.setPassword(event.target.value)}
              />
            </div>
            <Button type="submit" className="auth-submit">
              {isRegister ? "Create account" : "Sign in"}
              <Icon name="arrowRight" size={17} />
            </Button>
          </form>

          {app.message && (
            <div className="message auth-message" role="status">
              {app.message}
            </div>
          )}

          <p className="auth-switch">
            {isRegister ? "Already have an account?" : "New to Careerpath?"}
            <Button
              variant="link"
              onClick={() => {
                app.setPage(isRegister ? "login" : "register");
                app.setMessage("");
              }}
            >
              {isRegister ? "Sign in" : "Create an account"}
            </Button>
          </p>
          <p className="auth-legal">A considered approach to your next career move.</p>
        </div>
      </section>

      <aside className="auth-aside">
        <div className="auth-aside-orb auth-orb-one" />
        <div className="auth-aside-orb auth-orb-two" />
        <div className="auth-aside-content">
          <Badge variant="subtle" className="aside-badge">
            A clearer way forward
          </Badge>
          <h2>Make your next move a thoughtful one.</h2>
          <p>
            Bring your skills, interests, and ambitions into focus. Then turn
            that clarity into a practical plan.
          </p>
          <div className="aside-preview">
            <div className="preview-topline">
              <span className="preview-dot" />
              CAREER OVERVIEW
              <span className="preview-period">YOUR PLAN</span>
            </div>
            <div className="preview-title-row">
              <div>
                <span className="preview-eyebrow">YOUR DIRECTION</span>
                <strong>Software development</strong>
              </div>
              <span className="preview-icon">
                <Icon name="route" size={19} />
              </span>
            </div>
            <div className="preview-progress">
              <div><span>Profile progress</span><strong>75%</strong></div>
              <Progress value={75} />
            </div>
            <div className="preview-footer">
              <span><Icon name="checkCircle" size={15} /> Personal guidance</span>
              <span><Icon name="clock" size={15} /> Clear next steps</span>
            </div>
          </div>
          <div className="aside-footnote">
            <span className="aside-footnote-rule" />
            Built around your goals, not guesswork.
          </div>
        </div>
      </aside>
    </main>
  );
}

const navigation = [
  { label: "Overview", target: "dashboard-top", icon: "grid" },
  { label: "Career profile", target: "profile-section", icon: "user" },
  { label: "Career paths", target: "recommendation-section", icon: "compass" },
  { label: "Skills analysis", target: "skills-gap-section", icon: "target" },
  { label: "Opportunities", target: "job-recommendations-section", icon: "briefcase" },
  { label: "Learning plan", target: "roadmap-section", icon: "route" },
];

function SectionHeading({ eyebrow, title, description, action }) {
  return (
    <div className="section-heading">
      <div>
        {eyebrow && <p className="eyebrow">{eyebrow}</p>}
        <h2>{title}</h2>
        {description && <p className="section-description">{description}</p>}
      </div>
      {action}
    </div>
  );
}

function EmptyState({ icon, title, description, action }) {
  return (
    <div className="empty-state">
      <span className="empty-icon"><Icon name={icon} size={21} /></span>
      <div className="empty-copy">
        <h3>{title}</h3>
        <p>{description}</p>
      </div>
      {action}
    </div>
  );
}

function SummaryCard({ icon, label, value, detail }) {
  return (
    <Card className="summary-card">
      <CardContent>
        <div className="summary-card-top">
          <span className="summary-icon"><Icon name={icon} size={18} /></span>
          <span className="summary-label">{label}</span>
        </div>
        <strong className="summary-value">{value}</strong>
        <span className="summary-detail">{detail}</span>
      </CardContent>
    </Card>
  );
}

export function Workspace({ app }) {
  const initials = app.user?.name?.trim()?.charAt(0)?.toUpperCase() || "U";
  const jumpTo = (target) => {
    if (target === "dashboard-top") {
      window.scrollTo({ top: 0, behavior: "smooth" });
      return;
    }
    app.scrollTo(target);
  };

  return (
    <div className="workspace">
      <aside className="sidebar">
        <Brand />
        <div className="sidebar-caption">WORKSPACE</div>
        <nav className="sidebar-nav" aria-label="Main navigation">
          {navigation.map((item, index) => (
            <button
              className={`nav-item ${index === 0 ? "active" : ""}`}
              key={item.target}
              onClick={() => jumpTo(item.target)}
              type="button"
            >
              <Icon name={item.icon} size={17} />
              <span>{item.label}</span>
            </button>
          ))}
        </nav>
        <div className="sidebar-bottom">
          <div className="sidebar-note">
            <span className="sidebar-note-icon"><Icon name="lightbulb" size={17} /></span>
            <strong>Small steps add up</strong>
            <p>Your goals become clearer with a complete profile.</p>
            <button type="button" onClick={() => jumpTo("profile-section")}>
              Review profile <Icon name="arrowRight" size={14} />
            </button>
          </div>
          <button className="signout-button" onClick={app.logout} type="button">
            <Icon name="logOut" size={17} />
            <span>Sign out</span>
          </button>
        </div>
      </aside>

      <main className="main-content" id="dashboard-top">
        <header className="topbar">
          <div className="breadcrumb">
            <span>Workspace</span>
            <Icon name="chevronRight" size={15} />
            <strong>Overview</strong>
          </div>
          <div className="topbar-user">
            <div className="user-details">
              <strong>{app.user?.name}</strong>
              <span>{app.user?.email}</span>
            </div>
            <span className="avatar">{initials}</span>
          </div>
        </header>

        <div className="page-content">
          <header className="welcome-header">
            <div>
              <p className="eyebrow">YOUR CAREER WORKSPACE</p>
              <h1>Good to see you, {app.user?.name?.split(" ")[0]}.</h1>
              <p>Keep building momentum toward the work you want to do.</p>
            </div>
            <Button variant="outline" onClick={() => jumpTo("profile-section")}>
              <Icon name="user" size={16} />
              Edit profile
            </Button>
          </header>

          {app.message && (
            <div className="status-message" role="status">
              <Icon name="checkCircle" size={17} />
              <span>{app.message}</span>
            </div>
          )}

          {app.dashboardSummary && (
            <section className="summary-grid" aria-label="Career overview">
              <SummaryCard
                icon="target"
                label="Career goal"
                value={app.dashboardSummary.career_goal || "Not set"}
                detail="Your current direction"
              />
              <SummaryCard
                icon="user"
                label="Profile completion"
                value={`${app.dashboardSummary.profile_completion}%`}
                detail="Profile progress"
              />
              <SummaryCard
                icon="route"
                label="Learning plan"
                value={`${app.dashboardSummary.roadmap_progress}%`}
                detail="Roadmap completed"
              />
              <SummaryCard
                icon="briefcase"
                label="Opportunities"
                value={app.dashboardSummary.recommended_jobs}
                detail="Recommended roles"
              />
            </section>
          )}

          <section className="assistant-banner" id="career-assistant-section">
            <div className="assistant-banner-main">
              <Badge variant="subtle" className="assistant-badge">
                <Icon name="sparkles" size={14} />
                YOUR CAREER ASSISTANT
              </Badge>
              <h2>A useful next step starts with a good question.</h2>
              <p>Get guidance on skills, projects, career paths, and opportunities.</p>
              <form
                className="assistant-form"
                onSubmit={(event) => {
                  event.preventDefault();
                  if (!app.assistantLoading) app.askCareerAssistant();
                }}
              >
                <Textarea
                  aria-label="Ask your career assistant"
                  className="assistant-input"
                  rows={2}
                  value={app.assistantQuestion}
                  onChange={(event) => app.setAssistantQuestion(event.target.value)}
                  placeholder="What skills should I focus on for my next role?"
                  onKeyDown={(event) => {
                    if (event.key === "Enter" && !event.shiftKey) {
                      event.preventDefault();
                      if (!app.assistantLoading) app.askCareerAssistant();
                    }
                  }}
                />
                <div className="assistant-form-actions">
                  <Button variant="outline" onClick={app.startNewChat} disabled={app.assistantLoading}>
                    <Icon name="plus" size={16} />
                    New chat
                  </Button>
                  <Button type="submit" disabled={app.assistantLoading}>
                    {app.assistantLoading ? "Thinking" : "Ask assistant"}
                    <Icon name="arrowRight" size={16} />
                  </Button>
                </div>
              </form>
              <div className="suggestion-row" aria-label="Suggested questions">
                <span>Try asking</span>
                <button onClick={() => app.setAssistantQuestion(`What skills should I learn to become a ${app.careerGoal}?`)} type="button">Skills to learn</button>
                <button onClick={() => app.setAssistantQuestion(`What projects should I build for a ${app.careerGoal} career?`)} type="button">Project ideas</button>
                <button onClick={() => app.setAssistantQuestion(`How can I get an internship as a ${app.careerGoal}?`)} type="button">Internship advice</button>
                <button onClick={() => app.setAssistantQuestion(`What should I learn next to become a better ${app.careerGoal}?`)} type="button">What to learn next</button>
              </div>
            </div>
            <div className="assistant-banner-art" aria-hidden="true">
              <span className="assistant-art-ring ring-one" />
              <span className="assistant-art-ring ring-two" />
              <span className="assistant-art-center"><Icon name="sparkles" size={27} /></span>
              <span className="assistant-art-chip chip-one"><Icon name="target" size={16} /> Direction</span>
              <span className="assistant-art-chip chip-two"><Icon name="route" size={16} /> Next steps</span>
            </div>
          </section>

          {app.assistantAnswer && (
            <Card className="assistant-answer-card">
              <CardHeader>
                <div className="answer-heading">
                  <span className="panel-icon"><Icon name="message" size={17} /></span>
                  <div>
                    <CardTitle>Assistant response</CardTitle>
                    <CardDescription>Personalized guidance for your next step</CardDescription>
                  </div>
                </div>
              </CardHeader>
              <CardContent className="assistant-answer-text">
                {app.assistantAnswer.split("\n").map((line, index) => (
                  line ? <p key={index}>{line.replace(/\*\*(.*?)\*\*/g, "$1")}</p> : null
                ))}
              </CardContent>
            </Card>
          )}

          {app.assistantHistory.length > 0 && (
            <Card className="history-card">
              <CardHeader className="history-header">
                <div>
                  <CardTitle>Recent conversations</CardTitle>
                  <CardDescription>Your previous questions and answers</CardDescription>
                </div>
                <Button variant="ghost" className="clear-history" onClick={app.clearAssistantHistory}>
                  <Icon name="trash" size={15} />
                  Clear history
                </Button>
              </CardHeader>
              <CardContent className="history-list">
                {app.assistantHistory.map((item, index) => (
                  <article className="history-item" key={item.id || index}>
                    <p className="history-question"><span>You</span>{item.question}</p>
                    <p className="history-response"><span>Assistant</span>{item.answer}</p>
                  </article>
                ))}
              </CardContent>
            </Card>
          )}

          <section className="profile-overview" id="profile-section">
            <Card className="profile-card">
              <CardHeader>
                <div className="card-heading-with-icon">
                  <span className="panel-icon"><Icon name="user" size={18} /></span>
                  <div>
                    <CardTitle>Career profile</CardTitle>
                    <CardDescription>Give your recommendations a strong foundation.</CardDescription>
                  </div>
                </div>
              </CardHeader>
              <CardContent>
                <div className="form-grid">
                  <div className="field">
                    <Label htmlFor="profile-education">Education</Label>
                    <Input id="profile-education" placeholder="For example, BS Software Engineering" value={app.education} onChange={(event) => app.setEducation(event.target.value)} />
                  </div>
                  <div className="field">
                    <Label htmlFor="profile-skills">Skills</Label>
                    <Input id="profile-skills" placeholder="For example, Python, HTML, CSS" value={app.skills} onChange={(event) => app.setSkills(event.target.value)} />
                  </div>
                  <div className="field">
                    <Label htmlFor="profile-interests">Interests</Label>
                    <Input id="profile-interests" placeholder="For example, AI, web development" value={app.interests} onChange={(event) => app.setInterests(event.target.value)} />
                  </div>
                  <div className="field">
                    <Label htmlFor="profile-goal">Career goal</Label>
                    <select className="input select-input" id="profile-goal" value={app.careerGoal} onChange={(event) => app.setCareerGoal(event.target.value)}>
                      <option value="">Choose a career goal</option>
                      <option value="Python Developer">Python Developer</option>
                      <option value="AI Engineer">AI Engineer</option>
                      <option value="Web Developer">Web Developer</option>
                      <option value="Full Stack Developer">Full Stack Developer</option>
                      <option value="Software Engineer">Software Engineer</option>
                    </select>
                  </div>
                </div>
                <div className="profile-actions">
                  <Button onClick={app.createProfile}><Icon name="check" size={16} />Save profile</Button>
                  <Button variant="outline" onClick={app.updateProfile}>Update profile</Button>
                  <Button variant="ghost" className="delete-profile" onClick={app.deleteProfile}><Icon name="trash" size={15} />Delete profile</Button>
                </div>
              </CardContent>
            </Card>

            <Card className="completion-card">
              <CardHeader>
                <div className="card-heading-with-icon">
                  <span className="panel-icon panel-icon-accent"><Icon name="activity" size={18} /></span>
                  <div>
                    <CardTitle>Profile strength</CardTitle>
                    <CardDescription>A complete profile improves your results.</CardDescription>
                  </div>
                </div>
              </CardHeader>
              <CardContent>
                <div className="completion-value">
                  <strong>{app.profileCompletion}%</strong>
                  <Badge variant={app.profileCompletion === 100 ? "success" : "outline"}>
                    {app.profileCompletion === 100 ? "Complete" : "In progress"}
                  </Badge>
                </div>
                <Progress value={app.profileCompletion} />
                <div className="completion-checklist">
                  {[
                    ["Education", app.education],
                    ["Skills", app.skills],
                    ["Interests", app.interests],
                    ["Career goal", app.careerGoal],
                  ].map(([label, value]) => (
                    <div className="checklist-item" key={label}>
                      <span className={value.trim() ? "checklist-check is-complete" : "checklist-check"}>
                        {value.trim() && <Icon name="check" size={12} />}
                      </span>
                      <span>{label}</span>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </section>

          <section className="recommendation-section" id="recommendation-section">
            <SectionHeading
              eyebrow="PERSONALIZED FOR YOU"
              title="Explore career paths"
              description="Compare roles that align with your strengths and goals."
              action={
                <div className="section-actions">
                  <Button onClick={app.getRecommendations}>
                    <Icon name="sparkles" size={16} />
                    Find career paths
                  </Button>
                  <Button variant="outline" onClick={app.getSkillsGap}>
                    <Icon name="target" size={16} />
                    Skills analysis
                  </Button>
                  <Button variant="outline" onClick={app.getLearningRoadmap}>
                    <Icon name="route" size={16} />
                    Learning plan
                  </Button>
                </div>
              }
            />
            {app.recommendations.length === 0 ? (
              <EmptyState icon="compass" title="Your career paths will appear here" description="Complete your profile, then explore personalized career recommendations." />
            ) : (
              <div className="recommendation-grid">
                {app.recommendations.map((career, index) => (
                  <Card className="career-card" key={`${career.title}-${index}`}>
                    <CardContent>
                      <div className="career-card-top">
                        <span className="career-index">{String(index + 1).padStart(2, "0")}</span>
                        <Badge variant="success">{Number.isFinite(Number(career.match_score)) ? `${Number(career.match_score)}% match` : "Match score unavailable"}</Badge>
                      </div>
                      <p className="eyebrow">RECOMMENDED CAREER</p>
                      <h3>{career.title}</h3>
                      <p className="career-description">{career.description}</p>
                      <div className="career-detail">
                        <h4>Required skills</h4>
                        <p>{career.skills}</p>
                      </div>
                      <div className="career-detail">
                        <h4>What to learn next</h4>
                        <p>{career.next_steps}</p>
                      </div>
                      {career.matching_skills?.length > 0 && (
                        <div className="skill-note skill-note-positive"><strong>Skills you have</strong><span>{career.matching_skills.join(", ")}</span></div>
                      )}
                      {career.missing_skills?.length > 0 && (
                        <div className="skill-note skill-note-needed"><strong>Skills to build</strong><span>{career.missing_skills.join(", ")}</span></div>
                      )}
                    </CardContent>
                  </Card>
                ))}
              </div>
            )}
          </section>

          <section className="skills-section" id="skills-gap-section">
            <SectionHeading
              eyebrow="SKILLS ANALYSIS"
              title="Understand your skills gap"
              description="See which strengths you already have and what to develop next."
              action={<Button variant="outline" onClick={app.getSkillsGap}><Icon name="target" size={16} />Analyze skills</Button>}
            />
            {!app.skillsGap ? (
              <EmptyState icon="target" title="Your skills analysis starts here" description="Run an analysis to compare your skills with your selected career goal." />
            ) : (
              <div className="skills-result">
                <div className="skills-goal">
                  <span className="eyebrow">CAREER GOAL</span>
                  <strong>{app.skillsGap.career_goal}</strong>
                </div>
                <div className="skills-columns">
                  <div className="skills-column">
                    <div className="skills-column-heading"><span className="skill-marker marker-neutral" /><h3>Required skills</h3><Badge variant="outline">{(app.skillsGap.required_skills || []).length}</Badge></div>
                    <div className="skill-list">{(app.skillsGap.required_skills || []).map((skill, index) => <Badge variant="outline" key={`${skill}-${index}`}>{skill}</Badge>)}</div>
                  </div>
                  <div className="skills-column">
                    <div className="skills-column-heading"><span className="skill-marker marker-positive" /><h3>Matched skills</h3><Badge variant="success">{(app.skillsGap.matched_skills || []).length}</Badge></div>
                    {(app.skillsGap.matched_skills || []).length > 0 ? <div className="skill-list">{app.skillsGap.matched_skills.map((skill, index) => <Badge variant="success" key={`${skill}-${index}`}>{skill}</Badge>)}</div> : <p className="subtle-copy">No matching skills found yet.</p>}
                  </div>
                  <div className="skills-column">
                    <div className="skills-column-heading"><span className="skill-marker marker-needed" /><h3>Skills to build</h3><Badge variant="warning">{(app.skillsGap.missing_skills || []).length}</Badge></div>
                    {(app.skillsGap.missing_skills || []).length > 0 ? <div className="skill-list">{app.skillsGap.missing_skills.map((skill, index) => <Badge variant="warning" key={`${skill}-${index}`}>{skill}</Badge>)}</div> : <p className="subtle-copy">No additional skills identified.</p>}
                  </div>
                </div>
              </div>
            )}
          </section>

          <section className="roadmap-section" id="roadmap-section">
              <SectionHeading
                eyebrow="YOUR LEARNING PLAN"
                title="A practical path forward"
                description="Track progress as you build the skills for your next move."
              />
              {app.learningRoadmap.length === 0 ? (
                <EmptyState
                  icon="route"
                  title="Your learning plan starts with a goal"
                  description="Generate a roadmap to see focused steps toward your career goal."
                  action={<Button variant="secondary" onClick={app.getLearningRoadmap}>Create learning plan<Icon name="arrowRight" size={15} /></Button>}
                />
              ) : (
                <>
              <Card className="roadmap-progress-card">
                <div className="roadmap-progress-copy">
                  <span>Overall progress</span>
                  <strong>{app.roadmapProgress}%</strong>
                </div>
                <Progress value={app.roadmapProgress} />
              </Card>
              <div className="roadmap-list">
                {app.learningRoadmap.map((item) => (
                  <Card className="roadmap-card" key={item.step}>
                    <div className="roadmap-step">{String(item.step).padStart(2, "0")}</div>
                    <div className="roadmap-content">
                      <div className="roadmap-title-row">
                        <div><span className="eyebrow">STEP {item.step}</span><h3>{item.title}</h3></div>
                        <select className="input roadmap-select" aria-label={`Progress for ${item.title}`} value={item.status} onChange={(event) => app.changeRoadmapStatus(item.step, event.target.value)}>
                          <option value="Not Started">Not Started</option>
                          <option value="In Progress">In Progress</option>
                          <option value="Completed">Completed</option>
                        </select>
                      </div>
                      <p>{item.description}</p>
                      <div className="roadmap-meta">
                        <span><Icon name="clock" size={15} />{item.duration}</span>
                        <span><Icon name="activity" size={15} />{item.difficulty}</span>
                        <span><Icon name="briefcase" size={15} />{item.project}</span>
                      </div>
                    </div>
                  </Card>
                ))}
              </div>
                </>
              )}
          </section>

          <section className="jobs-section" id="job-recommendations-section">
            <SectionHeading
              eyebrow="CAREER OPPORTUNITIES"
              title="Roles worth exploring"
              description="Discover job and internship opportunities suited to your profile."
              action={<Button variant="outline" onClick={app.getJobRecommendations}><Icon name="search" size={16} />Find opportunities</Button>}
            />
            {app.jobRecommendations.length === 0 ? (
              <EmptyState icon="briefcase" title="Opportunities tailored to you" description="Refresh your recommendations to see relevant jobs and internships." action={<Button variant="secondary" onClick={app.getJobRecommendations}>Find opportunities<Icon name="arrowRight" size={15} /></Button>} />
            ) : (
              <div className="job-grid">
                {app.jobRecommendations.map((job, index) => {
                  const requiredSkills = Array.isArray(job.required_skills)
                    ? job.required_skills
                    : typeof job.required_skills === "string"
                      ? job.required_skills.split(",").map((skill) => skill.trim()).filter(Boolean)
                      : [];
                  const matchingSkills = Array.isArray(job.matched_skills)
                    ? job.matched_skills
                    : Array.isArray(job.matching_skills) ? job.matching_skills : [];
                  const missingSkills = Array.isArray(job.missing_skills)
                    ? job.missing_skills
                    : requiredSkills.filter((skill) => !matchingSkills.some((matched) => matched.toLowerCase() === skill.toLowerCase()));
                  const matchScore = Math.max(0, Math.min(100, Number(job.match_percentage ?? job.match_score) || 0));

                  return (
                    <Card className="job-card" key={`${job.title}-${index}`}>
                      <CardContent>
                        <div className="job-card-top">
                          <span className="panel-icon"><Icon name="briefcase" size={18} /></span>
                          <Badge variant="outline">{job.type || job.experience || "Opportunity"}</Badge>
                        </div>
                        <h3>{job.title}</h3>
                        <p className="job-description">{job.description}</p>
                        <div className="job-match">
                          <div><span>Profile skills match</span><strong>{matchScore}%</strong></div>
                          <Progress value={matchScore} />
                        </div>
                        <div className="job-skills">
                          <p><strong>Required</strong>{requiredSkills.length ? requiredSkills.join(", ") : "Not available"}</p>
                          <p><strong>Matched</strong>{matchingSkills.length ? matchingSkills.join(", ") : "None yet"}</p>
                          <p><strong>To develop</strong>{missingSkills.length ? missingSkills.join(", ") : "None identified"}</p>
                        </div>
                        <a className="job-search-button" href={`https://www.google.com/search?q=${encodeURIComponent(`${job.title} jobs`)}`} target="_blank" rel="noopener noreferrer">
                          Search this role <Icon name="arrowRight" size={15} />
                        </a>
                      </CardContent>
                    </Card>
                  );
                })}
              </div>
            )}
          </section>

          <footer className="workspace-footer">
            <Brand compact />
            <span>Make space for what comes next.</span>
          </footer>
        </div>
      </main>
    </div>
  );
}
