import { useState, useEffect, useRef } from "react";
import { useParams, useNavigate } from "react-router-dom";
import Webcam from "react-webcam";

export default function ExamRoom() {
  const { examId } = useParams();
  const [session, setSession] = useState(null);
  const [questions, setQuestions] = useState([]);
  const [currentQuestion, setCurrentQuestion] = useState(0);
  const [answers, setAnswers] = useState({});
  const [timeRemaining, setTimeRemaining] = useState(0);
  const [warnings, setWarnings] = useState([]);
  const webcamRef = useRef(null);
  const navigate = useNavigate();

  useEffect(() => {
    // Initialize exam session
    // Set up webcam monitoring
    // Set up WebSocket connection
    // Set up browser security
    setupExam();
    return () => {
      // Cleanup
    };
  }, [examId]);

  const setupExam = async () => {
    // Request fullscreen
    document.documentElement.requestFullscreen();

    // Disable right-click
    document.addEventListener("contextmenu", preventDefaultAction);

    // Block keyboard shortcuts
    document.addEventListener("keydown", blockShortcuts);

    // Detect tab switching
    document.addEventListener("visibilitychange", handleVisibilityChange);

    // Detect window blur
    window.addEventListener("blur", handleWindowBlur);
  };

  const preventDefaultAction = (e) => {
    e.preventDefault();
  };

  const blockShortcuts = (e) => {
    // Block Ctrl+C, Ctrl+V, Alt+Tab, etc.
    if (
      (e.ctrlKey && (e.key === "c" || e.key === "v" || e.key === "x")) ||
      e.key === "F12" ||
      (e.ctrlKey && e.shiftKey && e.key === "I")
    ) {
      e.preventDefault();
    }
  };

  const handleVisibilityChange = () => {
    if (document.hidden) {
      // Tab switched
      setWarnings((prev) => [...prev, "Tab switching detected"]);
    }
  };

  const handleWindowBlur = () => {
    // Window lost focus
    setWarnings((prev) => [...prev, "Window lost focus"]);
  };

  return (
    <div className="fullscreen-mode min-h-screen bg-white p-8 no-select">
      {/* Header with timer and warnings */}
      <div className="fixed top-0 left-0 right-0 bg-white shadow-md p-4 flex justify-between items-center z-10">
        <div>
          <h2 className="text-xl font-bold">Exam in Progress</h2>
          <p className="text-sm text-gray-600">
            Question {currentQuestion + 1} of {questions.length}
          </p>
        </div>
        <div className="flex items-center space-x-6">
          <div className="text-right">
            <p className="text-sm text-gray-600">Time Remaining</p>
            <p className="text-2xl font-bold text-primary-600">
              {Math.floor(timeRemaining / 60)}:
              {(timeRemaining % 60).toString().padStart(2, "0")}
            </p>
          </div>
          <div className="text-right">
            <p className="text-sm text-gray-600">Warnings</p>
            <p className="text-2xl font-bold text-red-600">{warnings.length}</p>
          </div>
        </div>
      </div>

      {/* Webcam preview (small corner) */}
      <div className="fixed bottom-4 right-4 w-48 h-36 rounded-lg overflow-hidden shadow-lg z-20 border-2 border-primary-500">
        <Webcam
          ref={webcamRef}
          audio={false}
          screenshotFormat="image/jpeg"
          className="w-full h-full object-cover"
        />
        <div className="absolute bottom-2 left-2 bg-red-600 text-white text-xs px-2 py-1 rounded">
          LIVE
        </div>
      </div>

      {/* Main exam content */}
      <div className="mt-24 max-w-4xl mx-auto">
        <div className="card">
          <h3 className="text-lg font-semibold mb-4">
            Question {currentQuestion + 1}
          </h3>
          <p className="text-gray-800 mb-6">
            This is where the question would be displayed with answer options
          </p>

          {/* Answer options would go here */}

          <div className="flex justify-between mt-8">
            <button
              onClick={() =>
                setCurrentQuestion((prev) => Math.max(0, prev - 1))
              }
              disabled={currentQuestion === 0}
              className="btn btn-secondary"
            >
              Previous
            </button>
            <button
              onClick={() =>
                setCurrentQuestion((prev) =>
                  Math.min(questions.length - 1, prev + 1)
                )
              }
              disabled={currentQuestion === questions.length - 1}
              className="btn btn-primary"
            >
              Next
            </button>
          </div>
        </div>

        {/* Submit button */}
        <div className="mt-8 text-center">
          <button className="btn btn-danger px-12 py-3 text-lg">
            Submit Exam
          </button>
        </div>
      </div>
    </div>
  );
}
