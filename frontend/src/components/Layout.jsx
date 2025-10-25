import { Outlet, Link, useNavigate } from "react-router-dom";
import { useAuth } from "../contexts/AuthContext";
import { LogOut, User, FileText, Home } from "lucide-react";

export default function Layout() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = async () => {
    await logout();
    navigate("/login");
  };

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Navigation */}
      <nav className="bg-white shadow-md">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between h-16">
            <div className="flex items-center">
              <h1 className="text-2xl font-bold text-primary-600">
                AI Proctoring System
              </h1>
            </div>

            <div className="flex items-center space-x-6">
              <Link
                to="/"
                className="flex items-center space-x-2 text-gray-700 hover:text-primary-600 transition"
              >
                <Home size={20} />
                <span>Dashboard</span>
              </Link>

              <Link
                to="/exams"
                className="flex items-center space-x-2 text-gray-700 hover:text-primary-600 transition"
              >
                <FileText size={20} />
                <span>Exams</span>
              </Link>

              <Link
                to="/profile"
                className="flex items-center space-x-2 text-gray-700 hover:text-primary-600 transition"
              >
                <User size={20} />
                <span>{user?.full_name || user?.username}</span>
              </Link>

              <button
                onClick={handleLogout}
                className="flex items-center space-x-2 text-gray-700 hover:text-red-600 transition"
              >
                <LogOut size={20} />
                <span>Logout</span>
              </button>
            </div>
          </div>
        </div>
      </nav>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <Outlet />
      </main>

      {/* Footer */}
      <footer className="bg-white border-t mt-12">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <p className="text-center text-gray-600">
            © 2025 AI Proctoring System. All rights reserved.
          </p>
        </div>
      </footer>
    </div>
  );
}
