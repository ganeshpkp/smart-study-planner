
import {
  BrowserRouter,
  Routes,
  Route,
  Navigate,
} from "react-router-dom";

import { AuthProvider } from "./context/AuthContext";

import ProtectedRoute from "./components/ProtectedRoute";
import Layout from "./components/Layout";

import Landing from "./pages/Landing";
import Login from "./pages/Login";
import Register from "./pages/Register";
import Onboarding from "./pages/Onboarding";
import Dashboard from "./pages/Dashboard";

import Subjects from "./pages/Subjects";
import Timetable from "./pages/Timetable";
import Assistant from "./pages/Assistant";
import Notes from "./pages/Notes";
import Quizzes from "./pages/Quizzes";

import Study from "./pages/Study";
import Analytics from "./pages/Analytics";
import Settings from "./pages/Settings";

export default function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <Routes>
          <Route path="/" element={<Landing />} />
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />

          <Route
            element={
              <ProtectedRoute requireProfile={false} />
            }
          >
            <Route
              path="/onboarding"
              element={<Onboarding />}
            />
          </Route>

          <Route element={<ProtectedRoute />}>
            <Route element={<Layout />}>
              <Route
                path="/dashboard"
                element={<Dashboard />}
              />

              <Route
                path="/subjects"
                element={<Subjects />}
              />

              <Route
                path="/timetable"
                element={<Timetable />}
              />

              <Route
                path="/assistant"
                element={<Assistant />}
              />

              <Route
                path="/notes"
                element={<Notes />}
              />

              <Route
                path="/quizzes"
                element={<Quizzes />}
              />

              <Route
                path="/study"
                element={<Study />}
              />

              <Route
                path="/analytics"
                element={<Analytics />}
              />

              <Route
                path="/settings"
                element={<Settings />}
              />
            </Route>
          </Route>

          <Route
            path="*"
            element={<Navigate to="/" />}
          />
        </Routes>
      </AuthProvider>
    </BrowserRouter>
  );
}
