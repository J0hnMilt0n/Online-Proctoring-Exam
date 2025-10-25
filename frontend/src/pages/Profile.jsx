import { useAuth } from "../contexts/AuthContext";

export default function Profile() {
  const { user } = useAuth();

  return (
    <div className="max-w-4xl mx-auto">
      <h1 className="text-3xl font-bold mb-6">My Profile</h1>

      <div className="card">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div>
            <p className="text-sm text-gray-600">Username</p>
            <p className="font-semibold">{user?.username}</p>
          </div>
          <div>
            <p className="text-sm text-gray-600">Email</p>
            <p className="font-semibold">{user?.email}</p>
          </div>
          <div>
            <p className="text-sm text-gray-600">Full Name</p>
            <p className="font-semibold">{user?.full_name}</p>
          </div>
          <div>
            <p className="text-sm text-gray-600">Student ID</p>
            <p className="font-semibold">{user?.student_id || "N/A"}</p>
          </div>
          <div>
            <p className="text-sm text-gray-600">Institution</p>
            <p className="font-semibold">{user?.institution || "N/A"}</p>
          </div>
          <div>
            <p className="text-sm text-gray-600">Department</p>
            <p className="font-semibold">{user?.department || "N/A"}</p>
          </div>
        </div>

        <div className="mt-6 pt-6 border-t">
          <h3 className="font-semibold mb-4">Verification Status</h3>
          <div className="space-y-2">
            <div className="flex items-center justify-between">
              <span>ID Verified</span>
              <span
                className={
                  user?.id_verified ? "text-green-600" : "text-red-600"
                }
              >
                {user?.id_verified ? "✓ Yes" : "✗ No"}
              </span>
            </div>
            <div className="flex items-center justify-between">
              <span>Face Verified</span>
              <span
                className={
                  user?.face_verified ? "text-green-600" : "text-red-600"
                }
              >
                {user?.face_verified ? "✓ Yes" : "✗ No"}
              </span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
