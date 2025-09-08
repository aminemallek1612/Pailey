import React, { useState } from 'react';
import { paymentsAPI, balancesAPI } from '../services/api';

const AgentCard = ({ agent, onUpdate }) => {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [success, setSuccess] = useState(null);

  const handlePayment = async () => {
    setLoading(true);
    setError(null);
    setSuccess(null);

    try {
      const paymentData = {
        agent_id: agent.owner_id,
        amount_cents: 1000, // $10.00
        currency: agent.currency,
        purpose: 'Test payment from dashboard'
      };

      const result = await paymentsAPI.createPayment(paymentData);
      
      // Open Stripe Checkout in new tab
      window.open(result.checkout_url, '_blank');
      
      setSuccess('Payment initiated! Checkout opened in new tab.');
      
      // Refresh balance after a delay
      setTimeout(() => {
        onUpdate();
      }, 2000);

    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to create payment');
    } finally {
      setLoading(false);
    }
  };

  const handlePayout = async () => {
    setLoading(true);
    setError(null);
    setSuccess(null);

    try {
      const payoutData = {
        agent_id: agent.owner_id,
        amount_cents: 500, // $5.00
        currency: agent.currency
      };

      await paymentsAPI.createPayout(payoutData);
      setSuccess('Payout created successfully!');
      
      // Refresh balance
      onUpdate();

    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to create payout');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="agent-card">
      <h3>Agent: {agent.owner_id}</h3>
      <div className="balance">
        Balance: {agent.balance_formatted || '$0.00'}
      </div>
      
      {error && <div className="error">{error}</div>}
      {success && <div className="success">{success}</div>}
      
      <div>
        <button 
          className="btn btn-success" 
          onClick={handlePayment}
          disabled={loading}
        >
          {loading ? 'Processing...' : 'Test Payment ($10.00)'}
        </button>
        
        <button 
          className="btn btn-danger" 
          onClick={handlePayout}
          disabled={loading}
        >
          {loading ? 'Processing...' : 'Test Payout ($5.00)'}
        </button>
      </div>
    </div>
  );
};

export default AgentCard;

