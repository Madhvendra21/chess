import { api } from "./client";
export const getLeaderboard = () => api.get("/leaderboard").then(r => r.data);
export const getTournaments = () => api.get("/tournaments").then(r => r.data);
export const getTournament = (id: number) => api.get(`/tournaments/${id}`).then(r => r.data);
export const createTournament = (data: any) => api.post("/tournaments", data).then(r => r.data);
export const addParticipant = (tId: number, playerId: number, seed?: number) => api.post(`/tournaments/${tId}/participants`, { player_id: playerId, seed }).then(r => r.data);
