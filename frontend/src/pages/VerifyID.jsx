import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../contexts/AuthContext";
import { Upload, Loader, CheckCircle } from "lucide-react";
import { authService } from "../services/authService";

export default function VerifyID() {
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState(null);
  const [loading, setLoading] = useState(false);
  const [success, setSuccess] = useState(false);
  const [error, setError] = useState("");

  const { user, updateUser } = useAuth();
  const navigate = useNavigate();

  const handleFileChange = (e) => {
    const selectedFile = e.target.files[0];
    if (selectedFile) {
      setFile(selectedFile);
      setPreview(URL.createObjectURL(selectedFile));
      setError("");
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!file) {
      setError("Please select an ID document");
      return;
    }

    setLoading(true);
    setError("");

    const formData = new FormData();
    formData.append("id_document", file);

    try {
      const response = await authService.verifyID(formData);
      if (response.verified) {
        setSuccess(true);
        updateUser(response.user);
        setTimeout(() => {
          navigate("/verify-face");
        }, 2000);
      } else {
        setError(response.message || "Verification failed");
      }
    } catch (err) {
      setError(err.response?.data?.detail || "Failed to verify ID");
    } finally {
      setLoading(false);
    }
  };

  if (user?.id_verified) {
    return (
      <div className="max-w-2xl mx-auto">
        <div className="card text-center">
          <CheckCircle className="mx-auto text-green-500" size={64} />
          <h2 className="text-2xl font-bold mt-4">ID Already Verified</h2>
          <p className="text-gray-600 mt-2">
            Your ID has been successfully verified.
          </p>
          <button
            onClick={() => navigate("/verify-face")}
            className="mt-6 btn btn-primary"
          >
            Proceed to Face Verification
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-2xl mx-auto">
      <div className="card">
        <h2 className="text-2xl font-bold mb-6">ID Verification</h2>
        <p className="text-gray-600 mb-6">
          Upload a clear photo of your government-issued ID (passport, driver's
          license, etc.)
        </p>

        {success && (
          <div className="bg-green-50 border border-green-200 text-green-700 px-4 py-3 rounded-lg mb-6">
            <div className="flex items-center">
              <CheckCircle size={20} />
              <span className="ml-2">
                ID verified successfully! Redirecting...
              </span>
            </div>
          </div>
        )}

        {error && (
          <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg mb-6">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-6">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Upload ID Document
            </label>
            <div className="flex items-center justify-center w-full">
              <label className="flex flex-col items-center justify-center w-full h-64 border-2 border-gray-300 border-dashed rounded-lg cursor-pointer bg-gray-50 hover:bg-gray-100">
                {preview ? (
                  <img
                    src={preview}
                    alt="ID Preview"
                    className="max-h-full max-w-full object-contain"
                  />
                ) : (
                  <div className="flex flex-col items-center justify-center pt-5 pb-6">
                    <Upload className="text-gray-400 mb-3" size={48} />
                    <p className="mb-2 text-sm text-gray-500">
                      <span className="font-semibold">Click to upload</span> or
                      drag and drop
                    </p>
                    <p className="text-xs text-gray-500">
                      PNG, JPG or PDF (MAX. 10MB)
                    </p>
                  </div>
                )}
                <input
                  type="file"
                  className="hidden"
                  accept="image/*,.pdf"
                  onChange={handleFileChange}
                />
              </label>
            </div>
          </div>

          <div className="bg-blue-50 p-4 rounded-lg">
            <h3 className="font-semibold text-blue-900 mb-2">Requirements:</h3>
            <ul className="list-disc list-inside text-sm text-blue-800 space-y-1">
              <li>ID must be clearly visible and legible</li>
              <li>All four corners of the ID should be visible</li>
              <li>Photo should not be blurry</li>
              <li>Good lighting - no shadows or glare</li>
            </ul>
          </div>

          <div className="flex space-x-4">
            <button
              type="submit"
              disabled={!file || loading}
              className="flex-1 btn btn-primary flex items-center justify-center space-x-2"
            >
              {loading ? (
                <>
                  <Loader className="animate-spin" size={20} />
                  <span>Verifying...</span>
                </>
              ) : (
                <>
                  <Upload size={20} />
                  <span>Verify ID</span>
                </>
              )}
            </button>
            <button
              type="button"
              onClick={() => navigate("/")}
              className="btn btn-secondary"
            >
              Cancel
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
