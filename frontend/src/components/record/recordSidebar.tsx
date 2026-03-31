import { useState, useEffect, useRef } from "react";
import { CornersButton, Sidebar, FenButton, DeviceButton } from "../common";
import StopButton from "../common/stopButton";
import PlayerSelect from "../common/playerSelect";
import { SetBoolean, SetStringArray } from "../../types";
import { gameSelect, makePgn, gameSetFen, gameSetStart, gameResetMoves } from "../../slices/gameSlice";
import { startGame, sendHeartbeat } from "../../api/games";
import {
  startLiveDetection,
  processLiveFrame,
  stopLiveDetection,
  captureVideoFrame,
  LiveFrameResponse
} from "../../api/vision";
import { useDispatch } from "react-redux";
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
  const visionSessionIdRef = useRef<string | null>(null);
  const heartbeatRef = useRef<ReturnType<typeof setInterval> | null>(null);
  const frameIntervalRef = useRef<ReturnType<typeof setInterval> | null>(null);
  const lastFenRef = useRef<string | null>(null);
  const dispatch = useDispatch();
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
        // Start game session
        await startGame({
          white_player_id: whitePlayer.PlayerID,
          black_player_id: blackPlayer.PlayerID,
          session_id: sessionIdRef.current,
        });

        // Start vision detection session
        const visionResponse = await startLiveDetection({
          session_id: sessionIdRef.current,
          target_fps: 2.0,
          fen_stability_threshold: 3,
          move_confirmation_frames: 2
        });
        visionSessionIdRef.current = visionResponse.session_id;
        setText(["Recording started", "Vision session active"]);
      } catch (err) {
        console.error("Failed to start session:", err);
        setText(["Error starting session"]);
        return;
      }
    } else {
      // Stopping - stop vision session
      if (visionSessionIdRef.current) {
        try {
          await stopLiveDetection({ session_id: visionSessionIdRef.current });
          visionSessionIdRef.current = null;
        } catch (err) {
          console.error("Failed to stop vision session:", err);
        }
      }
    }
    setPlaying(prev => !prev);
  };

  // ── Frame processing loop for vision sync ─────────────────────
  const processFrame = async () => {
    if (!videoRef.current || !canvasRef.current || !visionSessionIdRef.current) {
      return;
    }

    try {
      // Capture frame from video
      const frameData = captureVideoFrame(videoRef.current, canvasRef.current);

      // Send to backend for processing
      const result: LiveFrameResponse = await processLiveFrame({
        session_id: visionSessionIdRef.current,
        frame_data: frameData,
        timestamp: Date.now()
      });

      // Update virtual board if FEN detected and changed
      if (result.fen && result.fen !== lastFenRef.current) {
        lastFenRef.current = result.fen;

        // If this is the first FEN, set it as start position
        if (!game.start || game.start === game.fen) {
          dispatch(gameSetStart(result.fen));
        }

        dispatch(gameSetFen(result.fen));
        dispatch(gameResetMoves());

        // Show feedback
        if (result.last_move) {
          setText([
            `Move detected: ${result.last_move}`,
            `FEN: ${result.fen.substring(0, 30)}...`
          ]);
        }
      }
    } catch (err) {
      console.error("Frame processing error:", err);
    }
  };

  // ── Heartbeat loop while playing ──────────────────────────────
  useEffect(() => {
    if (playing && whitePlayer && blackPlayer) {
      // Start frame processing interval (every 500ms = 2 FPS)
      frameIntervalRef.current = setInterval(processFrame, 500);

      // Start heartbeat interval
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
            clearInterval(frameIntervalRef.current!);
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
      if (frameIntervalRef.current) {
        clearInterval(frameIntervalRef.current);
        frameIntervalRef.current = null;
      }
    }

    return () => {
      if (heartbeatRef.current) clearInterval(heartbeatRef.current);
      if (frameIntervalRef.current) clearInterval(frameIntervalRef.current);
    };
  }, [playing, game.fen, game.moves, whitePlayer, blackPlayer]);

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