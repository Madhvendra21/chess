import { api } from "./client";

export interface LiveStartRequest {
  session_id?: string;
  target_fps?: number;
  fen_stability_threshold?: number;
  move_confirmation_frames?: number;
}

export interface LiveStartResponse {
  session_id: string;
  status: string;
  message: string;
}

export interface LiveFrameRequest {
  session_id: string;
  frame_data: string; // Base64 encoded frame
  timestamp?: number;
}

export interface LiveFrameResponse {
  session_id: string;
  fen: string | null;
  fen_confidence: number;
  last_move: string | null;
  moves_count: number;
  processing_time_ms: number;
}

export interface LiveStateResponse {
  session_id: string;
  current_fen: string | null;
  moves: string[];
  pgn: string | null;
  is_active: boolean;
  frames_processed: number;
}

export interface LiveStopRequest {
  session_id: string;
}

export interface LiveStopResponse {
  session_id: string;
  status: string;
  pgn: string | null;
  moves: string[];
  message: string;
}

// Start a live detection session
export const startLiveDetection = async (data: LiveStartRequest): Promise<LiveStartResponse> => {
  const response = await api.post<LiveStartResponse>("/vision/live/start", data);
  return response.data;
};

// Process a frame from the live camera feed
export const processLiveFrame = async (data: LiveFrameRequest): Promise<LiveFrameResponse> => {
  const response = await api.post<LiveFrameResponse>("/vision/live/frame", data);
  return response.data;
};

// Get the current state of a live detection session
export const getLiveState = async (sessionId: string): Promise<LiveStateResponse> => {
  const response = await api.get<LiveStateResponse>(`/vision/live/state/${sessionId}`);
  return response.data;
};

// Stop a live detection session
export const stopLiveDetection = async (data: LiveStopRequest): Promise<LiveStopResponse> => {
  const response = await api.post<LiveStopResponse>("/vision/live/stop", data);
  return response.data;
};

// Helper function to convert canvas to base64
export const canvasToBase64 = (canvas: HTMLCanvasElement): string => {
  return canvas.toDataURL("image/jpeg", 0.8).split(",")[1];
};

// Helper function to capture video frame to canvas
export const captureVideoFrame = (video: HTMLVideoElement, canvas: HTMLCanvasElement): string => {
  const ctx = canvas.getContext("2d");
  if (!ctx) throw new Error("Could not get canvas context");

  // Set canvas size to match video
  canvas.width = video.videoWidth;
  canvas.height = video.videoHeight;

  // Draw video frame to canvas
  ctx.drawImage(video, 0, 0, canvas.width, canvas.height);

  // Return base64 encoded image
  return canvasToBase64(canvas);
};