import { useDispatch } from "react-redux";
import { SetBoolean, SetStringArray } from "../../types";
import { gameResetFen, gameResetMoves, gameSelect, makePgn } from "../../slices/gameSlice";
import SidebarButton from "./sidebarButton";
import Icon from "./icon";
import { submitGame } from "../../api/games";

interface StopButtonProps {
  setPlaying: SetBoolean;
  setText: SetStringArray;
  whitePlayerId: number | null;
  blackPlayerId: number | null;
  sessionId: string;
  onGameEnd?: () => void;
}

const StopButton = ({
  setPlaying, setText,
  whitePlayerId, blackPlayerId,
  sessionId: _sessionId, onGameEnd
}: StopButtonProps) => {
  const dispatch = useDispatch();
  const game = gameSelect();

  const handleClick = async (e: any) => {
    e.preventDefault();
    setPlaying(false);

    const pgn = makePgn(game);
    const hasGame = game.moves.trim().length > 0;

    if (hasGame && whitePlayerId && blackPlayerId) {
      setText(["Stopping game...", "Submitting for analysis"]);
      try {
        // Prompt user for result since manual stop = resignation / agreement
        const result = window.prompt(
          "Enter result (1-0 = White wins, 0-1 = Black wins, 1/2-1/2 = Draw):",
          "1-0"
        ) ?? "1-0";

        await submitGame({
          white_player_id: whitePlayerId,
          black_player_id: blackPlayerId,
          pgn,
          result,
          end_reason: "manual",
        });
        setText(["Game submitted!", "Analysis & email running..."]);
        onGameEnd?.();
      } catch (err) {
        console.error("Submit failed:", err);
        setText(["Submit failed", "Check console"]);
      }
    } else {
      setText(["Reset to start position"]);
    }

    dispatch(gameResetMoves());
    dispatch(gameResetFen());
  };

  return (
    <SidebarButton onClick={handleClick}>
      <Icon iconName="bi-stop" />
    </SidebarButton>
  );
};

export default StopButton;