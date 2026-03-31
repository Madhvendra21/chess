// Stub for lichess utilities
export const postToLichess = async (_pgn: string) => {
  return { url: "https://lichess.org/import" };
};

export const lichessLogin = () => {
  // No-op stub
  console.log("Lichess login requested (stub)");
};

export const lichessLogout = (_dispatch: any) => {
  // No-op stub
  console.log("Lichess logout requested (stub)");
};
