
import { useEffect, useState } from "react";
import {
  NotebookPen, Sparkles, Download, Copy
} from "lucide-react";

import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

import { aiApi, displayText } from "../api/ai";
import { getError } from "../api/client";
import { useAuth } from "../context/AuthContext";

export default function Notes() {
  const { student } = useAuth();
  const id = student._id;
  const subjects = student.subjects || [];

  const [subjectId, setSubjectId] = useState("");
  const [documentId, setDocumentId] = useState("");
  const [documents, setDocuments] = useState([]);

  const [topic, setTopic] = useState("");
  const [notesType, setNotesType] = useState("detailed");
  const [notes, setNotes] = useState("");

  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const subject = subjects.find(
    s => s.subject_id === subjectId
  );

  const topics = (subject?.modules || [])
    .flatMap(module => module.topics || []);

  useEffect(() => {
    aiApi.documents(id)
      .then(data => setDocuments(
        data.documents ||
        (Array.isArray(data) ? data : [])
      ))
      .catch(e => setError(getError(e)));
  }, [id]);

  async function generate(e) {
    e.preventDefault();

    setBusy(true);
    setError("");
    setSuccess("");

    try {
      const data = await aiApi.notes(id, {
        topic: topic.trim(),
        subject_id: subjectId || null,
        document_id: documentId || null,
        notes_type: notesType,
      });

      setNotes(displayText(
        data.notes ??
        data.content ??
        data.generated_notes ??
        data
      ));

      setSuccess("Study notes generated successfully.");
    } catch (e) {
      setError(getError(e));
    } finally {
      setBusy(false);
    }
  }

  async function copyNotes() {
    try {
      await navigator.clipboard.writeText(notes);
      setSuccess("Notes copied to clipboard.");
    } catch {
      setError("Unable to copy notes.");
    }
  }

  function downloadNotes() {
    const blob = new Blob([notes], {
      type: "text/markdown;charset=utf-8"
    });

    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");

    link.href = url;
    link.download = "study-notes.md";
    link.click();

    URL.revokeObjectURL(url);
  }

  return (
    <>
      <div className="page-heading">
        <div>
          <h1>AI Notes Generator</h1>
          <p>Create personalized study and revision notes.</p>
        </div>
        <NotebookPen size={32} color="#6366f1" />
      </div>

      {error && <div className="error-box">{error}</div>}
      {success && <div className="success-box">{success}</div>}

      <section className="panel workspace-section">
        <h3>Configure your notes</h3>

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
                list="notes-topics"
                value={topic}
                minLength={2}
                maxLength={500}
                onChange={e => setTopic(e.target.value)}
                placeholder="Select or enter a topic"
                required
              />

              <datalist id="notes-topics">
                {topics.map(t => (
                  <option
                    key={t.topic_id}
                    value={t.topic_name}
                  />
                ))}
              </datalist>
            </div>

            <div>
              <label>Notes format</label>

              <select
                value={notesType}
                onChange={e => setNotesType(e.target.value)}
              >
                <option value="summary">Quick summary</option>
                <option value="detailed">Detailed notes</option>
                <option value="revision">Revision notes</option>
                <option value="exam">Exam preparation</option>
              </select>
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
            {busy ? "Generating notes..." : "Generate AI notes"}
          </button>
        </form>
      </section>

      {busy && (
        <div className="panel ai-loading">
          <Sparkles size={24} />
          Preparing your personalized notes...
        </div>
      )}

      {notes && (
        <section className="panel workspace-section">
          <div className="section-row">
            <h2>Generated study notes</h2>

            <div className="button-group">
              <button
                className="btn secondary"
                onClick={copyNotes}
              >
                <Copy size={17} /> Copy
              </button>

              <button
                className="btn primary"
                onClick={downloadNotes}
              >
                <Download size={17} /> Download
              </button>
            </div>
          </div>

          <div className="markdown-content">
            <ReactMarkdown remarkPlugins={[remarkGfm]}>
              {notes}
            </ReactMarkdown>
          </div>

          <p className="disclaimer">
            AI-generated notes should be checked against
            your syllabus and reference material.
          </p>
        </section>
      )}
    </>
  );
}
