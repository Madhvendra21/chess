import { api } from "./client";
export const startGame = (data: any) => api.post("/games/start", data).then(r => r.data);
export const sendHeartbeat = (data: any) => api.post("/games/heartbeat", data).then(r => r.data);
export const submitGame = (data: any) => api.post("/games/submit", data).then(r => r.data);
export const getGames = (skip = 0, limit = 20) => api.get("/games", { params: { skip, limit } }).then(r => r.data);
export const getGame = (id: number) => api.get(`/games/${id}`).then(r => r.data);
