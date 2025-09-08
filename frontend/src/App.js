import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import Navbar from './components/Navbar';
import AgentsPage from './pages/AgentsPage';
import TransactionsPage from './pages/TransactionsPage';
import WebhooksPage from './pages/WebhooksPage';

function App() {
  return (
    <Router>
      <div className="App">
        <Navbar />
        <Routes>
          <Route path="/" element={<AgentsPage />} />
          <Route path="/transactions" element={<TransactionsPage />} />
          <Route path="/webhooks" element={<WebhooksPage />} />
        </Routes>
      </div>
    </Router>
  );
}

export default App;

