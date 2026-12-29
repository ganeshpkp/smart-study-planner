
import { Link } from "react-router-dom";

import {
  GraduationCap,
  ArrowRight,
  BrainCircuit,
  CalendarDays,
  ChartNoAxesCombined,
  Bot,
  BookOpen,
  ClipboardCheck,
} from "lucide-react";

const features = [
  {
    icon: BrainCircuit,
    title: "Intelligent Planning",
    description:
      "Personalized study priorities using academic inputs and machine learning.",
  },
  {
    icon: CalendarDays,
    title: "Adaptive Timetables",
    description:
      "Generate study schedules that adapt to your progress and deadlines.",
  },
  {
    icon: Bot,
    title: "AI Study Assistant",
    description:
      "Ask questions based on your uploaded academic documents.",
  },
  {
    icon: BookOpen,
    title: "AI Notes",
    description:
      "Transform your study material into structured revision notes.",
  },
  {
    icon: ClipboardCheck,
    title: "Smart Assessments",
    description:
      "Generate quizzes and identify topics that require revision.",
  },
  {
    icon: ChartNoAxesCombined,
    title: "Progress Analytics",
    description:
      "Track study hours, syllabus completion and academic performance.",
  },
];

export default function Landing() {
  return (
    <div className="landing">
      <header className="landing-nav">
        <div className="brand">
          <div className="brand-icon">
            <GraduationCap />
          </div>
          <strong>StudyFlow AI</strong>
        </div>

        <div className="button-group">
          <Link className="btn secondary" to="/login">
            Sign in
          </Link>
          <Link className="btn primary" to="/register">
            Get started
          </Link>
        </div>
      </header>

      <section className="hero">
        <div className="eyebrow">
          YOUR AI-POWERED ACADEMIC WORKSPACE
        </div>

        <h1>
          Study smarter.
          <br />
          <span>Achieve more.</span>
        </h1>

        <p>
          Personalized study planning, intelligent academic
          insights and AI-powered learning tools.
          Everything you need to organize your education.
        </p>

        <div className="button-group hero-buttons">
          <Link className="btn primary" to="/register">
            Start planning <ArrowRight size={18} />
          </Link>

          <a className="btn secondary" href="#features">
            Explore features
          </a>
        </div>

        <div className="hero-tags">
          <span>Machine Learning</span>
          <span>Generative AI</span>
          <span>Personalized Learning</span>
        </div>
      </section>

      <section className="features-section" id="features">
        <div className="section-heading">
          <h2>Everything you need to stay ahead</h2>
          <p>One workspace for your entire academic journey.</p>
        </div>

        <div className="feature-grid">
          {features.map(({ icon: Icon, title, description }) => (
            <article className="panel feature-card" key={title}>
              <div className="feature-icon">
                <Icon size={26} />
              </div>
              <h3>{title}</h3>
              <p>{description}</p>
            </article>
          ))}
        </div>
      </section>

      <footer className="landing-footer">
        StudyFlow AI · Smart Study Planner
      </footer>
    </div>
  );
}