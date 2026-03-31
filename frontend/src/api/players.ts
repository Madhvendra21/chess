import { api } from "./client";
export const getPlayers = () => api.get("/players").then(r => r.data);
export const getPlayer = (id: number) => api.get(`/players/${id}`).then(r => r.data);
export const createPlayer = (data: { full_name: string; email?: string }) => api.post("/players", data).then(r => r.data);
