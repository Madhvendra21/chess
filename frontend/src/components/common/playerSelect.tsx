import { useEffect, useState } from 'react';
import { getPlayers } from '../../api/players';

const PlayerSelect = ({ label, onSelect, excludeId }: { label: string; onSelect: (p: any) => void; excludeId?: number | null; }) => {
  const [players, setPlayers] = useState<any[]>([]);
  const [selected, setSelected] = useState<any>(null);
  useEffect(() => { getPlayers().then(setPlayers).catch(console.error); }, []);
  return (
    <div className='dropdown'>
      <button className='btn btn-dark btn-sm btn-outline-light dropdown-toggle w-100' data-bs-toggle='dropdown'>
        {selected ? label + ': ' + selected.FullName : 'Select ' + label}
      </button>
      <ul className='dropdown-menu'>
        {players.filter(p => p.PlayerID !== excludeId).map(p => (
          <li key={p.PlayerID}>
            <a className='dropdown-item' href='#' onClick={(e) => { e.preventDefault(); setSelected(p); onSelect(p); }}>
              {p.FullName} ({p.ELO})
            </a>
          </li>
        ))}
      </ul>
    </div>
  );
};

export default PlayerSelect;
