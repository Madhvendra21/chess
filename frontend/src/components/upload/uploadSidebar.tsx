import { useState } from "react";
import { VideoButton, PlayButton, RestartButton, PlaybackButtons, StopButton } from "./buttons";
import { CornersButton, Sidebar, FenButton } from "../common";
import PlayerSelect from "../common/playerSelect";
import { SetBoolean, SetStringArray } from "../../types";
import { gameSelect, makePgn } from "../../slices/gameSlice";
import { submitGame } from "../../api/games";

interface Player { PlayerID: number; FullName: string; ELO: number; }

const UploadSidebar = ({
  videoRef, xcornersModelRef, piecesModelRef, canvasRef,
  sidebarRef, text, setText, playing, setPlaying, cornersRef,
}: {
  videoRef: any; xcornersModelRef: any; piecesModelRef: any;
  canvasRef: any; sidebarRef: any;
  text: string[]; setText: SetStringArray;
  playing: boolean; setPlaying: SetBoolean;
  cornersRef: any;
}) => {
  const [whitePlayer, setWhitePlayer] = useState<Player | null>(null);
  const [blackPlayer, setBlackPlayer] = useState<Player | null>(null);
  const [submitted, setSubmitted] = useState(false);
  const game = gameSelect();

  const inputStyle = { display: playing ? "none" : "inline-block" };

  const handleSubmit = async () => {
    if (!whitePlayer || !blackPlayer) {
      setText(["Select both players first"]);
      return;
    }
    if (submitted) {
      setText(["Already submitted!"]);
      return;
    }

    const pgn = makePgn(game);
    if (!game.moves.trim()) {
      setText(["No moves detected yet"]);
      return;
    }

    const result = window.prompt(
      "Enter result (1-0 / 0-1 / 1/2-1/2):", "1-0"
    ) ?? "1-0";

    try {
      setText(["Submitting game...", "Running Stockfish analysis"]);
      await submitGame({
        white_player_id: whitePlayer.PlayerID,
        black_player_id: blackPlayer.PlayerID,
        pgn,
        result,
        end_reason: "video_upload",
      });
      setSubmitted(true);
      setText(["Game submitted!", "Check your email for the report"]);
    } catch (err) {
      console.error(err);
      setText(["Submission failed", "Check console"]);
    }
  };

  return (
    <Sidebar sidebarRef={sidebarRef} playing={playing} text={text} setText={setText}>
      <li className="my-1" style={inputStyle}>
        <VideoButton videoRef={videoRef} canvasRef={canvasRef} setPlaying={setPlaying} />
      </li>
      <li className="my-1" style={inputStyle}>
        <PlayerSelect label="White" onSelect={setWhitePlayer} excludeId={blackPlayer?.PlayerID} />
      </li>
      <li className="my-1" style={inputStyle}>
        <PlayerSelect label="Black" onSelect={setBlackPlayer} excludeId={whitePlayer?.PlayerID} />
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
      <li className="my-1" style={inputStyle}>
        <PlaybackButtons videoRef={videoRef} />
      </li>
      <li className="my-1">
        <div className="btn-group w-100" role="group">
          <PlayButton videoRef={videoRef} playing={playing} setPlaying={setPlaying} />
          <StopButton videoRef={videoRef} setPlaying={setPlaying} setText={setText} />
          <RestartButton videoRef={videoRef} setText={setText} />
        </div>
      </li>
      <li className="my-1" style={inputStyle}>
        <button
          className="btn btn-dark btn-sm btn-outline-light w-100"
          onClick={handleSubmit}
          disabled={submitted}
        >
          {submitted ? "Submitted" : "Submit Game"}
        </button>
      </li>
    </Sidebar>
  );
};

export default UploadSidebar;