
import { useEffect, useRef, useState } from "react";
import {
  Bot, Send, Upload, FileText,
  Trash2, User, Sparkles, Plus
} from "lucide-react";

import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

import { aiApi, displayText } from "../api/ai";
import { getError } from "../api/client";
import { useAuth } from "../context/AuthContext";

export default function Assistant() {
  const { student } = useAuth();
  const id = student._id;
  const subjects = student.subjects || [];

  const [subjectId, setSubjectId] = useState("");
  const [documentId, setDocumentId] = useState("");
  const [documents, setDocuments] = useState([]);

  const [title, setTitle] = useState("");
  const [file, setFile] = useState(null);
  const [text, setText] = useState("");

  const [question, setQuestion] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const bottom = useRef(null);
  const fileInput = useRef(null);

  const [messages, setMessages] = useState([
    {
      role: "assistant",
      content:
        "Hello! I am your AI Study Assistant. Upload your study material or select a subject and ask me an academic question.",
    },
  ]);

  async function loadDocuments() {
    const data = await aiApi.documents(id);

    setDocuments(
      data.documents ||
      (Array.isArray(data) ? data : [])
    );
  }

  useEffect(() => {
    loadDocuments().catch(e => setError(getError(e)));
  }, [id]);

  useEffect(() => {
    bottom.current?.scrollIntoView({
      behavior: "smooth"
    });
  }, [messages, busy]);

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

  function upload(e) {
    e.preventDefault();

    run(async () => {
      if (!title.trim()) {
        throw new Error("Enter a document title.");
      }

      if (file) {
        await aiApi.uploadDocument(
          id, title.trim(), file, subjectId
        );
      } else {
        if (text.trim().length < 20) {
          throw new Error(
            "Enter at least 20 characters of study material."
          );
        }

        await aiApi.addDocument(id, {
          title: title.trim(),
          subject_id: subjectId || null,
          text: text.trim(),
        });
      }

      setTitle("");
      setFile(null);
      setText("");

      if (fileInput.current) {
        fileInput.current.value = "";
      }

      await loadDocuments();
      setSuccess("Study material uploaded successfully.");
    });
  }

  function removeDocument(doc) {
    const docId = doc._id || doc.document_id;

    if (!window.confirm(`Delete ${doc.title}?`)) return;

    run(async () => {
      await aiApi.deleteDocument(id, docId);

      if (documentId === docId) {
        setDocumentId("");
      }

      await loadDocuments();
      setSuccess("Document deleted.");
    });
  }

  function ask(e) {
    e.preventDefault();

    const input = question.trim();

    if (input.length < 2 || busy) return;

    setMessages(old => [
      ...old,
      { role: "user", content: input }
    ]);

    setQuestion("");

    run(async () => {
      const data = await aiApi.chat(id, {
        question: input,
        subject_id: subjectId || null,
        document_id: documentId || null,
        top_k: 5,
      });

      const answer =
        data.answer ??
        data.response ??
        data.message ??
        data;

      setMessages(old => [
        ...old,
        {
          role: "assistant",
          content: displayText(answer),
          sources: data.sources || data.citations || [],
        }
      ]);
    });
  }

  const visibleDocuments = documents.filter(doc =>
    !subjectId ||
    !doc.subject_id ||
    doc.subject_id === subjectId
  );

  return (
    <>
      <div className="page-heading">
        <div>
          <h1>AI Study Assistant</h1>
          <p>Learn from your own syllabus and study material.</p>
        </div>
        <Bot size={32} color="#6366f1" />
      </div>

      {error && <div className="error-box">{error}</div>}
      {success && <div className="success-box">{success}</div>}

      <div className="ai-layout">
        <aside>
          <section className="panel">
            <h3>Study context</h3>

            <label>Subject</label>
            <select
              value={subjectId}
              disabled={busy}
              onChange={e => {
                setSubjectId(e.target.value);
                setDocumentId("");
              }}
            >
              <option value="">All subjects</option>
              {subjects.map(subject => (
                <option
                  key={subject.subject_id}
                  value={subject.subject_id}
                >
                  {subject.subject_name}
                </option>
              ))}
            </select>

            <label>Reference document</label>
            <select
              value={documentId}
              disabled={busy}
              onChange={e => setDocumentId(e.target.value)}
            >
              <option value="">All relevant documents</option>

              {visibleDocuments.map(doc => (
                <option
                  key={doc._id || doc.document_id}
                  value={doc._id || doc.document_id}
                >
                  {doc.title}
                </option>
              ))}
            </select>
          </section>

          <section className="panel workspace-section">
            <h3>Upload study material</h3>

            <form onSubmit={upload}>
              <label>Document title</label>

              <input
                value={title}
                maxLength={200}
                onChange={e => setTitle(e.target.value)}
                placeholder="Enter document title"
                required
              />

              <label>Upload PDF</label>

              <input
                ref={fileInput}
                type="file"
                accept=".pdf,application/pdf"
                onChange={e =>
                  setFile(e.target.files[0] || null)
                }
              />

              <label>Or paste study material</label>

              <textarea
                rows={5}
                maxLength={50000}
                value={text}
                onChange={e => setText(e.target.value)}
                placeholder="Paste your notes here..."
              />

              <p className="muted">
                If a PDF is selected, it takes priority.
              </p>

              <button
                className="btn primary full-width"
                disabled={busy}
              >
                <Upload size={17} />
                Upload document
              </button>
            </form>
          </section>

          <section className="panel">
            <h3>My documents ({documents.length})</h3>

            {!documents.length && (
              <p className="muted">No documents uploaded.</p>
            )}

            {documents.map(doc => (
              <div
                className="list-row"
                key={doc._id || doc.document_id}
              >
                <FileText size={20} color="#6366f1" />

                <div className="grow">
                  <strong>{doc.title}</strong>
                  <p className="muted">
                    {doc.chunk_count ?? doc.total_chunks ?? ""}
                    {" chunks"}
                  </p>
                </div>

                <button
                  className="icon-button"
                  disabled={busy}
                  onClick={() => removeDocument(doc)}
                >
                  <Trash2 size={17} />
                </button>
              </div>
            ))}
          </section>
        </aside>

        <section className="panel chat-panel">
          <div className="section-row chat-header">
            <div className="button-group">
              <div className="stat-icon purple">
                <Bot size={23} />
              </div>

              <div>
                <h3>Smart Study AI</h3>
                <small className="muted">
                  Gemini · Retrieval-Augmented Generation
                </small>
              </div>
            </div>

            <button
              className="btn secondary"
              disabled={busy}
              onClick={() => setMessages([])}
            >
              <Plus size={17} /> New chat
            </button>
          </div>

          <div className="chat-messages">
            {messages.map((message, index) => (
              <div
                key={index}
                className={`chat-row ${message.role}`}
              >
                <div className="chat-avatar">
                  {message.role === "user"
                    ? <User size={19} />
                    : <Bot size={19} />}
                </div>

                <div className="chat-bubble">
                  <ReactMarkdown remarkPlugins={[remarkGfm]}>
                    {message.content}
                  </ReactMarkdown>

                  {!!message.sources?.length && (
                    <details className="source-block">
                      <summary>Reference sources</summary>

                      {message.sources.map((source, i) => (
                        <p key={i}>
                          {displayText(source)}
                        </p>
                      ))}
                    </details>
                  )}
                </div>
              </div>
            ))}

            {busy && (
              <div className="ai-loading">
                <Sparkles size={18} />
                Processing your request...
              </div>
            )}

            <div ref={bottom} />
          </div>

          <form className="chat-input" onSubmit={ask}>
            <textarea
              rows={2}
              maxLength={2000}
              value={question}
              onChange={e => setQuestion(e.target.value)}
              placeholder="Ask me an academic question..."
              disabled={busy}
              onKeyDown={e => {
                if (e.key === "Enter" && !e.shiftKey) {
                  e.preventDefault();
                  ask(e);
                }
              }}
            />

            <button
              className="btn primary"
              disabled={busy || question.trim().length < 2}
            >
              <Send size={20} />
            </button>
          </form>

          <p className="disclaimer">
            AI responses may contain mistakes. Verify important
            information against your original study material.
          </p>
        </section>
      </div>
    </>
  );
}
