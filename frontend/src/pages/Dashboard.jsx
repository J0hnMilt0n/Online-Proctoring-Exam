import { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../contexts/AuthContext";
import {
  CheckCircle,
  XCircle,
  AlertCircle,
  FileText,
  Users,
} from "lucide-react";
import { examService } from "../services/examService";

export default function Dashboard() {
  const { user } = useAuth();
  const [sessions, setSessions] = useState([]);
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();

  useEffect(() => {
    loadSessions();
  }, []);

  const loadSessions = async () => {
    try {
      const data = await examService.getMySessions();
      setSessions(data);
    } catch (error) {
      console.error("Failed to load sessions:", error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-8">
      {/* Welcome Section */}
      <div className="bg-white rounded-lg shadow p-6">
        <h1 className="text-3xl font-bold text-gray-900">
          Welcome, {user?.full_name || user?.username}!
        </h1>
        <p className="mt-2 text-gray-600">
          Your AI-powered online proctoring exam portal
        </p>
      </div>

      {/* Verification Status */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div
          className={`card ${
            user?.id_verified
              ? "border-2 border-green-500"
              : "border-2 border-yellow-500"
          }`}
        >
          <div className="flex items-center justify-between">
            <div>
              <h3 className="text-lg font-semibold">ID Verification</h3>
              <p className="text-sm text-gray-600 mt-1">
                {user?.id_verified ? "Verified" : "Not Verified"}
              </p>
            </div>
            {user?.id_verified ? (
              <CheckCircle className="text-green-500" size={48} />
            ) : (
              <XCircle className="text-yellow-500" size={48} />
            )}
          </div>
          {!user?.id_verified && (
            <button
              onClick={() => navigate("/verify-id")}
              className="mt-4 w-full btn btn-primary"
            >
              Verify ID
            </button>
          )}
        </div>

        <div
          className={`card ${
            user?.face_verified
              ? "border-2 border-green-500"
              : "border-2 border-yellow-500"
          }`}
        >
          <div className="flex items-center justify-between">
            <div>
              <h3 className="text-lg font-semibold">Face Verification</h3>
              <p className="text-sm text-gray-600 mt-1">
                {user?.face_verified ? "Verified" : "Not Verified"}
              </p>
            </div>
            {user?.face_verified ? (
              <CheckCircle className="text-green-500" size={48} />
            ) : (
              <XCircle className="text-yellow-500" size={48} />
            )}
          </div>
          {!user?.face_verified && (
            <button
              onClick={() => navigate("/verify-face")}
              className="mt-4 w-full btn btn-primary"
              disabled={!user?.id_verified}
            >
              {user?.id_verified
                ? "Verify Face"
                : "Complete ID Verification First"}
            </button>
          )}
        </div>
      </div>

      {/* Verification Alert */}
      {!user?.is_fully_verified && (
        <div className="bg-yellow-50 border-l-4 border-yellow-400 p-4">
          <div className="flex">
            <AlertCircle className="text-yellow-400" size={24} />
            <div className="ml-3">
              <p className="text-sm text-yellow-700">
                Please complete ID and Face verification to access exams.
              </p>
            </div>
          </div>
        </div>
      )}

      {/* Quick Actions */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <button
          onClick={() => navigate("/exams")}
          className="card hover:shadow-lg transition-shadow cursor-pointer"
          disabled={!user?.is_fully_verified}
        >
          <FileText className="text-primary-600 mb-4" size={48} />
          <h3 className="text-xl font-semibold mb-2">Available Exams</h3>
          <p className="text-gray-600">Browse and start exams</p>
        </button>

        <button
          onClick={() => navigate("/profile")}
          className="card hover:shadow-lg transition-shadow cursor-pointer"
        >
          <Users className="text-primary-600 mb-4" size={48} />
          <h3 className="text-xl font-semibold mb-2">My Profile</h3>
          <p className="text-gray-600">View and update profile</p>
        </button>

        <div className="card bg-primary-50">
          <h3 className="text-xl font-semibold mb-2">Total Sessions</h3>
          <p className="text-4xl font-bold text-primary-600">
            {sessions.length}
          </p>
        </div>
      </div>

      {/* Recent Sessions */}
      <div className="card">
        <h2 className="text-2xl font-bold mb-4">Recent Exam Sessions</h2>
        {loading ? (
          <p>Loading...</p>
        ) : sessions.length === 0 ? (
          <p className="text-gray-600">No exam sessions yet</p>
        ) : (
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-gray-200">
              <thead>
                <tr>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                    Exam
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                    Status
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                    Score
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                    Warnings
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                    Date
                  </th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-200">
                {sessions.slice(0, 5).map((session) => (
                  <tr key={session.id} className="hover:bg-gray-50">
                    <td className="px-6 py-4 whitespace-nowrap">
                      {session.exam_title}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <span
                        className={`px-2 py-1 text-xs rounded-full ${
                          session.status === "COMPLETED"
                            ? "bg-green-100 text-green-800"
                            : session.status === "IN_PROGRESS"
                            ? "bg-blue-100 text-blue-800"
                            : "bg-red-100 text-red-800"
                        }`}
                      >
                        {session.status}
                      </span>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      {session.total_score
                        ? `${session.percentage.toFixed(1)}%`
                        : "-"}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      {session.warnings_count}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      {new Date(session.created_at).toLocaleDateString()}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}
