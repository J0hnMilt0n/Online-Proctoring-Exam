import {
  BrowserRouter as Router,
  Routes,
  Route,
  Navigate,
} from "react-router-dom";
import { AuthProvider } from "./contexts/AuthContext";
import { useAuth } from "./contexts/AuthContext";

// Pages
import Login from "./pages/Login";
import Register from "./pages/Register";
import Dashboard from "./pages/Dashboard";
import VerifyID from "./pages/VerifyID";
import VerifyFace from "./pages/VerifyFace";
import ExamList from "./pages/ExamList";
import ExamRoom from "./pages/ExamRoom";
import Results from "./pages/Results";
import Profile from "./pages/Profile";

// Components
import Layout from "./components/Layout";

function PrivateRoute({ children }) {
  const { isAuthenticated } = useAuth();
  return isAuthenticated ? children : <Navigate to="/login" />;
}

function App() {
  return (
    <AuthProvider>
      <Router>
        <Routes>
          {/* Public Routes */}
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />

          {/* Private Routes */}
          <Route
            path="/"
            element={
              <PrivateRoute>
                <Layout />
              </PrivateRoute>
            }
          >
            <Route index element={<Dashboard />} />
            <Route path="verify-id" element={<VerifyID />} />
            <Route path="verify-face" element={<VerifyFace />} />
            <Route path="exams" element={<ExamList />} />
            <Route path="exam/:examId" element={<ExamRoom />} />
            <Route path="results/:sessionId" element={<Results />} />
            <Route path="profile" element={<Profile />} />
          </Route>
        </Routes>
      </Router>
    </AuthProvider>
  );
}

export default App;
