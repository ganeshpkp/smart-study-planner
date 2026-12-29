
import api from "./client";

const base = (id) => `/students/${id}/ai`;

export const aiApi = {
  async documents(id) {
    return (await api.get(`${base(id)}/documents`)).data;
  },

  async uploadDocument(id, title, file, subjectId) {
    const data = new FormData();

    data.append("title", title);
    data.append("file", file);

    if (subjectId) {
      data.append("subject_id", subjectId);
    }

    return (
      await api.post(`${base(id)}/documents/upload`, data, {
        timeout: 180000,
      })
    ).data;
  },

  async addDocument(id, payload) {
    return (
      await api.post(`${base(id)}/documents`, payload, {
        timeout: 180000,
      })
    ).data;
  },

  async deleteDocument(id, documentId) {
    return (
      await api.delete(`${base(id)}/documents/${documentId}`)
    ).data;
  },

  async chat(id, payload) {
    return (
      await api.post(`${base(id)}/chat`, payload, {
        timeout: 180000,
      })
    ).data;
  },

  async notes(id, payload) {
    return (
      await api.post(`${base(id)}/notes`, payload, {
        timeout: 180000,
      })
    ).data;
  },

  async generateQuiz(id, payload) {
    return (
      await api.post(`${base(id)}/quizzes/generate`, payload, {
        timeout: 180000,
      })
    ).data;
  },

  async quizzes(id) {
    return (await api.get(`${base(id)}/quizzes`)).data;
  },

  async quiz(id, quizId) {
    return (
      await api.get(`${base(id)}/quizzes/${quizId}`)
    ).data;
  },

  async submitQuiz(id, quizId, answers) {
    return (
      await api.post(`${base(id)}/quizzes/${quizId}/submit`, {
        answers,
      })
    ).data;
  },

  async history(id) {
    return (
      await api.get(`${base(id)}/quizzes/history`)
    ).data;
  },

  async weakTopics(id) {
    return (
      await api.get(`${base(id)}/quizzes/weak-topics`)
    ).data;
  },
};

export function displayText(value) {
  if (value == null) return "";
  if (typeof value === "string") return value;
  return JSON.stringify(value, null, 2);
}
