
import { useEffect, useState } from "react";
import {
  ClipboardCheck, Sparkles, CheckCircle,
  AlertTriangle, Trophy, History, RefreshCw
} from "lucide-react";

import { aiApi, displayText } from "../api/ai";
import { getError } from "../api/client";
import { useAuth } from "../context/AuthContext";

export default function Quizzes() {
  const { student } = useAuth();
  const id = student._id;
  const subjects = student.subjects || [];

  const [subjectId, setSubjectId] = useState("");
  const [documentId, setDocumentId] = useState("");
  const [documents, setDocuments] = useState([]);

  const [topic, setTopic] = useState("");
  const [difficulty, setDifficulty] = useState("medium");
  const [count, setCount] = useState(5);

  const [quiz, setQuiz] = useState(null);
  const [answers, setAnswers] = useState([]);
  const [result, setResult] = useState(null);

  const [savedQuizzes, setSavedQuizzes] = useState([]);
  const [history, setHistory] = useState([]);
  const [weakTopics, setWeakTopics] = useState([]);

  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const subject = subjects.find(
    s => s.subject_id === subjectId
  );

  const topics = (subject?.modules || [])
    .flatMap(m => m.topics || []);

  const questions = quiz?.questions || [];

  const answered = answers.filter(
    value => value !== null
  ).length;

  async function loadData() {
    const responses = await Promise.allSettled([
      aiApi.documents(id),
      aiApi.quizzes(id),
      aiApi.history(id),
      aiApi.weakTopics(id),
    ]);

    const [docs, quizzes, attempts, weak] = responses;

    if (docs.status === "fulfilled") {
      setDocuments(
        docs.value.documents ||
        (Array.isArray(docs.value) ? docs.value : [])
      );
    }

    if (quizzes.status === "fulfilled") {
      setSavedQuizzes(
        quizzes.value.quizzes ||
        (Array.isArray(quizzes.value) ? quizzes.value : [])
      );
    }

    if (attempts.status === "fulfilled") {
      setHistory(
        attempts.value.attempts ||
        attempts.value.history ||
        (Array.isArray(attempts.value) ? attempts.value : [])
      );
    }

    if (weak.status === "fulfilled") {
      setWeakTopics(
        weak.value.weak_topics ||
        weak.value.topics ||
        (Array.isArray(weak.value) ? weak.value : [])
      );
    }

    const failed = responses.find(
      response => response.status === "rejected"
    );

    if (failed) {
      setError(getError(failed.reason));
    }
  }

  useEffect(() => {
    loadData();
  }, [id]);

  async function run(action) {
    setBusy(true);
    setError("");
    setSuccess("");

    try {
      await action();
    } catch (e) {
      setError(getError(e));
    } finally {
      setBusy(false);
    }
  }

  function initializeQuiz(data) {
    const item = data.quiz || data;

    if (!Array.isArray(item.questions)) {
      throw new Error("Quiz response has no questions.");
    }

    setQuiz(item);
    setAnswers(Array(item.questions.length).fill(null));
    setResult(null);
  }

  function generate(e) {
    e.preventDefault();

    run(async () => {
      const data = await aiApi.generateQuiz(id, {
        topic: topic.trim(),
        subject_id: subjectId || null,
        document_id: documentId || null,
        number_of_questions: Number(count),
        difficulty,
      });

      initializeQuiz(data);
      await loadData();

      setSuccess("Quiz generated successfully.");
    });
  }

  function openQuiz(quizId) {
    run(async () => {
      const data = await aiApi.quiz(id, quizId);
      initializeQuiz(data);
    });
  }

  function chooseAnswer(questionIndex, optionIndex) {
    if (result || busy) return;

    setAnswers(old =>
      old.map((value, index) =>
        index === questionIndex ? optionIndex : value
      )
    );
  }

  function submit() {
    if (!quiz || result) return;

    if (answered !== questions.length) {
      if (!window.confirm(
        "Some questions are unanswered. Submit anyway?"
      )) return;
    }

    run(async () => {
      const quizId = quiz._id || quiz.quiz_id;

      if (!quizId) {
        throw new Error("Quiz ID is missing.");
      }

      const data = await aiApi.submitQuiz(
        id, quizId, answers
      );

      setResult(
        data.result ||
        data.attempt ||
        data.evaluation ||
        data
      );

      await loadData();

      setSuccess("Quiz evaluated successfully.");
    });
  }

  const score =
    result?.score_percentage ??
    result?.percentage ??
    result?.accuracy_percentage;

  const correct =
    result?.correct_answers ??
    result?.correct_count ??
    result?.correct;

  const total =
    result?.total_questions ??
    questions.length;

  const evaluatedQuestions =
    result?.question_results ||
    result?.results ||
    result?.feedback ||
    result?.details ||
    [];

  return (
    <>
      <div className="page-heading">
        <div>
          <h1>AI Practice Quizzes</h1>
          <p>Test your knowledge and identify weak topics.</p>
        </div>
        <ClipboardCheck size={32} color="#6366f1" />
      </div>

      {error && <div className="error-box">{error}</div>}
      {success && <div className="success-box">{success}</div>}

      <section className="panel workspace-section">
        <h3>Generate a personalized quiz</h3>

        <form onSubmit={generate}>
          <div className="form-grid">
            <div>
              <label>Subject</label>

              <select
                value={subjectId}
                onChange={e => {
                  setSubjectId(e.target.value);
                  setDocumentId("");
                  setTopic("");
                }}
              >
                <option value="">General topic</option>

                {subjects.map(s => (
                  <option
                    key={s.subject_id}
                    value={s.subject_id}
                  >
                    {s.subject_name}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label>Topic</label>

              <input
                list="quiz-topics"
                value={topic}
                minLength={2}
                maxLength={500}
                onChange={e => setTopic(e.target.value)}
                placeholder="Select or enter a topic"
                required
              />

              <datalist id="quiz-topics">
                {topics.map(t => (
                  <option
                    key={t.topic_id}
                    value={t.topic_name}
                  />
                ))}
              </datalist>
            </div>

            <div>
              <label>Difficulty</label>

              <select
                value={difficulty}
                onChange={e => setDifficulty(e.target.value)}
              >
                <option value="easy">Easy</option>
                <option value="medium">Medium</option>
                <option value="hard">Hard</option>
              </select>
            </div>

            <div>
              <label>Number of questions</label>

              <input
                type="number"
                min="1"
                max="20"
                value={count}
                onChange={e => setCount(e.target.value)}
                required
              />
            </div>

            <div>
              <label>Reference document</label>

              <select
                value={documentId}
                onChange={e => setDocumentId(e.target.value)}
              >
                <option value="">All relevant documents</option>

                {documents.filter(doc =>
                  !subjectId ||
                  !doc.subject_id ||
                  doc.subject_id === subjectId
                ).map(doc => (
                  <option
                    key={doc._id || doc.document_id}
                    value={doc._id || doc.document_id}
                  >
                    {doc.title}
                  </option>
                ))}
              </select>
            </div>
          </div>

          <button
            className="btn primary"
            disabled={busy || topic.trim().length < 2}
          >
            <Sparkles size={18} />
            {busy ? "Processing..." : "Generate quiz"}
          </button>
        </form>
      </section>

      {quiz && (
        <section className="panel workspace-section">
          <div className="section-row">
            <div>
              <h2>{quiz.title || quiz.topic || "Practice quiz"}</h2>
              <p className="muted">
                {answered} of {questions.length} answered
              </p>
            </div>

            <span className="pill">
              {quiz.difficulty || difficulty}
            </span>
          </div>

          <div className="progress-track">
            <div style={{
              width: `${
                questions.length
                  ? answered / questions.length * 100
                  : 0
              }%`
            }} />
          </div>

          {questions.map((question, qi) => {
            const feedback = Array.isArray(evaluatedQuestions)
              ? evaluatedQuestions[qi]
              : null;

            const correctIndex =
              feedback?.correct_option ??
              feedback?.correct_answer_index ??
              feedback?.correct_answer;

            return (
              <div className="quiz-question" key={qi}>
                <h3>
                  {qi + 1}. {question.question || question.text}
                </h3>

                {(question.options || []).map((option, oi) => {
                  const selected = answers[qi] === oi;

                  const isCorrect =
                    result && (
                      correctIndex === oi ||
                      correctIndex === option
                    );

                  const isWrong =
                    result && selected &&
                    correctIndex != null && !isCorrect;

                  return (
                    <button
                      type="button"
                      key={oi}
                      disabled={busy || !!result}
                      className={`quiz-option
                        ${selected ? "option-selected" : ""}
                        ${isCorrect ? "option-correct" : ""}
                        ${isWrong ? "option-wrong" : ""}
                      `}
                      onClick={() => chooseAnswer(qi, oi)}
                    >
                      <span className="option-letter">
                        {String.fromCharCode(65 + oi)}
                      </span>

                      <span>{displayText(option)}</span>
                    </button>
                  );
                })}

                {result && feedback?.explanation && (
                  <div className="quiz-explanation">
                    <strong>Explanation</strong>
                    <p>{feedback.explanation}</p>
                  </div>
                )}
              </div>
            );
          })}

          {!result && (
            <button
              className="btn primary full-width"
              disabled={busy}
              onClick={submit}
            >
              <CheckCircle size={18} />
              Submit quiz
            </button>
          )}
        </section>
      )}

      {result && (
        <section className="panel workspace-section">
          <div className="section-row">
            <h2>Quiz evaluation</h2>
            <Trophy color="#eab308" size={30} />
          </div>

          <div className="stats-grid">
            <div className="panel stat-card">
              <p>Score</p>
              <h2>{score != null ? `${score}%` : "See results"}</h2>
            </div>

            <div className="panel stat-card">
              <p>Correct answers</p>
              <h2>
                {typeof correct === "number"
                  ? correct : "—"}
              </h2>
            </div>

            <div className="panel stat-card">
              <p>Total questions</p>
              <h2>{total}</h2>
            </div>
          </div>

          {result.recommendations && (
            <div className="quiz-explanation">
              <h3>Recommendations</h3>
              <p>{displayText(result.recommendations)}</p>
            </div>
          )}

          <details className="module-block">
            <summary>Complete evaluation report</summary>
            <pre className="api-result">
              {displayText(result)}
            </pre>
          </details>

          <button
            className="btn secondary"
            onClick={() => {
              setQuiz(null);
              setResult(null);
              setAnswers([]);
            }}
          >
            <RefreshCw size={17} /> Start another quiz
          </button>
        </section>
      )}

      <section className="panel workspace-section">
        <div className="button-group">
          <AlertTriangle size={22} color="#f59e0b" />
          <h3>Weak-topic detection</h3>
        </div>

        <p className="muted">
          Topics that may require additional practice,
          based on your quiz attempts.
        </p>

        {!weakTopics.length && (
          <div className="empty-state">
            No weak topics reported yet. Complete practice quizzes.
          </div>
        )}

        {weakTopics.map((item, index) => {
          const name = typeof item === "string"
            ? item
            : item.topic_name || item.topic || item.name;

          return (
            <div className="weak-topic-card" key={index}>
              <strong>{name || "Topic analysis"}</strong>

              {typeof item === "object" && (
                <p className="muted">
                  {displayText(item)}
                </p>
              )}

              {name && (
                <button
                  className="btn secondary"
                  onClick={() => {
                    setTopic(name);
                    window.scrollTo({
                      top: 0,
                      behavior: "smooth"
                    });
                  }}
                >
                  Practice this topic
                </button>
              )}
            </div>
          );
        })}
      </section>

      <section className="panel workspace-section">
        <h3>Saved quizzes</h3>

        {!savedQuizzes.length && (
          <p className="muted">No saved quizzes.</p>
        )}

        {savedQuizzes.map((item, index) => (
          <div className="list-row" key={item._id || index}>
            <ClipboardCheck size={21} color="#6366f1" />

            <div className="grow">
              <strong>
                {item.title || item.topic || "Practice quiz"}
              </strong>
              <p>{item.difficulty}</p>
            </div>

            <button
              className="btn secondary"
              disabled={busy || !(item._id || item.quiz_id)}
              onClick={() =>
                openQuiz(item._id || item.quiz_id)
              }
            >
              Open quiz
            </button>
          </div>
        ))}
      </section>

      <section className="panel workspace-section">
        <div className="button-group">
          <History size={22} color="#6366f1" />
          <h3>Quiz attempt history</h3>
        </div>

        {!history.length && (
          <p className="muted">No quiz attempts yet.</p>
        )}

        {history.map((attempt, index) => (
          <div className="list-row" key={attempt._id || index}>
            <div className="grow">
              <strong>
                {attempt.topic || attempt.title ||
                 "Quiz attempt"}
              </strong>

              <p className="muted">
                {attempt.created_at
                  ? new Date(attempt.created_at).toLocaleString()
                  : ""}
              </p>

              <details>
                <summary>View attempt details</summary>
                <pre className="api-result">
                  {displayText(attempt)}
                </pre>
              </details>
            </div>

            <span className="pill">
              {(attempt.score_percentage ??
                attempt.percentage) != null
                ? `${attempt.score_percentage ??
                     attempt.percentage}%`
                : "Completed"}
            </span>
          </div>
        ))}
      </section>
    </>
  );
}
