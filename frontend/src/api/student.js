
import api from "./client";

const base = (id) => `/students/${id}`;

export const studentApi = {
  async profile(id) {
    return (await api.get(base(id))).data;
  },

  async updateProfile(id, payload) {
    return (await api.put(base(id), payload)).data;
  },

  async sessions(id) {
    return (
      await api.get(`${base(id)}/study-sessions`)
    ).data;
  },

  async logSession(id, payload) {
    return (
      await api.post(`${base(id)}/study-sessions`, payload)
    ).data;
  },

  async deleteSession(id, sessionId) {
    return (
      await api.delete(
        `${base(id)}/study-sessions/${sessionId}`
      )
    ).data;
  },

  async activity(id) {
    return (
      await api.get(`${base(id)}/study-sessions/activity`)
    ).data;
  },

  async analytics(id) {
    return (
      await api.get(`${base(id)}/analytics`)
    ).data;
  },

  async progressHistory(id, startDate, endDate) {
    return (
      await api.get(`${base(id)}/progress/history`, {
        params: {
          start_date: startDate,
          end_date: endDate,
        },
      })
    ).data;
  },

  async snapshot(id) {
    return (
      await api.post(`${base(id)}/progress/snapshot`)
    ).data;
  },

  async timetables(id) {
    return (
      await api.get(`${base(id)}/timetables`)
    ).data;
  },

  async performance(id, timetableId, startDate, endDate) {
    return (
      await api.get(
        `${base(id)}/progress/performance/${timetableId}`,
        {
          params: {
            start_date: startDate,
            end_date: endDate,
          },
        }
      )
    ).data;
  },

  async preferences(id) {
    return (
      await api.get(`${base(id)}/preferences`)
    ).data;
  },

  async updatePreferences(id, payload) {
    return (
      await api.put(`${base(id)}/preferences`, payload)
    ).data;
  },

  async resetPreferences(id) {
    return (
      await api.post(`${base(id)}/preferences/reset`)
    ).data;
  },

  async reminders(id) {
    return (
      await api.get(`${base(id)}/reminders`)
    ).data;
  },
};

export function localDate(date = new Date()) {
  const year = date.getFullYear();
  const month = String(date.getMonth() + 1).padStart(2, "0");
  const day = String(date.getDate()).padStart(2, "0");

  return `${year}-${month}-${day}`;
}

export function asList(data, ...keys) {
  if (Array.isArray(data)) return data;

  for (const key of keys) {
    if (Array.isArray(data?.[key])) {
      return data[key];
    }
  }

  return [];
}
