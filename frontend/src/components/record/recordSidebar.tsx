import { useState, useEffect, useRef } from "react";
import { CornersButton, Sidebar, RecordButton, FenButton, DeviceButton } from "../common";
import StopButton from "../common/stopButton";
import PlayerSelect from "../common/playerSelect";
import { SetBoolean, SetStringArray } from "../../types";
import { gameSelect, makePgn } from "../../slices/gameSlice";
import { startGame, sendHeartbeat } from "../../api/games";
import { v4 as uuidv4 } from "uuid";

interface Player { PlayerID: number; FullName: string; ELO: number; }

const RecordSidebar = ({
  piecesModelRef, xcornersModelRef, videoRef, canvasRef,
  sidebarRef, playing, setPlaying, text, setText, cornersRef,
}: {
  piecesModelRef: any; xcornersModelRef: any;
  videoRef: any; canvasRef: any; sidebarRef: any;
  playing: boolean; setPlaying: SetBoolean;
  text: string[]; setText: SetStringArray;
  cornersRef: any;
}) => {
  const [whitePlayer, setWhitePlayer] = useState<Player | null>(null);
  const [blackPlayer, setBlackPlayer] = useState<Player | null>(null);
  const sessionIdRef = useRef<string>(uuidv4());
  const heartbeatRef = useRef<ReturnType<typeof setInterval> | null>(null);
  const game = gameSelect();

  const inputStyle = { display: playing ? "none" : "inline-block" };

  // ── Register session when Play is pressed ──────────────────────
  const handlePlayToggle = async () => {
    if (!playing) {
      // Starting
      if (!whitePlayer || !blackPlayer) {
        setText(["Please select both players first"]);
        return;
      }
      sessionIdRef.current = uuidv4();
      try {
        await startGame({
          white_player_id: whitePlayer.PlayerID,
          black_player_id: blackPlayer.PlayerID,
          session_id: sessionIdRef.current,
        });
      } catch (err) {
        console.error("Failed to register session:", err);
      }
    }
    setPlaying(prev => !prev);
  };

  // ── Heartbeat loop while playing ──────────────────────────────
  useEffect(() => {
    if (playing && whitePlayer && blackPlayer) {
      heartbeatRef.current = setInterval(async () => {
        try {
          const pgn = makePgn(game);
          const result = await sendHeartbeat({
            session_id: sessionIdRef.current,
            current_fen: game.fen,
            pgn,
            white_player_id: whitePlayer.PlayerID,
            black_player_id: blackPlayer.PlayerID,
          });

          if (result.ended) {
            // Auto game-end detected
            clearInterval(heartbeatRef.current!);
            setPlaying(false);
            setText([
              `Game over — ${result.reason}`,
              "Analysis running, email on its way!"
            ]);
          }
        } catch (err) {
          console.error("Heartbeat error:", err);
        }
      }, 1000);
    } else {
      if (heartbeatRef.current) {
        clearInterval(heartbeatRef.current);
        heartbeatRef.current = null;
      }
    }

    return () => {
      if (heartbeatRef.current) clearInterval(heartbeatRef.current);
    };
  }, [playing, game.fen, game.moves]);

  return (
    <Sidebar sidebarRef={sidebarRef} playing={playing} text={text} setText={setText}>
      <li className="my-1" style={inputStyle}>
        <DeviceButton videoRef={videoRef} />
      </li>
      <li className="my-1" style={inputStyle}>
        <PlayerSelect
          label="White"
          onSelect={setWhitePlayer}
          excludeId={blackPlayer?.PlayerID}
        />
      </li>
      <li className="my-1" style={inputStyle}>
        <PlayerSelect
          label="Black"
          onSelect={setBlackPlayer}
          excludeId={whitePlayer?.PlayerID}
        />
      </li>
      <li className="my-1" style={inputStyle}>
        <CornersButton
          piecesModelRef={piecesModelRef}
          xcornersModelRef={xcornersModelRef}
          videoRef={videoRef}
          canvasRef={canvasRef}
          setText={setText}
        />
      </li>
      <li className="my-1" style={inputStyle}>
        <FenButton
          piecesModelRef={piecesModelRef}
          videoRef={videoRef}
          canvasRef={canvasRef}
          setText={setText}
          cornersRef={cornersRef}
        />
      </li>
      <li className="my-1">
        <div className="btn-group w-100" role="group">
          <button
            className="btn btn-dark btn-sm btn-outline-light w-100"
            onClick={handlePlayToggle}
          >
            {playing ? "⏸" : "▶"}
          </button>
          <StopButton
            setPlaying={setPlaying}
            setText={setText}
            whitePlayerId={whitePlayer?.PlayerID ?? null}
            blackPlayerId={blackPlayer?.PlayerID ?? null}
            sessionId={sessionIdRef.current}
          />
        </div>
      </li>
    </Sidebar>
  );
};

export default RecordSidebar;