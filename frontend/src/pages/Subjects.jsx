
import { useEffect, useState } from "react";
import {
  Plus, BookOpen, Trash2, Upload,
  Sparkles, Save, Pencil, X, ChevronDown
} from "lucide-react";

import api, { getError } from "../api/client";
import { useAuth } from "../context/AuthContext";

const emptyForm = {
  subject_name: "",
  subject_code: "",
  attendance: "",
  previous_marks: "",
  study_hours: "",
  difficulty: 3,
  exam_date: "",
};

export default function Subjects() {
  const { student, refreshStudent } = useAuth();

  const base = `/students/${student._id}/subjects`;

  const [subjects, setSubjects] = useState([]);
  const [selected, setSelected] = useState("");
  const [form, setForm] = useState(emptyForm);
  const [editing, setEditing] = useState(null);
  const [showForm, setShowForm] = useState(false);

  const [syllabus, setSyllabus] = useState("");
  const [file, setFile] = useState(null);
  const [draft, setDraft] = useState(null);

  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const current = subjects.find(
    s => s.subject_id === selected
  );

  async function loadSubjects() {
    const response = await api.get(base);
    setSubjects(response.data.subjects || []);
  }

  useEffect(() => {
    loadSubjects().catch(e => setError(getError(e)));
  }, [base]);

  async function run(action, message) {
    setBusy(true);
    setError("");
    setSuccess("");

    try {
      await action();
      if (message) setSuccess(message);
    } catch (e) {
      setError(getError(e));
    } finally {
      setBusy(false);
    }
  }

  function selectSubject(id) {
    setSelected(id);
    setDraft(null);
    setFile(null);
    setSyllabus("");
  }

  function startEdit(subject) {
    setEditing(subject.subject_id);

    setForm({
      subject_name: subject.subject_name,
      subject_code: subject.subject_code ?? "",
      attendance: subject.attendance ?? "",
      previous_marks: subject.previous_marks ?? "",
      study_hours: subject.study_hours ?? "",
      difficulty: subject.difficulty ?? 3,
      exam_date: subject.exam_date ?? "",
    });

    setShowForm(true);
  }

  function startAdd() {
    setEditing(null);
    setForm({ ...emptyForm });
    setShowForm(true);
  }

  function updateForm(e) {
    setForm(old => ({
      ...old,
      [e.target.name]: e.target.value
    }));
  }

  function saveSubject(e) {
    e.preventDefault();

    run(async () => {
      const payload = {
        subject_name: form.subject_name.trim(),
        subject_code: form.subject_code || null,
        attendance: Number(form.attendance),
        previous_marks: Number(form.previous_marks),
        study_hours: Number(form.study_hours),
        difficulty: Number(form.difficulty),
        exam_date: form.exam_date || null,
      };

      if (editing) {
        await api.put(`${base}/${editing}`, payload);
      } else {
        const response = await api.post(base, payload);

        selectSubject(
          response.data.subject.subject_id
        );
      }

      await loadSubjects();
      await refreshStudent();

      setShowForm(false);
      setForm({ ...emptyForm });
      setEditing(null);
    }, "Subject saved successfully.");
  }

  function removeSubject(subject) {
    if (!window.confirm(
      `Delete ${subject.subject_name} and its syllabus?`
    )) return;

    run(async () => {
      await api.delete(
        `${base}/${subject.subject_id}`
      );

      if (selected === subject.subject_id) {
        selectSubject("");
      }

      await loadSubjects();
      await refreshStudent();
    }, "Subject deleted.");
  }

  function extractSyllabus() {
    if (!current) return;

    run(async () => {
      let response;

      if (file) {
        const data = new FormData();

        data.append("subject_name", current.subject_name);
        data.append("file", file);

        response = await api.post(
          "/upload-syllabus", data
        );
      } else {
        if (syllabus.trim().length < 10) {
          throw new Error(
            "Enter at least 10 characters of syllabus text."
          );
        }

        response = await api.post("/parse-syllabus", {
          subject_name: current.subject_name,
          syllabus_text: syllabus,
        });
      }

      setDraft(response.data.subject);
    }, "Syllabus extracted. Review it before saving.");
  }

  function updateDraftTopic(mi, ti, key, value) {
    setDraft(old => ({
      ...old,
      modules: old.modules.map((module, m) =>
        m !== mi ? module : {
          ...module,
          topics: module.topics.map((topic, t) =>
            t !== ti ? topic : {
              ...topic,
              [key]: value
            }
          )
        }
      )
    }));
  }

  function saveSyllabus() {
    if (!draft || !current) return;

    if (current.modules?.length &&
      !window.confirm(
        "Replace the existing syllabus? Existing topic progress may be lost."
      )) return;

    run(async () => {
      await api.put(`${base}/${selected}/syllabus`, {
        syllabus_text: draft.syllabus_text || syllabus || null,
        modules: draft.modules,
      });

      await loadSubjects();
      await refreshStudent();

      setDraft(null);
      setFile(null);
      setSyllabus("");
    }, "Syllabus saved successfully.");
  }

  function updateCompletion(topicId, completion) {
    run(async () => {
      await api.patch(
        `${base}/${selected}/topics/${topicId}/completion`,
        { completion: Number(completion) }
      );

      await loadSubjects();
      await refreshStudent();
    }, "Topic progress updated.");
  }

  function editExistingSyllabus() {
    setDraft({
      syllabus_text: current.syllabus_text,
      modules: structuredClone(current.modules || [])
    });
  }

  return (
    <>
      <div className="page-heading">
        <div>
          <h1>My Subjects</h1>
          <p>Manage your academic subjects and syllabus.</p>
        </div>

        <button
          className="btn primary"
          onClick={startAdd}
          disabled={busy}
        >
          <Plus size={18} /> Add subject
        </button>
      </div>

      {error && <div className="error-box">{error}</div>}
      {success && <div className="success-box">{success}</div>}

      {showForm && (
        <section className="panel workspace-section">
          <div className="section-row">
            <h3>{editing ? "Edit subject" : "New subject"}</h3>

            <button
              className="icon-button"
              onClick={() => setShowForm(false)}
            >
              <X size={20} />
            </button>
          </div>

          <form onSubmit={saveSubject}>
            <div className="form-grid">
              <div>
                <label>Subject name</label>
                <input
                  name="subject_name"
                  value={form.subject_name}
                  onChange={updateForm}
                  required
                />
              </div>

              <div>
                <label>Subject code (optional)</label>
                <input
                  name="subject_code"
                  value={form.subject_code}
                  onChange={updateForm}
                />
              </div>

              {[
                ["attendance", "Attendance (%)", 100],
                ["previous_marks", "Previous marks (%)", 100],
                ["study_hours", "Daily study hours", 24],
              ].map(([name, label, max]) => (
                <div key={name}>
                  <label>{label}</label>
                  <input
                    type="number"
                    name={name}
                    min="0"
                    max={max}
                    step="0.1"
                    value={form[name]}
                    onChange={updateForm}
                    required
                  />
                </div>
              ))}

              <div>
                <label>Difficulty</label>
                <select
                  name="difficulty"
                  value={form.difficulty}
                  onChange={updateForm}
                >
                  <option value="1">1 - Very easy</option>
                  <option value="2">2 - Easy</option>
                  <option value="3">3 - Moderate</option>
                  <option value="4">4 - Difficult</option>
                  <option value="5">5 - Very difficult</option>
                </select>
              </div>

              <div>
                <label>Exam date</label>
                <input
                  type="date"
                  name="exam_date"
                  value={form.exam_date}
                  onChange={updateForm}
                  required
                />
              </div>
            </div>

            <button
              className="btn primary"
              disabled={busy}
            >
              <Save size={17} /> Save subject
            </button>
          </form>
        </section>
      )}

      <div className="subject-grid">
        {subjects.map(subject => {
          const topics = (subject.modules || [])
            .flatMap(m => m.topics || []);

          const completion = topics.length
            ? Math.round(
                topics.reduce(
                  (sum, t) => sum + (t.completion || 0), 0
                ) / topics.length
              )
            : 0;

          return (
            <article
              key={subject.subject_id}
              className={`panel subject-card ${
                selected === subject.subject_id
                  ? "selected-card" : ""
              }`}
            >
              <div className="section-row">
                <div className="stat-icon purple">
                  <BookOpen size={22} />
                </div>

                <div className="button-group">
                  <button
                    className="icon-button"
                    title="Edit subject"
                    onClick={() => startEdit(subject)}
                    disabled={busy}
                  >
                    <Pencil size={17} />
                  </button>

                  <button
                    className="icon-button"
                    title="Delete subject"
                    onClick={() => removeSubject(subject)}
                    disabled={busy}
                  >
                    <Trash2 size={17} />
                  </button>
                </div>
              </div>

              <h3>{subject.subject_name}</h3>

              <p className="muted">
                {subject.subject_code || "Academic subject"}
              </p>

              <div className="section-row">
                <small>Syllabus progress</small>
                <strong>{completion}%</strong>
              </div>

              <div className="progress-track">
                <div style={{ width: `${completion}%` }} />
              </div>

              <div className="section-row muted">
                <span>{topics.length} topics</span>
                <span>{subject.exam_date || "No exam date"}</span>
              </div>

              <button
                className="btn secondary full-width"
                onClick={() => selectSubject(subject.subject_id)}
                disabled={busy}
              >
                Manage syllabus
              </button>
            </article>
          );
        })}
      </div>

      {!subjects.length && (
        <div className="panel empty-state">
          Add your first subject to start planning.
        </div>
      )}

      {current && (
        <>
          <section className="panel workspace-section">
            <div className="section-row">
              <div>
                <h2>{current.subject_name}</h2>
                <p className="muted">
                  AI-powered syllabus extraction
                </p>
              </div>
              <Sparkles size={25} color="#6366f1" />
            </div>

            <label>Paste your syllabus</label>

            <textarea
              rows={7}
              value={syllabus}
              onChange={e => setSyllabus(e.target.value)}
              placeholder="Paste your actual syllabus here..."
            />

            <label>Or upload a syllabus PDF</label>

            <input
              key={selected}
              type="file"
              accept=".pdf,application/pdf"
              onChange={e => setFile(e.target.files[0] || null)}
            />

            <p className="muted">
              {file
                ? `Selected PDF: ${file.name}. PDF takes priority over pasted text.`
                : "Text-based PDFs up to 10 MB and 50 pages."}
            </p>

            <button
              className="btn primary"
              onClick={extractSyllabus}
              disabled={busy || (!file && !syllabus.trim())}
            >
              <Upload size={18} />
              {busy ? "Processing..." : "Extract syllabus with AI"}
            </button>
          </section>

          {draft && (
            <section className="panel workspace-section">
              <h3>Review extracted syllabus</h3>

              <p className="muted">
                Check the AI-generated topics, difficulty and
                estimated study hours before saving.
              </p>

              {draft.modules?.map((module, mi) => (
                <div className="module-block" key={mi}>
                  <h3>{module.module_name}</h3>

                  {module.topics.map((topic, ti) => (
                    <div className="topic-editor" key={ti}>
                      <div>
                        <label>Topic name</label>
                        <input
                          value={topic.topic_name}
                          onChange={e => updateDraftTopic(
                            mi, ti, "topic_name", e.target.value
                          )}
                        />
                      </div>

                      <div>
                        <label>Difficulty (1–5)</label>
                        <input
                          type="number"
                          min="1"
                          max="5"
                          value={topic.difficulty ?? ""}
                          onChange={e => updateDraftTopic(
                            mi, ti, "difficulty",
                            e.target.value === ""
                              ? null : Number(e.target.value)
                          )}
                        />
                      </div>

                      <div>
                        <label>Estimated hours</label>
                        <input
                          type="number"
                          min="0.1"
                          step="0.1"
                          value={topic.estimated_hours ?? ""}
                          onChange={e => updateDraftTopic(
                            mi, ti, "estimated_hours",
                            e.target.value === ""
                              ? null : Number(e.target.value)
                          )}
                        />
                      </div>
                    </div>
                  ))}
                </div>
              ))}

              <div className="button-group">
                <button
                  className="btn primary"
                  onClick={saveSyllabus}
                  disabled={busy}
                >
                  <Save size={17} /> Save syllabus
                </button>

                <button
                  className="btn secondary"
                  onClick={() => setDraft(null)}
                  disabled={busy}
                >
                  Cancel
                </button>
              </div>
            </section>
          )}

          <section className="panel workspace-section">
            <div className="section-row">
              <h3>Saved syllabus and topic progress</h3>

              {!!current.modules?.length && (
                <button
                  className="btn secondary"
                  onClick={editExistingSyllabus}
                  disabled={busy}
                >
                  <Pencil size={16} /> Edit syllabus
                </button>
              )}
            </div>

            {!current.modules?.length && (
              <div className="empty-state">
                Extract and save your syllabus first.
              </div>
            )}

            {current.modules?.map(module => (
              <details
                className="module-block"
                key={module.module_id}
                open
              >
                <summary>
                  <strong>{module.module_name}</strong>
                  <ChevronDown size={18} />
                </summary>

                {module.topics?.map(topic => (
                  <div
                    className="topic-row"
                    key={topic.topic_id}
                  >
                    <div className="grow">
                      <strong>{topic.topic_name}</strong>

                      <p className="muted">
                        Difficulty: {topic.difficulty ?? "Not set"}
                        {" · "}
                        Estimated hours: {topic.estimated_hours ?? "Not set"}
                      </p>

                      {!!topic.subtopics?.length && (
                        <p className="muted">
                          {topic.subtopics.join(" · ")}
                        </p>
                      )}

                      <div className="progress-track">
                        <div style={{
                          width: `${topic.completion || 0}%`
                        }} />
                      </div>
                    </div>

                    <select
                      className="completion-select"
                      value={topic.completion || 0}
                      disabled={busy}
                      onChange={e => updateCompletion(
                        topic.topic_id, e.target.value
                      )}
                    >
                      {[...new Set([
                        0, 25, 50, 75, 100,
                        topic.completion || 0
                      ])].sort((a,b) => a-b).map(value => (
                        <option key={value} value={value}>
                          {value}%
                        </option>
                      ))}
                    </select>
                  </div>
                ))}
              </details>
            ))}
          </section>
        </>
      )}
    </>
  );
}
