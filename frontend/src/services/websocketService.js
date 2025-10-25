import { io } from "socket.io-client";

const WS_BASE_URL = import.meta.env.VITE_WS_URL || "ws://localhost:8000";

class WebSocketService {
  constructor() {
    this.socket = null;
    this.sessionId = null;
  }

  connect(sessionId) {
    this.sessionId = sessionId;
    const token = localStorage.getItem("access_token");

    this.socket = io(`${WS_BASE_URL}/ws/monitoring/${sessionId}/`, {
      auth: {
        token: token,
      },
      transports: ["websocket"],
    });

    this.socket.on("connect", () => {
      console.log("WebSocket connected");
    });

    this.socket.on("disconnect", () => {
      console.log("WebSocket disconnected");
    });

    this.socket.on("error", (error) => {
      console.error("WebSocket error:", error);
    });

    return this.socket;
  }

  sendFrameData(frameData, frameNumber, audioData = null) {
    if (this.socket && this.socket.connected) {
      this.socket.emit(
        "message",
        JSON.stringify({
          type: "frame_data",
          frame: frameData,
          frame_number: frameNumber,
          audio: audioData,
        })
      );
    }
  }

  sendSecurityEvent(eventType) {
    if (this.socket && this.socket.connected) {
      this.socket.emit(
        "message",
        JSON.stringify({
          type: "security_event",
          event: eventType,
        })
      );
    }
  }

  sendHeartbeat() {
    if (this.socket && this.socket.connected) {
      this.socket.emit(
        "message",
        JSON.stringify({
          type: "heartbeat",
          timestamp: Date.now(),
        })
      );
    }
  }

  onMessage(callback) {
    if (this.socket) {
      this.socket.on("message", callback);
    }
  }

  disconnect() {
    if (this.socket) {
      this.socket.disconnect();
      this.socket = null;
    }
  }
}

export default new WebSocketService();
