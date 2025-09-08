import React from 'react';
import { Link, useLocation } from 'react-router-dom';

const Navbar = () => {
  const location = useLocation();

  return (
    <div className="navbar">
      <div className="container">
        <h1>Pailey Dashboard</h1>
        <nav>
          <Link 
            to="/" 
            className={location.pathname === '/' ? 'active' : ''}
          >
            Agents
          </Link>
          <Link 
            to="/transactions" 
            className={location.pathname === '/transactions' ? 'active' : ''}
          >
            Transactions
          </Link>
          <Link 
            to="/webhooks" 
            className={location.pathname === '/webhooks' ? 'active' : ''}
          >
            Webhooks
          </Link>
        </nav>
      </div>
    </div>
  );
};

export default Navbar;
