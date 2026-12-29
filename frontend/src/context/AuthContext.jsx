
import {
  createContext,
  useContext,
  useEffect,
  useState,
} from "react";

import api from "../api/client";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [student, setStudent] = useState(null);
  const [loading, setLoading] = useState(true);

  async function refreshStudent() {
    try {
      const response = await api.get("/students/me");
      setStudent(response.data.student);
      return response.data.student;
    } catch (error) {
      if (error.response?.status === 404) {
        setStudent(null);
        return null;
      }

      throw error;
    }
  }

  async function loadAccount() {
    const response = await api.get("/auth/me");

    setUser(response.data.user || response.data);

    return await refreshStudent();
  }

  useEffect(() => {
    async function initialize() {
      try {
        if (sessionStorage.getItem("access_token")) {
          await loadAccount();
        }
      } catch {
        sessionStorage.removeItem("access_token");
        setUser(null);
        setStudent(null);
      } finally {
        setLoading(false);
      }
    }

    initialize();
  }, []);

  async function login(email, password) {
    const form = new URLSearchParams();

    form.append("username", email);
    form.append("password", password);

    const response = await api.post("/auth/login", form, {
      headers: {
        "Content-Type": "application/x-www-form-urlencoded",
      },
    });

    sessionStorage.setItem(
      "access_token",
      response.data.access_token
    );

    return await loadAccount();
  }

  async function register(data) {
    await api.post("/auth/register", data);
    return await login(data.email, data.password);
  }

  function logout() {
    sessionStorage.removeItem("access_token");
    setUser(null);
    setStudent(null);
  }

  return (
    <AuthContext.Provider
      value={{
        user,
        student,
        loading,
        login,
        register,
        logout,
        refreshStudent,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  return useContext(AuthContext);
}
