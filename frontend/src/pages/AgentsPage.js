import React, { useState, useEffect } from 'react';
import { balancesAPI } from '../services/api';
import AgentCard from '../components/AgentCard';

const AgentsPage = () => {
  const [agents, setAgents] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [newAgentId, setNewAgentId] = useState('');

  const loadAgents = async () => {
    try {
      setLoading(true);
      const accounts = await balancesAPI.getAccounts('agent');
      
      // Get balances for each agent
      const agentsWithBalances = await Promise.all(
        accounts.map(async (account) => {
          try {
            const balance = await balancesAPI.getBalance(account.owner_id, account.currency);
            return { ...account, ...balance };
          } catch (err) {
            console.error(`Failed to get balance for agent ${account.owner_id}:`, err);
            return { ...account, balance_cents: 0, balance_formatted: '$0.00' };
          }
        })
      );
      
      setAgents(agentsWithBalances);
    } catch (err) {
      setError('Failed to load agents');
      console.error('Error loading agents:', err);
    } finally {
      setLoading(false);
    }
  };

  const createAgent = async () => {
    if (!newAgentId.trim()) {
      setError('Please enter an agent ID');
      return;
    }

    try {
      setError(null);
      await balancesAPI.createAccount('agent', newAgentId.trim(), 'usd');
      setNewAgentId('');
      loadAgents(); // Reload agents
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to create agent');
    }
  };

  useEffect(() => {
    loadAgents();
  }, []);

  if (loading) {
    return (
      <div className="container">
        <div className="loading">Loading agents...</div>
      </div>
    );
  }

  return (
    <div className="container">
      <div className="card">
        <h2>Agents</h2>
        
        {error && <div className="error">{error}</div>}
        
        <div className="form-group">
          <label htmlFor="newAgentId">Create New Agent:</label>
          <div style={{ display: 'flex', gap: '10px' }}>
            <input
              id="newAgentId"
              type="text"
              value={newAgentId}
              onChange={(e) => setNewAgentId(e.target.value)}
              placeholder="Enter agent ID (e.g., agent_001)"
              onKeyPress={(e) => e.key === 'Enter' && createAgent()}
            />
            <button className="btn" onClick={createAgent}>
              Create Agent
            </button>
          </div>
        </div>
      </div>

      <div className="card">
        <h3>Agent Balances</h3>
        {agents.length === 0 ? (
          <p>No agents found. Create an agent above to get started.</p>
        ) : (
          <div>
            {agents.map((agent) => (
              <AgentCard 
                key={agent.id} 
                agent={agent} 
                onUpdate={loadAgents}
              />
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default AgentsPage;

