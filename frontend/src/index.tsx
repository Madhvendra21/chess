import 'bootstrap/dist/js/bootstrap.bundle.min.js';
import 'bootstrap/dist/css/bootstrap.min.css';
import './style/index.css';

import { createRoot } from 'react-dom/client';
import { createBrowserRouter, RouterProvider } from 'react-router-dom';
import { Provider } from 'react-redux';
import { persistStore } from 'redux-persist';
import { PersistGate } from 'redux-persist/integration/react';
import { registerSW } from 'virtual:pwa-register';

import store from './store';
import App from './App';

// Pages
import Home from './components/home/home';
import { PlayerList, PlayerProfile } from './components/players/players';
import { TournamentList, BracketView } from './components/tournaments/tournaments';
import Leaderboard from './components/leaderboard/leaderboard';
import GameHistory from './components/gameHistory/gameHistory';
import GameReplay from './components/gameHistory/gameReplay';
import { VideoAndSidebar } from './components/common';

const updateSW = registerSW({
  onNeedRefresh() {
    if (confirm('New content available. Reload?')) {
      localStorage.clear();
      updateSW(true);
    }
  },
});

const router = createBrowserRouter([
  {
    path: '/',
    element: <App />,
    children: [
      { path: '',               element: <Home /> },
      { path: '/record',        element: <VideoAndSidebar mode="record" /> },
      { path: '/upload',        element: <VideoAndSidebar mode="upload" /> },
      { path: '/leaderboard',   element: <Leaderboard /> },
      { path: '/games',         element: <GameHistory /> },
      { path: '/games/:id',     element: <GameReplay /> },
      { path: '/players',       element: <PlayerList /> },
      { path: '/players/:id',   element: <PlayerProfile /> },
      { path: '/tournaments',   element: <TournamentList /> },
      { path: '/tournaments/:id', element: <BracketView /> },
    ],
  },
]);

const root = createRoot(document.getElementById('root')!);
const persistor = persistStore(store);

root.render(
  <Provider store={store}>
    <PersistGate persistor={persistor}>
      <RouterProvider router={router} />
    </PersistGate>
  </Provider>
);