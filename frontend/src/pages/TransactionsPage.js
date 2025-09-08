import React, { useState, useEffect } from 'react';
import { balancesAPI } from '../services/api';

const TransactionsPage = () => {
  const [transactions, setTransactions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [selectedAgent, setSelectedAgent] = useState('');
  const [agents, setAgents] = useState([]);

  const loadAgents = async () => {
    try {
      const accounts = await balancesAPI.getAccounts('agent');
      setAgents(accounts);
      if (accounts.length > 0 && !selectedAgent) {
        setSelectedAgent(accounts[0].owner_id);
      }
    } catch (err) {
      console.error('Error loading agents:', err);
    }
  };

  const loadTransactions = async () => {
    if (!selectedAgent) return;

    try {
      setLoading(true);
      setError(null);
      const data = await balancesAPI.getTransactions(selectedAgent, 50, 0);
      setTransactions(data);
    } catch (err) {
      setError('Failed to load transactions');
      console.error('Error loading transactions:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadAgents();
  }, []);

  useEffect(() => {
    if (selectedAgent) {
      loadTransactions();
    }
  }, [selectedAgent]);

  const formatAmount = (amountCents, currency) => {
    const amount = amountCents / 100;
    return currency === 'usd' ? `$${amount.toFixed(2)}` : `${amount.toFixed(2)} ${currency.toUpperCase()}`;
  };

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleString();
  };

  const getStatusBadge = (status) => {
    return (
      <span className={`status-badge status-${status}`}>
        {status}
      </span>
    );
  };

  if (loading && !transactions.length) {
    return (
      <div className="container">
        <div className="loading">Loading transactions...</div>
      </div>
    );
  }

  return (
    <div className="container">
      <div className="card">
        <h2>Transactions</h2>
        
        {error && <div className="error">{error}</div>}
        
        <div className="form-group">
          <label htmlFor="agentSelect">Select Agent:</label>
          <select
            id="agentSelect"
            value={selectedAgent}
            onChange={(e) => setSelectedAgent(e.target.value)}
          >
            <option value="">Select an agent</option>
            {agents.map((agent) => (
              <option key={agent.id} value={agent.owner_id}>
                {agent.owner_id}
              </option>
            ))}
          </select>
        </div>

        {selectedAgent && (
          <div>
            <button className="btn" onClick={loadTransactions}>
              Refresh Transactions
            </button>
          </div>
        )}
      </div>

      {selectedAgent && (
        <div className="card">
          <h3>Recent Transactions for {selectedAgent}</h3>
          
          {transactions.length === 0 ? (
            <p>No transactions found for this agent.</p>
          ) : (
            <table className="table">
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Type</th>
                  <th>Amount</th>
                  <th>Status</th>
                  <th>Purpose</th>
                  <th>Created</th>
                </tr>
              </thead>
              <tbody>
                {transactions.map((transaction) => (
                  <tr key={transaction.id}>
                    <td>{transaction.id.substring(0, 8)}...</td>
                    <td>{transaction.type}</td>
                    <td>{formatAmount(transaction.amount_cents, transaction.currency)}</td>
                    <td>{getStatusBadge(transaction.status)}</td>
                    <td>{transaction.purpose || transaction.memo || '-'}</td>
                    <td>{formatDate(transaction.created_at)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      )}
    </div>
  );
};

export default TransactionsPage;

