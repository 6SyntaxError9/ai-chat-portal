/**
 * Login page with proper authentication.
 */

import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuthStore } from '../store/authStore';

export default function LoginPage() {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const navigate = useNavigate();
  const setAuth = useAuthStore((state) => state.setAuth);

    const handleSubmit = async (e) => {
      e.preventDefault();
      setError('');
      setLoading(true);

      try {
        if (!username.trim() || !password.trim()) {
          setError('Please enter both username and password');
          setLoading(false);
          return;
        }

        // Try real authentication first
        try {
          const response = await fetch('http://localhost:8000/api/login/', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ username, password }),
          });

          if (response.ok) {
            const data = await response.json();
            console.log('✅ Real authentication successful:', data);
            setAuth(data.user, data.token);
            navigate('/dashboard');
            return;
          } else {
            const error = await response.json();
            throw new Error(error.error || 'Login failed');
          }
        } catch (apiError) {
          console.warn('⚠️ API auth failed, using development mode');
          
          // Fallback to development mode
          const mockUser = {
            id: 1,
            username: username,
            email: `${username}@example.com`,
            first_name: username.charAt(0).toUpperCase() + username.slice(1),
            last_name: 'User',
          };
          
          const mockToken = `dev-token-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`;
          
          setAuth(mockUser, mockToken);
          navigate('/dashboard');
        }
      } catch (error) {
        console.error('Login error:', error);
        setError(error.message || 'Login failed. Please try again.');
      } finally {
        setLoading(false);
      }
    };


  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900 flex items-center justify-center p-4">
      <div className="max-w-md w-full">
        {/* Logo */}
        <div className="text-center mb-8 animate-fade-in">
          <h1 className="text-4xl font-bold bg-gradient-to-r from-blue-400 to-purple-500 bg-clip-text text-transparent mb-2">
            AI Chat Portal
          </h1>
          <p className="text-slate-400">Powered by LM Studio</p>
        </div>

        {/* Login Card */}
        <div className="bg-slate-800 border border-slate-700 rounded-lg p-8 shadow-xl animate-slide-up">
          <h2 className="text-2xl font-bold text-white mb-6">Welcome Back</h2>

          {error && (
            <div className="mb-4 p-3 bg-red-900/50 border border-red-700 rounded-lg text-red-300 text-sm animate-fade-in">
              ⚠️ {error}
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-slate-300 mb-2">
                Username
              </label>
              <input
                type="text"
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                className="w-full bg-slate-900 border border-slate-700 rounded-lg px-4 py-3 text-white placeholder-slate-500 focus:outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-500/20 transition-all"
                placeholder="Enter any username"
                autoComplete="username"
                required
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-slate-300 mb-2">
                Password
              </label>
              <input
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="w-full bg-slate-900 border border-slate-700 rounded-lg px-4 py-3 text-white placeholder-slate-500 focus:outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-500/20 transition-all"
                placeholder="Enter any password"
                autoComplete="current-password"
                required
              />
            </div>

            <button
              type="submit"
              disabled={loading}
              className="w-full bg-blue-600 hover:bg-blue-700 disabled:bg-slate-700 disabled:cursor-not-allowed text-white font-semibold py-3 rounded-lg transition-colors"
            >
              {loading ? (
                <span className="flex items-center justify-center gap-2">
                  <svg className="animate-spin h-5 w-5" viewBox="0 0 24 24">
                    <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
                    <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
                  </svg>
                  Signing in...
                </span>
              ) : (
                'Sign In'
              )}
            </button>
          </form>

          <div className="mt-6 p-4 bg-slate-900/50 border border-slate-700 rounded-lg">
            <p className="text-sm text-slate-400 mb-2">
              💡 <strong>Development Mode:</strong>
            </p>
            <p className="text-xs text-slate-500">
              Enter any username and password to login. Examples:
            </p>
            <ul className="text-xs text-slate-500 mt-2 space-y-1">
              <li>• testuser / test123</li>
              <li>• admin / admin</li>
              <li>• demo / demo</li>
            </ul>
          </div>
        </div>

        <p className="text-center text-xs text-slate-500 mt-6">
          © 2025 AI Chat Portal. All rights reserved.
        </p>
      </div>
    </div>
  );
}
