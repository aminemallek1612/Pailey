import React, { useState, useEffect } from 'react';
import { webhooksAPI } from '../services/api';

const WebhooksPage = () => {
  const [webhookEvents, setWebhookEvents] = useState([]);
  const [reconciliation, setReconciliation] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [reconLoading, setReconLoading] = useState(false);

  const loadWebhookEvents = async () => {
    try {
      setLoading(true);
      setError(null);
      const data = await webhooksAPI.getWebhookEvents(null, 50);
      setWebhookEvents(data);
    } catch (err) {
      setError('Failed to load webhook events');
      console.error('Error loading webhook events:', err);
    } finally {
      setLoading(false);
    }
  };

  const runReconciliation = async () => {
    try {
      setReconLoading(true);
      setError(null);
      const data = await webhooksAPI.runReconciliation(24);
      setReconciliation(data);
    } catch (err) {
      setError('Failed to run reconciliation');
      console.error('Error running reconciliation:', err);
    } finally {
      setReconLoading(false);
    }
  };

  useEffect(() => {
    loadWebhookEvents();
  }, []);

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleString();
  };

  if (loading) {
    return (
      <div className="container">
        <div className="loading">Loading webhook events...</div>
      </div>
    );
  }

  return (
    <div className="container">
      <div className="card">
        <h2>Webhook Events</h2>
        
        {error && <div className="error">{error}</div>}
        
        <div>
          <button className="btn" onClick={loadWebhookEvents}>
            Refresh Events
          </button>
          
          <button 
            className="btn btn-success" 
            onClick={runReconciliation}
            disabled={reconLoading}
          >
            {reconLoading ? 'Running...' : 'Run Reconciliation'}
          </button>
        </div>
      </div>

      <div className="card">
        <h3>Recent Webhook Events</h3>
        
        {webhookEvents.length === 0 ? (
          <p>No webhook events found.</p>
        ) : (
          <table className="table">
            <thead>
              <tr>
                <th>ID</th>
                <th>Provider</th>
                <th>Processed</th>
                <th>Created</th>
              </tr>
            </thead>
            <tbody>
              {webhookEvents.map((event) => (
                <tr key={event.id}>
                  <td>{event.id.substring(0, 8)}...</td>
                  <td>{event.provider}</td>
                  <td>
                    {event.processed_at ? (
                      <span className="status-badge status-succeeded">Yes</span>
                    ) : (
                      <span className="status-badge status-pending">No</span>
                    )}
                  </td>
                  <td>{formatDate(event.created_at)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>

      {reconciliation && (
        <div className="card">
          <h3>Reconciliation Results</h3>
          
          <div className="success">
            <strong>Status:</strong> {reconciliation.status}
          </div>
          
          <div>
            <strong>Total Mismatches:</strong> {reconciliation.total_mismatches}
          </div>
          
          {reconciliation.mismatches && reconciliation.mismatches.length > 0 && (
            <div>
              <h4>Transaction Mismatches:</h4>
              <table className="table">
                <thead>
                  <tr>
                    <th>Transaction ID</th>
                    <th>Internal Status</th>
                    <th>External Status</th>
                    <th>Expected Status</th>
                    <th>Amount</th>
                  </tr>
                </thead>
                <tbody>
                  {reconciliation.mismatches.map((mismatch, index) => (
                    <tr key={index}>
                      <td>{mismatch.transaction_id.substring(0, 8)}...</td>
                      <td>{mismatch.internal_status}</td>
                      <td>{mismatch.stripe_status}</td>
                      <td>{mismatch.expected_status}</td>
                      <td>${(mismatch.amount_cents / 100).toFixed(2)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
          
          <div>
            <strong>Completed at:</strong> {formatDate(reconciliation.completed_at)}
          </div>
        </div>
      )}
    </div>
  );
};

export default WebhooksPage;

