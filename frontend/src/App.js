import React, { useState, useEffect } from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, AreaChart, Area, PieChart, Pie, Cell, BarChart, Bar, ScatterChart, Scatter } from 'recharts';
import { Cloud, Thermometer, Droplets, Wind, Sun, CloudRain, Eye, Gauge, Sprout, AlertTriangle, Shield, Calendar, TrendingUp, Zap, Database, Cpu, Target, MapPin, Wrench, BarChart3, DollarSign, Brain, Activity, Settings, Layers, Grid, CheckCircle, XCircle, Clock, ArrowUp, ArrowDown, Users, LogIn, LogOut, User, Lock, Mail } from 'lucide-react';
import ProfileDropdown from './ProfileDropdown';

// Authentication Context
const AuthContext = React.createContext();

// Authentication Provider Component
const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [token, setToken] = useState(localStorage.getItem('auth_token'));
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  // API base URL
  const API_BASE_URL = 'http://localhost:5000/api';

  // Check if user is authenticated on app load
  useEffect(() => {
    checkAuthStatus();
  }, []);

  const checkAuthStatus = async () => {
    const savedToken = localStorage.getItem('auth_token');
    if (!savedToken) {
      setLoading(false);
      return;
    }

    try {
      const response = await fetch(`${API_BASE_URL}/auth/validate`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${savedToken}`,
          'Content-Type': 'application/json'
        }
      });

      if (response.ok) {
        const data = await response.json();
        setUser(data.user);
        setToken(savedToken);
      } else {
        // Token is invalid
        localStorage.removeItem('auth_token');
        setToken(null);
      }
    } catch (error) {
      console.error('Auth check failed:', error);
      localStorage.removeItem('auth_token');
      setToken(null);
    }
    
    setLoading(false);
  };

  const login = async (credentials) => {
    setError('');
    try {
      const response = await fetch(`${API_BASE_URL}/auth/login`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(credentials)
      });

      const data = await response.json();

      if (response.ok) {
        localStorage.setItem('auth_token', data.token);
        setToken(data.token);
        setUser(data.user);
        return { success: true };
      } else {
        setError(data.message || 'Login failed');
        return { success: false, error: data.message };
      }
    } catch (error) {
      const errorMsg = 'Network error. Please check your connection.';
      setError(errorMsg);
      return { success: false, error: errorMsg };
    }
  };

  const register = async (userData) => {
    setError('');
    try {
      const response = await fetch(`${API_BASE_URL}/auth/register`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(userData)
      });

      const data = await response.json();

      if (response.ok) {
        localStorage.setItem('auth_token', data.token);
        setToken(data.token);
        setUser(data.user);
        return { success: true };
      } else {
        setError(data.message || 'Registration failed');
        return { success: false, error: data.message };
      }
    } catch (error) {
      const errorMsg = 'Network error. Please check your connection.';
      setError(errorMsg);
      return { success: false, error: errorMsg };
    }
  };

  const logout = () => {
    localStorage.removeItem('auth_token');
    setToken(null);
    setUser(null);
    setError('');
  };

  // Create authenticated fetch function
  const authenticatedFetch = async (url, options = {}) => {
    const headers = {
      'Content-Type': 'application/json',
      ...options.headers
    };

    if (token) {
      headers['Authorization'] = `Bearer ${token}`;
    }

    return fetch(url, {
      ...options,
      headers
    });
  };

  const contextValue = {
    user,
    token,
    loading,
    error,
    login,
    register,
    logout,
    authenticatedFetch,
    isAuthenticated: !!token
  };

  return (
    <AuthContext.Provider value={contextValue}>
      {children}
    </AuthContext.Provider>
  );
};

// Hook to use auth context
const useAuth = () => {
  const context = React.useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};

// Login/Register Form Component
const AuthForm = () => {
  const [isLogin, setIsLogin] = useState(true);
  const [formData, setFormData] = useState({
    username: '',
    email: '',
    password: ''
  });
  const [isLoading, setIsLoading] = useState(false);
  const { login, register, error } = useAuth();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setIsLoading(true);

    const result = isLogin 
      ? await login({ username: formData.username, password: formData.password })
      : await register(formData);

    setIsLoading(false);

    if (result.success) {
      // Success is handled by the auth context
      setFormData({ username: '', email: '', password: '' });
    }
  };

  const handleInputChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    });
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-purple-900 via-blue-900 to-indigo-900 flex items-center justify-center p-4">
      <div className="bg-white/10 backdrop-blur-md rounded-2xl p-8 border border-white/20 w-full max-w-md">
        
        {/* Header */}
        <div className="text-center mb-8">
          <div className="flex items-center justify-center space-x-2 mb-4">
            <Brain className="w-8 h-8 text-purple-400" />
            <h1 className="text-2xl font-bold text-white">Farm Digital Twin</h1>
          </div>
          <p className="text-blue-200">
            {isLogin ? 'Sign in to your account' : 'Create your account'}
          </p>
        </div>

        {/* Error Message */}
        {error && (
          <div className="bg-red-600/20 border border-red-400/30 rounded-lg p-3 mb-6">
            <div className="flex items-center space-x-2">
              <AlertTriangle className="w-5 h-5 text-red-400" />
              <span className="text-red-200 text-sm">{error}</span>
            </div>
          </div>
        )}

        {/* Form */}
        <form onSubmit={handleSubmit} className="space-y-4">
          
          {/* Username */}
          <div>
            <label className="block text-blue-200 text-sm font-medium mb-2">
              Username
            </label>
            <div className="relative">
              <User className="w-5 h-5 text-blue-400 absolute left-3 top-3" />
              <input
                type="text"
                name="username"
                value={formData.username}
                onChange={handleInputChange}
                className="w-full bg-white/10 border border-white/20 rounded-lg pl-10 pr-4 py-2 text-white placeholder-blue-300 focus:outline-none focus:border-blue-400 focus:ring-2 focus:ring-blue-400/20"
                placeholder="Enter your username"
                required
              />
            </div>
          </div>

          {/* Email (only for registration) */}
          {!isLogin && (
            <div>
              <label className="block text-blue-200 text-sm font-medium mb-2">
                Email
              </label>
              <div className="relative">
                <Mail className="w-5 h-5 text-blue-400 absolute left-3 top-3" />
                <input
                  type="email"
                  name="email"
                  value={formData.email}
                  onChange={handleInputChange}
                  className="w-full bg-white/10 border border-white/20 rounded-lg pl-10 pr-4 py-2 text-white placeholder-blue-300 focus:outline-none focus:border-blue-400 focus:ring-2 focus:ring-blue-400/20"
                  placeholder="Enter your email"
                  required
                />
              </div>
            </div>
          )}

          {/* Password */}
          <div>
            <label className="block text-blue-200 text-sm font-medium mb-2">
              Password
            </label>
            <div className="relative">
              <Lock className="w-5 h-5 text-blue-400 absolute left-3 top-3" />
              <input
                type="password"
                name="password"
                value={formData.password}
                onChange={handleInputChange}
                className="w-full bg-white/10 border border-white/20 rounded-lg pl-10 pr-4 py-2 text-white placeholder-blue-300 focus:outline-none focus:border-blue-400 focus:ring-2 focus:ring-blue-400/20"
                placeholder="Enter your password"
                required
              />
            </div>
          </div>

          {/* Submit Button */}
          <button
            type="submit"
            disabled={isLoading}
            className="w-full bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-700 hover:to-purple-700 disabled:from-gray-600 disabled:to-gray-700 text-white font-semibold py-2 px-4 rounded-lg transition-all duration-200 flex items-center justify-center space-x-2"
          >
            {isLoading ? (
              <div className="w-5 h-5 border-2 border-white/30 border-t-white rounded-full animate-spin" />
            ) : (
              <>
                <LogIn className="w-5 h-5" />
                <span>{isLogin ? 'Sign In' : 'Sign Up'}</span>
              </>
            )}
          </button>
        </form>

        {/* Toggle Login/Register */}
        <div className="mt-6 text-center">
          <button
            onClick={() => {
              setIsLogin(!isLogin);
              setFormData({ username: '', email: '', password: '' });
            }}
            className="text-blue-300 hover:text-white transition-colors"
          >
            {isLogin 
              ? "Don't have an account? Sign up" 
              : "Already have an account? Sign in"}
          </button>
        </div>

        {/* Demo Credentials */}
        <div className="mt-6 p-4 bg-blue-600/20 rounded-lg border border-blue-400/30">
          <h4 className="text-blue-200 font-medium mb-2">Demo Access:</h4>
          <p className="text-blue-300 text-sm">
            Create a new account or use existing credentials to access the autonomous farm system.
          </p>
        </div>
      </div>
    </div>
  );
};

// Main Dashboard Component (your existing component with auth integration)
const AutonomousFarmDigitalTwin = () => {
  const [currentData, setCurrentData] = useState(null);
  const [autonomousData, setAutonomousData] = useState(null);
  const [spatialData, setSpatialData] = useState(null);
  const [economicData, setEconomicData] = useState(null);
  const [syncData, setSyncData] = useState(null);
  const [decisionHistory, setDecisionHistory] = useState(null);
  const [yieldForecast, setYieldForecast] = useState(null);
  const [historicalData, setHistoricalData] = useState([]);
  const [isConnected, setIsConnected] = useState(false);
  const [activeTab, setActiveTab] = useState('dashboard');
  const [selectedGridCell, setSelectedGridCell] = useState(null);
  const maxDataPoints = 120;
  
  const { authenticatedFetch, logout, user } = useAuth();
  
  // Connect to enhanced autonomous farm API with authentication
  useEffect(() => {
    const API_BASE_URL = 'http://localhost:5000/api/farm';
    
    const connectToStream = () => {
      const token = localStorage.getItem('auth_token');
      
      // Pass token as query parameter since EventSource doesn't support custom headers
      const streamUrl = token 
        ? `${API_BASE_URL}/stream?token=${encodeURIComponent(token)}`
        : `${API_BASE_URL}/stream`;
      
      const eventSource = new EventSource(streamUrl);
      
      eventSource.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data);
          const processedData = {
            ...data,
            time: new Date(data.time),
          };
          
          setCurrentData(processedData);
          setIsConnected(true);
          
          setHistoricalData(prev => {
            const updated = [...prev, {
              ...processedData,
              timeLabel: processedData.time.toLocaleTimeString()
            }];
            return updated.slice(-maxDataPoints);
          });
        } catch (error) {
          console.error('Error parsing farm data:', error);
        }
      };
      
      eventSource.onerror = (error) => {
        console.error('EventSource error:', error);
        setIsConnected(false);
        eventSource.close();
        
        // If it's an auth error, logout
        if (error.target.readyState === EventSource.CLOSED) {
          // Retry connection after a delay
          setTimeout(() => {
            if (localStorage.getItem('auth_token')) {
              connectToStream();
            }
          }, 5000);
        }
      };
      
      return () => eventSource.close();
    };

    
    const cleanup = connectToStream();
    
    // Fetch enhanced data periodically with authentication
    const fetchEnhancedData = async () => {
      try {
        const [autonomousRes, spatialRes, economicRes, syncRes, decisionRes, forecastRes] = await Promise.all([
          authenticatedFetch(`${API_BASE_URL}/autonomous`),
          authenticatedFetch(`${API_BASE_URL}/spatial/heatmap`),
          authenticatedFetch(`${API_BASE_URL}/economic/optimization`),
          authenticatedFetch(`${API_BASE_URL}/digital-twin/sync`),
          authenticatedFetch(`${API_BASE_URL}/decisions/history`),
          authenticatedFetch(`${API_BASE_URL}/predictions/yield-forecast`)
        ]);
        
        if (autonomousRes.ok) setAutonomousData(await autonomousRes.json());
        if (spatialRes.ok) setSpatialData(await spatialRes.json());
        if (economicRes.ok) setEconomicData(await economicRes.json());
        if (syncRes.ok) setSyncData(await syncRes.json());
        if (decisionRes.ok) setDecisionHistory(await decisionRes.json());
        if (forecastRes.ok) setYieldForecast(await forecastRes.json());
      } catch (error) {
        console.error('Error fetching enhanced data:', error);
        // Handle authentication errors
        if (error.status === 401) {
          logout();
        }
      }
    };
    
    fetchEnhancedData();
    const dataInterval = setInterval(fetchEnhancedData, 15000); // Every 15 seconds
    
    return () => {
      cleanup();
      clearInterval(dataInterval);
    };
  }, [authenticatedFetch, logout]);
  
  if (!currentData) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-purple-900 via-blue-900 to-indigo-900 flex items-center justify-center">
        <div className="text-white text-xl flex items-center space-x-3">
          <Brain className="w-8 h-8 animate-pulse" />
          <span>Initializing Autonomous Digital Twin...</span>
        </div>
      </div>
    );
  }
  
  const TabButton = ({ id, label, icon: Icon, active, onClick, badge }) => (
    <button
      onClick={() => onClick(id)}
      className={`flex items-center space-x-2 px-4 py-2 rounded-lg font-medium transition-all relative ${
        active 
          ? 'bg-white/20 text-white shadow-lg' 
          : 'bg-white/5 text-blue-200 hover:bg-white/10 hover:text-white'
      }`}
    >
      <Icon className="w-4 h-4" />
      <span>{label}</span>
      {badge && (
        <div className="absolute -top-1 -right-1 bg-red-500 text-white text-xs rounded-full w-5 h-5 flex items-center justify-center">
          {badge}
        </div>
      )}
    </button>
  );
  
  const SpatialHeatmap = ({ data }) => {
    if (!data || !data.heatmap_data) return <div>Loading spatial data...</div>;
    
    const gridData = data.heatmap_data;
    const maxX = Math.max(...gridData.map(d => d.grid_x));
    const maxY = Math.max(...gridData.map(d => d.grid_y));
  
    return (
      <div className="bg-white/10 backdrop-blur-md rounded-2xl p-6 border border-white/20">
        <h4 className="text-lg font-semibold text-white mb-4 flex items-center space-x-2">
          <Layers className="w-5 h-5" />
          <span>Spatial Soil Moisture Map</span>
        </h4>
        <div className="grid gap-1" style={{ 
          gridTemplateColumns: `repeat(${maxX + 1}, 1fr)`,
          gridTemplateRows: `repeat(${maxY + 1}, 1fr)`
        }}>
          {Array.from({ length: (maxY + 1) * (maxX + 1) }).map((_, index) => {
            const x = index % (maxX + 1);
            const y = Math.floor(index / (maxX + 1));
            const cellData = gridData.find(d => d.grid_x === x && d.grid_y === y);
            
            if (!cellData) return <div key={index} className="w-4 h-4 bg-gray-800 rounded-sm" />;
            
            const moisture = cellData.moisture_percent;
            const color = moisture > 70 ? 'bg-blue-500' :
                         moisture > 50 ? 'bg-green-500' :
                         moisture > 30 ? 'bg-yellow-500' : 'bg-red-500';
            
            return (
              <div 
                key={index}
                className={`w-4 h-4 rounded-sm cursor-pointer ${color} opacity-80 hover:opacity-100`}
                title={`Grid (${x}, ${y}): ${moisture}% moisture, ${cellData.soil_type}`}
                onClick={() => setSelectedGridCell(cellData)}
              />
            );
          })}
        </div>
        <div className="mt-4 flex items-center justify-between text-sm">
          <div className="flex items-center space-x-4">
            <div className="flex items-center space-x-1">
              <div className="w-3 h-3 bg-red-500 rounded"></div>
              <span className="text-white">Critical</span>
            </div>
            <div className="flex items-center space-x-1">
              <div className="w-3 h-3 bg-yellow-500 rounded"></div>
              <span className="text-white">Low</span>
            </div>
            <div className="flex items-center space-x-1">
              <div className="w-3 h-3 bg-green-500 rounded"></div>
              <span className="text-white">Good</span>
            </div>
            <div className="flex items-center space-x-1">
              <div className="w-3 h-3 bg-blue-500 rounded"></div>
              <span className="text-white">Excellent</span>
            </div>
          </div>
          <span className="text-blue-200">
            {data.grid_resolution_m}m resolution • {gridData.length} cells
          </span>
        </div>
      </div>
    );
  };
  
  const AutonomousActionCard = ({ action }) => {
    const getActionIcon = (type) => {
      switch(type) {
        case 'irrigation': return <Droplets className="w-5 h-5" />;
        case 'fertilizer_n': return <Sprout className="w-5 h-5" />;
        case 'pesticide_fungal': return <Shield className="w-5 h-5" />;
        default: return <Activity className="w-5 h-5" />;
      }
    };
    
    return (
      <div className="bg-blue-600/20 rounded-lg p-4 border border-blue-400/30">
        <div className="flex items-center justify-between mb-3">
          <div className="flex items-center space-x-3">
            <div className="text-blue-400">
              {getActionIcon(action.operation_type)}
            </div>
            <div>
              <h5 className="text-white font-semibold capitalize">
                {action.operation_type.replace('_', ' ')}
              </h5>
              <p className="text-blue-200 text-sm">
                Grid ({action.grid_x}, {action.grid_y})
              </p>
            </div>
          </div>
          <div className="text-right">
            <div className="text-green-400 font-bold">
              {action.roi_analysis.roi_percentage.toFixed(1)}% ROI
            </div>
            <div className="text-blue-200 text-sm">
              ${action.roi_analysis.total_cost.toFixed(0)} cost
            </div>
          </div>
        </div>
        
        <div className="space-y-2">
          <div className="flex justify-between text-sm">
            <span className="text-blue-200">Confidence:</span>
            <span className="text-white">{(action.confidence * 100).toFixed(0)}%</span>
          </div>
          <div className="flex justify-between text-sm">
            <span className="text-blue-200">Expected Benefit:</span>
            <span className="text-green-400">${action.roi_analysis.expected_benefit.toFixed(0)}</span>
          </div>
          <div className="flex justify-between text-sm">
            <span className="text-blue-200">Payback:</span>
            <span className="text-white">
              {action.roi_analysis.payback_days < 100 
                ? `${action.roi_analysis.payback_days.toFixed(0)} days` 
                : 'Long term'}
            </span>
          </div>
          <div className="text-xs text-blue-300 mt-2">
            {action.trigger_reason}
          </div>
        </div>
        
        <div className="mt-3 flex items-center justify-between">
          <span className={`text-xs px-2 py-1 rounded ${
            action.urgency === 'high' ? 'bg-red-600' :
            action.urgency === 'medium' ? 'bg-yellow-600' : 'bg-green-600'
          }`}>
            {action.urgency} priority
          </span>
          <div className="flex items-center space-x-2">
            {action.execute ? (
              <CheckCircle className="w-4 h-4 text-green-400" />
            ) : (
              <XCircle className="w-4 h-4 text-red-400" />
            )}
            <span className="text-xs text-blue-200">
              {action.execute ? 'Executed' : 'Rejected'}
            </span>
          </div>
        </div>
      </div>
    );
  };
  
  return (
    <div className="min-h-screen bg-gradient-to-br from-purple-900 via-blue-900 to-indigo-900 p-4">
      <div className="max-w-7xl mx-auto space-y-6">
        
        {/* Enhanced Header with User Info */}
        <div className="text-center mb-8">
          <div className="flex items-center justify-between mb-4">
            <div></div> {/* Spacer */}
            
            <div className="flex items-center space-x-3">
              <Brain className="w-10 h-10 text-purple-400" />
              <div>
                <h1 className="text-4xl font-bold text-white">Autonomous Farm Digital Twin v3.0</h1>
                <p className="text-blue-200">AI-Powered Autonomous Agriculture • Casablanca, Morocco</p>
              </div>
            </div>
            
            {/* Profile Dropdown - replaces the existing user menu */}
            <ProfileDropdown 
              user={user}
              logout={logout}
              onProfileUpdate={(updatedProfile) => {
                // You can add API call here to update user profile on backend
                console.log('Profile updated:', updatedProfile);
              }}
              authenticatedFetch={authenticatedFetch}
            />
          </div>
          
          <div className="flex items-center justify-center mt-4 space-x-8">
            <div className="flex items-center space-x-2">
              <div className={`w-3 h-3 rounded-full ${isConnected ? 'bg-green-400 animate-pulse' : 'bg-red-400'}`}></div>
              <span className="text-sm text-blue-200">{isConnected ? 'Connected' : 'Disconnected'}</span>
            </div>
            
            <div className="flex items-center space-x-2">
              <Activity className="w-4 h-4 text-green-400" />
              <span className="text-sm text-blue-200">
                Autonomous: {autonomousData?.twin_status?.autonomous_capability || 'Active'}
              </span>
            </div>
            
            <div className="flex items-center space-x-2">
              <Cpu className="w-4 h-4 text-purple-400" />
              <span className="text-sm text-blue-200">
                Sync Quality: {syncData?.sync_health?.overall_health || 'Good'}
              </span>
            </div>
            
            <div className="flex items-center space-x-2">
              <DollarSign className="w-4 h-4 text-green-400" />
              <span className="text-sm text-blue-200">
                ROI: {autonomousData?.economic_summary?.average_roi?.toFixed(1) || 0}%
              </span>
            </div>
          </div>
        </div>
        
        {/* Navigation Tabs */}
        <div className="flex flex-wrap justify-center gap-2 mb-6">
          <TabButton 
            id="dashboard" 
            label="Dashboard" 
            icon={Eye} 
            active={activeTab === 'dashboard'} 
            onClick={setActiveTab} 
            badge={currentData.farm_alerts?.length > 0 ? currentData.farm_alerts.length : null}
          />
          <TabButton 
            id="autonomous" 
            label="Autonomous Actions" 
            icon={Brain} 
            active={activeTab === 'autonomous'} 
            onClick={setActiveTab} 
            badge={autonomousData?.autonomous_actions?.length || null}
          />
          <TabButton 
            id="spatial" 
            label="Spatial Analysis" 
            icon={Layers} 
            active={activeTab === 'spatial'} 
            onClick={setActiveTab} 
          />
          <TabButton 
            id="economics" 
            label="Economic Optimization" 
            icon={DollarSign} 
            active={activeTab === 'economics'} 
            onClick={setActiveTab} 
          />
          <TabButton 
            id="predictions" 
            label="AI Predictions" 
            icon={Target} 
            active={activeTab === 'predictions'} 
            onClick={setActiveTab} 
          />
          <TabButton 
            id="sync" 
            label="Digital Twin Sync" 
            icon={Activity} 
            active={activeTab === 'sync'} 
            onClick={setActiveTab} 
          />
        </div>
        
        {/* Rest of your existing dashboard content remains the same... */}
        {/* I'm keeping the dashboard content unchanged since it's working well */}
        
        {/* Enhanced Alerts with Autonomous Actions */}
        {(currentData.farm_alerts?.length > 0 || autonomousData?.autonomous_actions?.length > 0) && (
          <div className="bg-gradient-to-r from-red-500/20 to-orange-500/20 backdrop-blur-md rounded-2xl p-6 border border-red-400/30">
            <div className="flex items-center justify-between mb-4">
              <div className="flex items-center space-x-2">
                <Brain className="w-6 h-6 text-orange-400" />
                <span className="text-orange-200 font-semibold text-lg">AI System Status</span>
              </div>
              <div className="flex items-center space-x-4">
                <span className="text-sm text-orange-200">
                  Alerts: {currentData.farm_alerts?.length || 0}
                </span>
                <span className="text-sm text-orange-200">
                  Actions: {autonomousData?.autonomous_actions?.length || 0}
                </span>
              </div>
            </div>
            
            {currentData.farm_alerts?.length > 0 && (
              <div className="mb-4">
                <h5 className="text-orange-300 font-medium mb-2">Active Alerts:</h5>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                  {currentData.farm_alerts.slice(0, 4).map((alert, idx) => (
                    <div key={idx} className="bg-red-600/20 rounded-lg p-3 flex items-center justify-between">
                      <div className="flex items-center space-x-2">
                        <AlertTriangle className="w-4 h-4 text-red-400" />
                        <span className="text-red-100 text-sm">{alert.message}</span>
                      </div>
                      <span className={`text-xs px-2 py-1 rounded ${
                        alert.severity === 'critical' ? 'bg-red-600' : 'bg-orange-600'
                      }`}>
                        P{alert.priority}
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            )}
            
            {autonomousData?.autonomous_actions?.length > 0 && (
              <div>
                <h5 className="text-orange-300 font-medium mb-2">Autonomous Actions Taken:</h5>
                <div className="flex items-center space-x-4">
                  <span className="text-green-400 text-sm">
                    ✓ {autonomousData.autonomous_actions.filter(a => a.execute).length} executed
                  </span>
                  <span className="text-yellow-400 text-sm">
                    ⸱ {autonomousData.autonomous_actions.filter(a => !a.execute).length} deferred
                  </span>
                  <span className="text-blue-400 text-sm">
                    💰 ${autonomousData.economic_summary?.total_investment?.toFixed(0) || 0} invested
                  </span>
                </div>
              </div>
            )}
          </div>
        )}
        
        {/* Tab Content - keeping all your existing dashboard tabs exactly the same */}
        {activeTab === 'dashboard' && (
          <>
            {/* Main KPI Dashboard */}
            <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
              {/* Environmental Status */}
              <div className="bg-white/10 backdrop-blur-md rounded-3xl p-6 border border-white/20">
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-3">
                    <Thermometer className="w-8 h-8 text-orange-400" />
                    <div>
                      <div className="text-2xl font-light text-white">
                        {currentData.temperature_2m?.toFixed(1)}°C
                      </div>
                      <div className="text-blue-200 text-sm">Environment</div>
                    </div>
                  </div>
                  <div className="text-right">
                    <div className="text-sm text-blue-200">Solar</div>
                    <div className="text-white font-medium">
                      {currentData.shortwave_radiation?.toFixed(0)}W/m²
                    </div>
                  </div>
                </div>
              </div>
              
              {/* Spatial Soil Health */}
              <div className="bg-white/10 backdrop-blur-md rounded-3xl p-6 border border-white/20">
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-3">
                    <Layers className="w-8 h-8 text-cyan-400" />
                    <div>
                      <div className="text-2xl font-light text-white">
                        {currentData.avg_moisture_percent?.toFixed(1)}%
                      </div>
                      <div className="text-blue-200 text-sm">Avg Soil Moisture</div>
                    </div>
                  </div>
                  <div className="text-right">
                    <div className="text-sm text-blue-200">Range</div>
                    <div className="text-white font-medium">
                      {currentData.min_moisture_percent?.toFixed(0)}-{currentData.max_moisture_percent?.toFixed(0)}%
                    </div>
                  </div>
                </div>
              </div>
              
              {/* Economic Performance */}
              <div className="bg-white/10 backdrop-blur-md rounded-3xl p-6 border border-white/20">
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-3">
                    <DollarSign className="w-8 h-8 text-green-400" />
                    <div>
                      <div className="text-2xl font-light text-white">
                        {autonomousData?.economic_summary?.average_roi?.toFixed(1) || 0}%
                      </div>
                      <div className="text-blue-200 text-sm">Average ROI</div>
                    </div>
                  </div>
                  <div className="text-right">
                    <div className="text-sm text-blue-200">Investment</div>
                    <div className="text-white font-medium">
                      ${autonomousData?.economic_summary?.total_investment?.toFixed(0) || 0}
                    </div>
                  </div>
                </div>
              </div>
              
              {/* AI Decision Confidence */}
              <div className="bg-white/10 backdrop-blur-md rounded-3xl p-6 border border-white/20">
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-3">
                    <Brain className="w-8 h-8 text-purple-400" />
                    <div>
                      <div className="text-2xl font-light text-white">
                        {(autonomousData?.twin_status?.decision_confidence * 100)?.toFixed(0) || 0}%
                      </div>
                      <div className="text-blue-200 text-sm">AI Confidence</div>
                    </div>
                  </div>
                  <div className="text-right">
                    <div className="text-sm text-blue-200">Sync</div>
                    <div className="text-white font-medium">
                      {syncData?.twin_status?.sync_quality?.toFixed(0) || 0}%
                    </div>
                  </div>
                </div>
              </div>
            </div>
                
            {/* Real-time System Performance */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              {/* Environmental Trends */}
              <div className="bg-white/10 backdrop-blur-md rounded-2xl p-6 border border-white/20">
                <h3 className="text-xl font-semibold text-white mb-4">Environmental Conditions</h3>
                <ResponsiveContainer width="100%" height={300}>
                  <LineChart data={historicalData.slice(-60)}>
                    <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.1)" />
                    <XAxis 
                      dataKey="timeLabel" 
                      stroke="rgba(255,255,255,0.6)"
                      tick={{ fontSize: 10 }}
                      interval={Math.floor(historicalData.length / 6)}
                    />
                    <YAxis stroke="rgba(255,255,255,0.6)" tick={{ fontSize: 10 }} />
                    <Tooltip 
                      contentStyle={{ 
                        backgroundColor: 'rgba(0,0,0,0.8)', 
                        border: 'none', 
                        borderRadius: '8px',
                        color: 'white'
                      }}
                    />
                    <Line 
                      type="monotone" 
                      dataKey="temperature_2m" 
                      stroke="#f59e0b" 
                      strokeWidth={2}
                      dot={false}
                      name="Temperature (°C)"
                    />
                    <Line 
                      type="monotone" 
                      dataKey="avg_moisture_percent" 
                      stroke="#06b6d4" 
                      strokeWidth={2}
                      dot={false}
                      name="Avg Soil Moisture (%)"
                    />
                  </LineChart>
                </ResponsiveContainer>
              </div>
              
              {/* Autonomous System Performance */}
              <div className="bg-white/10 backdrop-blur-md rounded-2xl p-6 border border-white/20">
                <h3 className="text-xl font-semibold text-white mb-4">AI System Performance</h3>
                <div className="space-y-4">
                  <div className="flex justify-between items-center">
                    <span className="text-blue-200">Decision Accuracy:</span>
                    <div className="flex items-center space-x-2">
                      <div className="w-32 bg-gray-700 rounded-full h-2">
                        <div 
                          className="bg-green-500 h-2 rounded-full transition-all duration-500"
                          style={{ width: `${(autonomousData?.twin_status?.decision_confidence || 0) * 100}%` }}
                        ></div>
                      </div>
                      <span className="text-white font-semibold">
                        {((autonomousData?.twin_status?.decision_confidence || 0) * 100).toFixed(0)}%
                      </span>
                    </div>
                  </div>
                  
                  <div className="flex justify-between items-center">
                    <span className="text-blue-200">Sync Quality:</span>
                    <div className="flex items-center space-x-2">
                      <div className="w-32 bg-gray-700 rounded-full h-2">
                        <div 
                          className="bg-cyan-500 h-2 rounded-full transition-all duration-500"
                          style={{ width: `${syncData?.twin_status?.sync_quality || 0}%` }}
                        ></div>
                      </div>
                      <span className="text-white font-semibold">
                        {syncData?.twin_status?.sync_quality?.toFixed(0) || 0}%
                      </span>
                    </div>
                  </div>
                  
                  <div className="flex justify-between items-center">
                    <span className="text-blue-200">Actions Executed:</span>
                    <span className="text-green-400 font-semibold">
                      {autonomousData?.seasonal_performance?.successful_actions || 0}
                    </span>
                  </div>
                  
                  <div className="flex justify-between items-center">
                    <span className="text-blue-200">Total Investment:</span>
                    <span className="text-green-400 font-semibold">
                      ${autonomousData?.economic_summary?.total_investment?.toFixed(0) || 0}
                    </span>
                  </div>
                  
                  <div className="flex justify-between items-center">
                    <span className="text-blue-200">Expected Returns:</span>
                    <span className="text-green-400 font-semibold">
                      ${autonomousData?.economic_summary?.expected_returns?.toFixed(0) || 0}
                    </span>
                  </div>
                </div>
              </div>
            </div>
          </>
        )}
        
        {activeTab === 'autonomous' && autonomousData && (
          <div className="space-y-6">
            {/* Autonomous System Overview */}
            <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
              <div className="bg-white/10 backdrop-blur-md rounded-2xl p-6 border border-white/20">
                <div className="flex items-center space-x-3">
                  <Activity className="w-8 h-8 text-green-400" />
                  <div>
                    <div className="text-2xl font-bold text-white">
                      {autonomousData.autonomous_actions?.length || 0}
                </div>
                    <div className="text-blue-200">Actions Today</div>
                  </div>
                </div>
              </div>
              
              <div className="bg-white/10 backdrop-blur-md rounded-2xl p-6 border border-white/20">
                <div className="flex items-center space-x-3">
                  <CheckCircle className="w-8 h-8 text-green-400" />
                  <div>
                    <div className="text-2xl font-bold text-white">
                      {autonomousData.economic_summary?.high_confidence_actions || 0}
                </div>
                    <div className="text-blue-200">High Confidence</div>
                  </div>
                </div>
              </div>
              
              <div className="bg-white/10 backdrop-blur-md rounded-2xl p-6 border border-white/20">
                <div className="flex items-center space-x-3">
                  <DollarSign className="w-8 h-8 text-green-400" />
                  <div>
                    <div className="text-2xl font-bold text-white">
                      {autonomousData.economic_summary?.average_roi?.toFixed(1) || 0}%
                </div>
                    <div className="text-blue-200">Average ROI</div>
                  </div>
              </div>
            </div>
            
              <div className="bg-white/10 backdrop-blur-md rounded-2xl p-6 border border-white/20">
                <div className="flex items-center space-x-3">
                  <Brain className="w-8 h-8 text-purple-400" />
                        <div>
                    <div className="text-2xl font-bold text-white">
                      {((autonomousData.twin_status?.decision_confidence || 0) * 100).toFixed(0)}%
                        </div>
                    <div className="text-blue-200">AI Confidence</div>
                        </div>
                      </div>
                    </div>
            </div>
            
            {/* Recent Autonomous Actions */}
            <div className="bg-white/10 backdrop-blur-md rounded-2xl p-6 border border-white/20">
              <h4 className="text-lg font-semibold text-white mb-6">Recent Autonomous Actions</h4>
              {autonomousData.autonomous_actions && autonomousData.autonomous_actions.length > 0 ? (
                <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
                  {autonomousData.autonomous_actions.map((action, idx) => (
                    <AutonomousActionCard key={idx} action={action} />
                  ))}
                </div>
              ) : (
                <div className="text-center py-8">
                  <Brain className="w-12 h-12 text-gray-500 mx-auto mb-4" />
                  <p className="text-gray-400">No autonomous actions taken recently</p>
                  <p className="text-gray-500 text-sm">System is monitoring conditions...</p>
              </div>
            )}
            </div>
          </div>
        )}
        
        {activeTab === 'spatial' && spatialData && (
          <div className="space-y-6">
            {/* Spatial Overview */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              <div className="bg-white/10 backdrop-blur-md rounded-2xl p-6 border border-white/20">
                <h4 className="text-lg font-semibold text-white mb-4">Spatial Coverage</h4>
                <div className="space-y-3">
                  <div className="flex justify-between">
                    <span className="text-blue-200">Grid Resolution:</span>
                    <span className="text-white">{spatialData.grid_resolution_m}m</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-blue-200">Total Cells:</span>
                    <span className="text-white">
                      {spatialData.grid_dimensions?.x_count} × {spatialData.grid_dimensions?.y_count}
                    </span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-blue-200">Coverage Area:</span>
                    <span className="text-white">
                      {((spatialData.grid_resolution_m ** 2 * spatialData.heatmap_data?.length) / 10000).toFixed(1)} ha
                    </span>
                  </div>
                </div>
              </div>
              
              <div className="bg-white/10 backdrop-blur-md rounded-2xl p-6 border border-white/20">
                <h4 className="text-lg font-semibold text-white mb-4">Moisture Distribution</h4>
                <div className="space-y-3">
                  {spatialData.heatmap_data && (
                    <>
                      <div className="flex justify-between">
                        <span className="text-blue-200">Average:</span>
                        <span className="text-white">
                          {(spatialData.heatmap_data.reduce((sum, cell) => sum + cell.moisture_percent, 0) / spatialData.heatmap_data.length).toFixed(1)}%
                      </span>
                    </div>
                      <div className="flex justify-between">
                        <span className="text-blue-200">Range:</span>
                        <span className="text-white">
                          {Math.min(...spatialData.heatmap_data.map(d => d.moisture_percent)).toFixed(1)}% - {Math.max(...spatialData.heatmap_data.map(d => d.moisture_percent)).toFixed(1)}%
                      </span>
                    </div>
                      <div className="flex justify-between">
                        <span className="text-blue-200">Critical Cells:</span>
                        <span className="text-red-400">
                          {spatialData.heatmap_data.filter(d => d.moisture_percent < 30).length}
                      </span>
                    </div>
                    </>
                  )}
                  </div>
                </div>
                
              <div className="bg-white/10 backdrop-blur-md rounded-2xl p-6 border border-white/20">
                <h4 className="text-lg font-semibold text-white mb-4">Soil Types</h4>
                    <div className="space-y-2">
                  {spatialData.heatmap_data && (
                    <>
                      {Object.entries(
                        spatialData.heatmap_data.reduce((acc, cell) => {
                          acc[cell.soil_type] = (acc[cell.soil_type] || 0) + 1;
                          return acc;
                        }, {})
                      ).map(([type, count]) => (
                        <div key={type} className="flex justify-between">
                          <span className="text-blue-200 capitalize">{type.replace('_', ' ')}:</span>
                          <span className="text-white">
                            {((count / spatialData.heatmap_data.length) * 100).toFixed(0)}%
                          </span>
                        </div>
                      ))}
                    </>
                )}
              </div>
            </div>
          </div>
            
            {/* Spatial Heatmap */}
            <SpatialHeatmap data={spatialData} />
            
            {/* Selected Grid Cell Details */}
            {selectedGridCell && (
            <div className="bg-white/10 backdrop-blur-md rounded-2xl p-6 border border-white/20">
                <h4 className="text-lg font-semibold text-white mb-4">
                  Grid Cell Details - ({selectedGridCell.grid_x}, {selectedGridCell.grid_y})
                </h4>
                <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                  <div className="space-y-3">
                    <h5 className="text-blue-300 font-medium">Physical Properties</h5>
                    <div className="space-y-2">
                      <div className="flex justify-between">
                        <span className="text-blue-200">Soil Moisture:</span>
                        <span className="text-white">{selectedGridCell.moisture_percent}%</span>
                </div>
                      <div className="flex justify-between">
                        <span className="text-blue-200">Soil Type:</span>
                        <span className="text-white capitalize">{selectedGridCell.soil_type.replace('_', ' ')}</span>
                </div>
                      <div className="flex justify-between">
                        <span className="text-blue-200">Temperature:</span>
                        <span className="text-white">{selectedGridCell.temperature}°C</span>
                </div>
              </div>
            </div>
            
                  <div className="space-y-3">
                    <h5 className="text-blue-300 font-medium">Chemical Properties</h5>
                    <div className="space-y-2">
                    <div className="flex justify-between">
                        <span className="text-blue-200">pH:</span>
                        <span className="text-white">{selectedGridCell.ph}</span>
                    </div>
                    <div className="flex justify-between">
                        <span className="text-blue-200">Organic Matter:</span>
                        <span className="text-white">{selectedGridCell.organic_matter}%</span>
                    </div>
                    </div>
                  </div>
                  
                  <div className="space-y-3">
                    <h5 className="text-blue-300 font-medium">Management Status</h5>
                    <div className="space-y-2">
                    <div className="flex justify-between">
                        <span className="text-blue-200">Irrigation Need:</span>
                        <span className={selectedGridCell.moisture_percent < 50 ? 'text-red-400' : 'text-green-400'}>
                          {selectedGridCell.moisture_percent < 50 ? 'Required' : 'Adequate'}
                      </span>
                    </div>
                  </div>
                </div>
            </div>
              </div>
            )}
          </div>
        )}
        
        {activeTab === 'economics' && economicData && (
          <div className="space-y-6">
            {/* Economic Overview */}
            <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
              <div className="bg-white/10 backdrop-blur-md rounded-2xl p-6 border border-white/20">
                <div className="flex items-center space-x-3">
                  <DollarSign className="w-8 h-8 text-green-400" />
                  <div>
                    <div className="text-2xl font-bold text-white">
                      ${economicData.total_potential_investment?.toFixed(0) || 0}
                    </div>
                    <div className="text-blue-200">Potential Investment</div>
                  </div>
                </div>
              </div>
              
              <div className="bg-white/10 backdrop-blur-md rounded-2xl p-6 border border-white/20">
                <div className="flex items-center space-x-3">
                  <TrendingUp className="w-8 h-8 text-green-400" />
                  <div>
                    <div className="text-2xl font-bold text-white">
                      ${economicData.total_expected_returns?.toFixed(0) || 0}
                    </div>
                    <div className="text-blue-200">Expected Returns</div>
                  </div>
                </div>
              </div>
              
              <div className="bg-white/10 backdrop-blur-md rounded-2xl p-6 border border-white/20">
                <div className="flex items-center space-x-3">
                  <Target className="w-8 h-8 text-purple-400" />
                  <div>
                    <div className="text-2xl font-bold text-white">
                      {economicData.average_roi?.toFixed(1) || 0}%
                    </div>
                    <div className="text-blue-200">Average ROI</div>
                  </div>
                </div>
              </div>
              
              <div className="bg-white/10 backdrop-blur-md rounded-2xl p-6 border border-white/20">
                <div className="flex items-center space-x-3">
                  <Activity className="w-8 h-8 text-cyan-400" />
                  <div>
                    <div className="text-2xl font-bold text-white">
                      {economicData.optimization_plan?.length || 0}
                    </div>
                    <div className="text-blue-200">Opportunities</div>
                  </div>
                </div>
              </div>
            </div>
            
            {/* Top Economic Opportunities */}
            <div className="bg-white/10 backdrop-blur-md rounded-2xl p-6 border border-white/20">
              <h4 className="text-lg font-semibold text-white mb-6">Top Economic Optimization Opportunities</h4>
              {economicData.optimization_plan && economicData.optimization_plan.length > 0 ? (
                <div className="space-y-4">
                  {economicData.optimization_plan.slice(0, 10).map((opportunity, idx) => (
                    <div key={idx} className="bg-green-600/20 rounded-lg p-4 border border-green-400/30">
                      <div className="flex items-center justify-between mb-3">
                        <div className="flex items-center space-x-3">
                          <div className="text-green-400">
                            {opportunity.operation === 'irrigation' && <Droplets className="w-5 h-5" />}
                            {opportunity.operation === 'fertilizer_n' && <Sprout className="w-5 h-5" />}
                            {opportunity.operation === 'pesticide_fungal' && <Shield className="w-5 h-5" />}
                  </div>
                          <div>
                            <h5 className="text-white font-semibold capitalize">
                              {opportunity.operation.replace('_', ' ')}
                            </h5>
                            <p className="text-blue-200 text-sm">
                              Grid ({opportunity.grid_x}, {opportunity.grid_y})
                            </p>
                    </div>
                    </div>
                        <div className="text-right">
                          <div className="text-green-400 font-bold text-lg">
                            {opportunity.roi_percentage.toFixed(1)}% ROI
                          </div>
                          <div className="text-blue-200 text-sm">
                            {opportunity.payback_days.toFixed(0)} day payback
                          </div>
                        </div>
                      </div>
                      
                      <div className="grid grid-cols-3 gap-4 text-sm">
                        <div>
                          <span className="text-blue-200">Investment:</span>
                          <span className="text-white ml-2">${opportunity.total_cost.toFixed(0)}</span>
                        </div>
                        <div>
                          <span className="text-blue-200">Expected Return:</span>
                          <span className="text-green-400 ml-2">${opportunity.expected_benefit.toFixed(0)}</span>
                        </div>
                        <div>
                          <span className="text-blue-200">Priority:</span>
                          <span className={`ml-2 px-2 py-1 rounded text-xs ${
                            opportunity.priority === 'high' ? 'bg-red-600' : 'bg-yellow-600'
                          }`}>
                            {opportunity.priority}
                        </span>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              ) : (
                <div className="text-center py-8">
                  <DollarSign className="w-12 h-12 text-gray-500 mx-auto mb-4" />
                  <p className="text-gray-400">No economic opportunities identified</p>
                      </div>
                    )}
            </div>
            
            {/* ROI Distribution Chart */}
            <div className="bg-white/10 backdrop-blur-md rounded-2xl p-6 border border-white/20">
              <h4 className="text-lg font-semibold text-white mb-4">ROI Distribution</h4>
              <ResponsiveContainer width="100%" height={300}>
                <BarChart data={economicData.optimization_plan?.slice(0, 15) || []}>
                  <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.1)" />
                  <XAxis 
                    dataKey="operation" 
                    stroke="rgba(255,255,255,0.6)"
                    tick={{ fontSize: 10 }}
                  />
                  <YAxis stroke="rgba(255,255,255,0.6)" tick={{ fontSize: 10 }} />
                  <Tooltip 
                    contentStyle={{ 
                      backgroundColor: 'rgba(0,0,0,0.8)', 
                      border: 'none', 
                      borderRadius: '8px',
                      color: 'white'
                    }}
                  />
                  <Bar 
                    dataKey="roi_percentage" 
                    fill="#10b981"
                    name="ROI %"
                  />
                </BarChart>
              </ResponsiveContainer>
            </div>
                      </div>
                    )}
        
        {activeTab === 'predictions' && yieldForecast && (
          <div className="space-y-6">
            {/* Prediction Overview */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              <div className="bg-white/10 backdrop-blur-md rounded-2xl p-6 border border-white/20">
                <h4 className="text-lg font-semibold text-white mb-4">Base Case Prediction</h4>
                <div className="text-center">
                  <div className="text-4xl font-bold text-green-400 mb-2">
                    {(yieldForecast.forecast_scenarios?.base_case?.yield_kg_ha / 1000)?.toFixed(1) || 0}
                  </div>
                  <div className="text-blue-200">tons/hectare</div>
                  <div className="text-sm text-gray-300 mt-2">
                    {yieldForecast.forecast_scenarios?.base_case?.probability || 0}% probability
                </div>
            </div>
          </div>
        
        <div className="bg-white/10 backdrop-blur-md rounded-2xl p-6 border border-white/20">
                <h4 className="text-lg font-semibold text-white mb-4">Optimistic Scenario</h4>
                <div className="text-center">
                  <div className="text-4xl font-bold text-cyan-400 mb-2">
                    {(yieldForecast.forecast_scenarios?.optimistic?.yield_kg_ha / 1000)?.toFixed(1) || 0}
                  </div>
                  <div className="text-blue-200">tons/hectare</div>
                  <div className="text-sm text-gray-300 mt-2">
                    {yieldForecast.forecast_scenarios?.optimistic?.probability || 0}% probability
                  </div>
                </div>
              </div>
              
              <div className="bg-white/10 backdrop-blur-md rounded-2xl p-6 border border-white/20">
                <h4 className="text-lg font-semibold text-white mb-4">Risk Assessment</h4>
                <div className="space-y-3">
                  <div className="flex justify-between">
                    <span className="text-blue-200">Risk Level:</span>
                    <span className={`font-semibold capitalize ${
                      yieldForecast.risk_assessment?.risk_level === 'low' ? 'text-green-400' :
                      yieldForecast.risk_assessment?.risk_level === 'medium' ? 'text-yellow-400' : 'text-red-400'
                    }`}>
                      {yieldForecast.risk_assessment?.risk_level || 'unknown'}
                </span>
              </div>
                  <div className="text-sm text-blue-200">
                    Risk Factors: {yieldForecast.risk_assessment?.risk_factors?.length || 0}
                  </div>
                </div>
              </div>
            </div>
            
            {/* Confidence Intervals */}
            <div className="bg-white/10 backdrop-blur-md rounded-2xl p-6 border border-white/20">
              <h4 className="text-lg font-semibold text-white mb-4">Confidence Intervals</h4>
              <div className="space-y-4">
                {Object.entries(yieldForecast.confidence_intervals || {}).map(([confidence, range]) => (
                  <div key={confidence} className="flex items-center justify-between">
                    <span className="text-blue-200">{confidence} Confidence:</span>
                    <div className="text-white">
                      {(range.lower / 1000).toFixed(1)} - {(range.upper / 1000).toFixed(1)} tons/ha
              </div>
                  </div>
                ))}
              </div>
            </div>
            
            {/* Risk Factors */}
            {yieldForecast.risk_assessment?.risk_factors?.length > 0 && (
              <div className="bg-white/10 backdrop-blur-md rounded-2xl p-6 border border-white/20">
                <h4 className="text-lg font-semibold text-white mb-4">Identified Risk Factors</h4>
                <div className="space-y-4">
                  {yieldForecast.risk_assessment.risk_factors.map((risk, idx) => (
                    <div key={idx} className="bg-red-600/20 rounded-lg p-4 border border-red-400/30">
                      <div className="flex items-center justify-between mb-2">
                        <h5 className="text-white font-semibold">{risk.factor}</h5>
                        <span className={`px-2 py-1 rounded text-xs ${
                          risk.impact === 'High' ? 'bg-red-600' :
                          risk.impact === 'Medium' ? 'bg-yellow-600' : 'bg-green-600'
                        }`}>
                          {risk.impact} Impact
                </span>
              </div>
                      <div className="text-sm space-y-1">
                        <div className="text-red-300">
                          Potential Loss: {risk.potential_loss}
              </div>
                        <div className="text-blue-200">
                          Mitigation: {risk.mitigation}
          </div>
        </div>
                    </div>
                  ))}
                </div>
              </div>
            )}
        
            {/* Improvement Opportunities */}
        <div className="bg-white/10 backdrop-blur-md rounded-2xl p-6 border border-white/20">
              <h4 className="text-lg font-semibold text-white mb-4">Yield Improvement Opportunities</h4>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                {yieldForecast.improvement_opportunities?.map((opportunity, idx) => (
                  <div key={idx} className="bg-green-600/20 rounded-lg p-4 border border-green-400/30">
                    <h5 className="text-white font-semibold mb-2">{opportunity.action}</h5>
                    <div className="text-green-400 font-bold">
                      {opportunity.potential_gain} improvement
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}
        
        {activeTab === 'sync' && syncData && (
          <div className="space-y-6">
            {/* Digital Twin Status */}
            <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
              <div className="bg-white/10 backdrop-blur-md rounded-2xl p-6 border border-white/20">
            <div className="flex items-center space-x-3">
                  <Activity className="w-8 h-8 text-cyan-400" />
              <div>
                    <div className="text-2xl font-bold text-white">
                      {syncData.twin_status?.sync_quality?.toFixed(0) || 0}%
                    </div>
                    <div className="text-blue-200">Sync Quality</div>
                </div>
              </div>
            </div>
            
              <div className="bg-white/10 backdrop-blur-md rounded-2xl p-6 border border-white/20">
            <div className="flex items-center space-x-3">
                  <Database className="w-8 h-8 text-green-400" />
              <div>
                    <div className="text-2xl font-bold text-white">
                      {syncData.sync_status?.sensors_checked || 0}
                    </div>
                    <div className="text-blue-200">Sensors Online</div>
                </div>
              </div>
            </div>
            
              <div className="bg-white/10 backdrop-blur-md rounded-2xl p-6 border border-white/20">
            <div className="flex items-center space-x-3">
                  <AlertTriangle className="w-8 h-8 text-yellow-400" />
              <div>
                    <div className="text-2xl font-bold text-white">
                      {syncData.sync_health?.deviation_rate?.toFixed(1) || 0}%
                    </div>
                    <div className="text-blue-200">Deviation Rate</div>
                </div>
              </div>
            </div>
            
              <div className="bg-white/10 backdrop-blur-md rounded-2xl p-6 border border-white/20">
            <div className="flex items-center space-x-3">
                  <CheckCircle className="w-8 h-8 text-green-400" />
              <div>
                    <div className="text-2xl font-bold text-white">
                      {syncData.sync_health?.correction_rate?.toFixed(1) || 0}%
                </div>
                    <div className="text-blue-200">Correction Rate</div>
              </div>
            </div>
          </div>
        </div>
        
            {/* Digital Twin Capabilities */}
        <div className="bg-white/10 backdrop-blur-md rounded-2xl p-6 border border-white/20">
              <h4 className="text-lg font-semibold text-white mb-6">Digital Twin Capabilities</h4>
              <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
                {Object.entries(syncData.digital_twin_capabilities || {}).map(([capability, status]) => (
                  <div key={capability} className="flex items-center space-x-3">
                    {status ? (
                      <CheckCircle className="w-5 h-5 text-green-400" />
                    ) : (
                      <XCircle className="w-5 h-5 text-red-400" />
                    )}
                    <span className="text-white capitalize">
                      {capability.replace('_', ' ')}
                    </span>
                  </div>
                ))}
              </div>
            </div>
            
            {/* Sync Health Assessment */}
            <div className="bg-white/10 backdrop-blur-md rounded-2xl p-6 border border-white/20">
              <h4 className="text-lg font-semibold text-white mb-6">Synchronization Health</h4>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div className="space-y-4">
                  <div className="flex justify-between items-center">
                    <span className="text-blue-200">Overall Health:</span>
                    <span className={`font-semibold capitalize ${
                      syncData.sync_health?.overall_health === 'excellent' ? 'text-green-400' :
                      syncData.sync_health?.overall_health === 'good' ? 'text-cyan-400' :
                      syncData.sync_health?.overall_health === 'fair' ? 'text-yellow-400' : 'text-red-400'
                    }`}>
                      {syncData.sync_health?.overall_health || 'unknown'}
                    </span>
                  </div>
                  
                  <div className="flex justify-between items-center">
                    <span className="text-blue-200">Sync Frequency:</span>
                    <span className="text-white">{syncData.sync_health?.sync_frequency || 'unknown'}</span>
                  </div>
                  
                  <div className="flex justify-between items-center">
                    <span className="text-blue-200">Last Sync:</span>
                    <span className="text-white">
                      {syncData.sync_health?.last_sync ? 
                        new Date(syncData.sync_health.last_sync).toLocaleTimeString() : 
                        'unknown'}
                    </span>
                  </div>
                </div>
                
                <div className="space-y-4">
                  <div>
                    <div className="flex justify-between text-sm text-blue-200 mb-2">
                      <span>Sync Quality</span>
                      <span>{syncData.twin_status?.sync_quality?.toFixed(0) || 0}%</span>
                    </div>
                    <div className="w-full bg-gray-700 rounded-full h-2">
                      <div 
                        className="bg-cyan-500 h-2 rounded-full transition-all duration-500"
                        style={{ width: `${syncData.twin_status?.sync_quality || 0}%` }}
                      ></div>
                    </div>
                  </div>
                  
                  <div>
                    <div className="flex justify-between text-sm text-blue-200 mb-2">
                      <span>Correction Success</span>
                      <span>{syncData.sync_health?.correction_rate?.toFixed(0) || 0}%</span>
                    </div>
                    <div className="w-full bg-gray-700 rounded-full h-2">
                      <div 
                        className="bg-green-500 h-2 rounded-full transition-all duration-500"
                        style={{ width: `${syncData.sync_health?.correction_rate || 0}%` }}
                      ></div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        )}
        
        {/* Enhanced Digital Twin Control Center */}
        <div className="bg-gradient-to-r from-purple-600/20 to-blue-600/20 backdrop-blur-md rounded-2xl p-6 border border-purple-400/30">
          <h3 className="text-xl font-semibold text-white mb-6 text-center flex items-center justify-center space-x-2">
            <Brain className="w-6 h-6 text-purple-400" />
            <span>Autonomous Digital Twin Control Center</span>
          </h3>
          
          {/* Simple Config Panel */}
          <ConfigPanel authenticatedFetch={authenticatedFetch} />
          
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mt-4">
            
            <button className="p-4 bg-gradient-to-r from-blue-600 to-cyan-600 hover:from-blue-700 hover:to-cyan-700 text-white rounded-lg font-medium transition-all shadow-lg">
              <div className="flex flex-col items-center space-y-2">
                <Brain className="w-6 h-6" />
                <span>AI Decision Engine</span>
                <span className="text-xs opacity-75">
                  {autonomousData?.twin_status?.autonomous_capability || 'Active'}
                </span>
              </div>
            </button>
            
            <button className="p-4 bg-gradient-to-r from-green-600 to-emerald-600 hover:from-green-700 hover:to-emerald-700 text-white rounded-lg font-medium transition-all shadow-lg">
              <div className="flex flex-col items-center space-y-2">
                <DollarSign className="w-6 h-6" />
                <span>Economic Optimizer</span>
                <span className="text-xs opacity-75">
                  {autonomousData?.economic_summary?.average_roi?.toFixed(1) || 0}% ROI
                </span>
              </div>
            </button>
            
            <button className="p-4 bg-gradient-to-r from-purple-600 to-pink-600 hover:from-purple-700 hover:to-pink-700 text-white rounded-lg font-medium transition-all shadow-lg">
              <div className="flex flex-col items-center space-y-2">
                <Layers className="w-6 h-6" />
                <span>Spatial Analysis</span>
                <span className="text-xs opacity-75">
                  {spatialData?.heatmap_data?.length || 0} grid cells
                </span>
              </div>
            </button>
            
            <button className="p-4 bg-gradient-to-r from-orange-600 to-red-600 hover:from-orange-700 hover:to-red-700 text-white rounded-lg font-medium transition-all shadow-lg">
              <div className="flex flex-col items-center space-y-2">
                <Activity className="w-6 h-6" />
                <span>Twin Sync</span>
                <span className="text-xs opacity-75">
                  {syncData?.twin_status?.sync_quality?.toFixed(0) || 0}% quality
                </span>
              </div>
            </button>
          </div>
        </div>
        
        {/* System Status Footer */}
        <div className="text-center text-blue-200 text-sm space-y-2">
          <div className="flex justify-center items-center space-x-8">
            <span>Autonomous Digital Twin v3.0 • {historicalData.length} data points</span>
            <span>Sync Quality: {syncData?.twin_status?.sync_quality?.toFixed(0) || 0}%</span>
            <span>AI Decisions: {autonomousData?.seasonal_performance?.total_autonomous_actions || 0}</span>
            <span>Economic ROI: {autonomousData?.economic_summary?.average_roi?.toFixed(1) || 0}%</span>
          </div>
          <div className="text-xs flex justify-center items-center space-x-4">
            <span>Spatial Resolution: {spatialData?.grid_resolution_m || 50}m</span>
            <span>•</span>
            <span>ML-driven autonomous decisions</span>
            <span>•</span>
            <span>Economic optimization</span>
            <span>•</span>
            <span>Real-time digital twin synchronization</span>
          </div>
        </div>
      </div>
    </div>
  );
};

// Main App Component with Authentication Wrapper
const App = () => {
  const { loading, isAuthenticated } = useAuth();

  if (loading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-purple-900 via-blue-900 to-indigo-900 flex items-center justify-center">
        <div className="text-white text-xl flex items-center space-x-3">
          <div className="w-8 h-8 border-4 border-white/30 border-t-white rounded-full animate-spin" />
          <span>Loading...</span>
        </div>
      </div>
    );
  }

  return isAuthenticated ? <AutonomousFarmDigitalTwin /> : <AuthForm />;
};

// Simple Config Panel component
const ConfigPanel = ({ authenticatedFetch }) => {
  const [isOpen, setIsOpen] = React.useState(false);
  const [saving, setSaving] = React.useState(false);
  const [thresholds, setThresholds] = React.useState({
    min_roi_percentage: 15,
    max_risk_score: 0.4,
    min_confidence: 0.7,
    max_cost_per_hectare: 200
  });
  const [operationCosts, setOperationCosts] = React.useState({
    irrigation: { cost_per_ha: 15 },
    fertilizer_n: { cost_per_ha: 120 },
    fertilizer_p: { cost_per_ha: 80 }
  });
  
  const handleSave = async () => {
    setSaving(true);
    try {
      const res = await authenticatedFetch('http://localhost:5000/api/farm/autonomous/configure', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          decision_thresholds: thresholds,
          operation_costs: operationCosts
        })
      });
      if (!res.ok) throw new Error('Failed to save configuration');
    } catch (e) {
      console.error(e);
    } finally {
      setSaving(false);
      setIsOpen(false);
    }
  };

  return (
    <div className="mb-4">
      <button
        onClick={() => setIsOpen(!isOpen)}
        className="w-full text-left px-4 py-3 rounded-lg bg-white/10 hover:bg-white/15 border border-white/20 text-white flex items-center justify-between"
      >
        <span>Configure Autonomous System</span>
        <svg className={`w-4 h-4 transition-transform ${isOpen ? 'rotate-180' : ''}`} fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
        </svg>
      </button>
      {isOpen && (
        <div className="mt-3 grid grid-cols-1 md:grid-cols-2 gap-4">
          <div className="bg-white/10 rounded-lg p-4 border border-white/20">
            <h4 className="text-white font-semibold mb-3">Decision Thresholds</h4>
            <div className="space-y-3 text-sm">
              <div className="flex items-center justify-between">
                <label className="text-blue-200">Min ROI (%)</label>
                <input type="number" value={thresholds.min_roi_percentage} onChange={e => setThresholds(v => ({ ...v, min_roi_percentage: Number(e.target.value) }))} className="w-24 bg-white/10 border border-white/20 rounded px-2 py-1 text-white" />
              </div>
              <div className="flex items-center justify-between">
                <label className="text-blue-200">Max Risk Score</label>
                <input type="number" step="0.01" value={thresholds.max_risk_score} onChange={e => setThresholds(v => ({ ...v, max_risk_score: Number(e.target.value) }))} className="w-24 bg-white/10 border border-white/20 rounded px-2 py-1 text-white" />
              </div>
              <div className="flex items-center justify-between">
                <label className="text-blue-200">Min Confidence</label>
                <input type="number" step="0.01" value={thresholds.min_confidence} onChange={e => setThresholds(v => ({ ...v, min_confidence: Number(e.target.value) }))} className="w-24 bg-white/10 border border-white/20 rounded px-2 py-1 text-white" />
              </div>
              <div className="flex items-center justify-between">
                <label className="text-blue-200">Max Cost/ha</label>
                <input type="number" value={thresholds.max_cost_per_hectare} onChange={e => setThresholds(v => ({ ...v, max_cost_per_hectare: Number(e.target.value) }))} className="w-24 bg-white/10 border border-white/20 rounded px-2 py-1 text-white" />
              </div>
            </div>
          </div>
          <div className="bg-white/10 rounded-lg p-4 border border-white/20">
            <h4 className="text-white font-semibold mb-3">Operation Costs ($/ha)</h4>
            <div className="space-y-3 text-sm">
              {['irrigation','fertilizer_n','fertilizer_p'].map(key => (
                <div key={key} className="flex items-center justify-between">
                  <label className="text-blue-200 capitalize">{key.replace('_',' ')}</label>
                  <input type="number" value={operationCosts[key].cost_per_ha} onChange={e => setOperationCosts(v => ({ ...v, [key]: { ...v[key], cost_per_ha: Number(e.target.value) } }))} className="w-24 bg-white/10 border border-white/20 rounded px-2 py-1 text-white" />
                </div>
              ))}
            </div>
          </div>
          <div className="md:col-span-2 flex justify-end">
            <button onClick={handleSave} disabled={saving} className="px-4 py-2 rounded-lg bg-green-600 hover:bg-green-700 text-white border border-green-400/40">
              {saving ? 'Saving...' : 'Save Configuration'}
            </button>
          </div>
        </div>
      )}
    </div>
  );
};

// Root App with Auth Provider
const AuthenticatedApp = () => {
  return (
    <AuthProvider>
      <App />
    </AuthProvider>
  );
};

export default AuthenticatedApp;