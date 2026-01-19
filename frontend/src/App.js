import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { Train, Mail, MessageSquare, Clock, Calendar, MapPin, Bell, X } from 'lucide-react';
import Login from './Login';
import './App.css';

const API_URL = 'http://localhost:8000';

function App() {
  const [showLogin, setShowLogin] = useState(false);
  const [searchConfig, setSearchConfig] = useState({
    origin: '',
    originCode: '',
    destination: '',
    destinationCode: '',
    date: ''
  });

  const [monitorConfig, setMonitorConfig] = useState({
    timeStart: '08:00',
    timeEnd: '20:00',
    notificationType: 'email',
    email: '',
    phone: ''
  });

  const [monitors, setMonitors] = useState({});
  const [searchResults, setSearchResults] = useState(null);
  const [loading, setLoading] = useState(false);
  const [showMonitorModal, setShowMonitorModal] = useState(false);
  const [originSuggestions, setOriginSuggestions] = useState([]);
  const [destinationSuggestions, setDestinationSuggestions] = useState([]);
  const [showOriginSuggestions, setShowOriginSuggestions] = useState(false);
  const [showDestinationSuggestions, setShowDestinationSuggestions] = useState(false);
  const [user, setUser] = useState(null);
  const [token, setToken] = useState(localStorage.getItem('token'));

  useEffect(() => {
    const urlParams = new URLSearchParams(window.location.search);
    const tokenFromUrl = urlParams.get('token');
    
    if (tokenFromUrl) {
      localStorage.setItem('token', tokenFromUrl);
      setToken(tokenFromUrl);
      window.history.replaceState({}, document.title, '/');
    }
    
    if (token) {
      fetchUserInfo();
    }
    
    fetchMonitors();
    const interval = setInterval(fetchMonitors, 5000);
    return () => clearInterval(interval);
  }, [token]);

  const fetchUserInfo = async () => {
    try {
      const response = await axios.get(`${API_URL}/auth/me`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      setUser(response.data);
    } catch (error) {
      console.error('Error fetching user info:', error);
      localStorage.removeItem('token');
      setToken(null);
    }
  };

  const handleGoogleLogin = () => {
    window.location.href = `${API_URL}/auth/google/login`;
  };

  const handleLogout = () => {
    localStorage.removeItem('token');
    setToken(null);
    setUser(null);
  };

  const handleLoginSuccess = (userData, userToken) => {
    setUser(userData);
    setToken(userToken);
    setShowLogin(false);
  };

  const fetchMonitors = async () => {
    try {
      const response = await axios.get(`${API_URL}/api/monitor/status`);
      setMonitors(response.data.monitors);
    } catch (error) {
      console.error('Error fetching monitors:', error);
    }
  };

  const searchStations = async (query, isOrigin) => {
    if (query.length < 3) {
      if (isOrigin) {
        setOriginSuggestions([]);
        setShowOriginSuggestions(false);
      } else {
        setDestinationSuggestions([]);
        setShowDestinationSuggestions(false);
      }
      return;
    }

    try {
      const response = await axios.get(`${API_URL}/api/stations`, {
        params: { label: query }
      });
      
      if (response.data && response.data.stations) {
        if (isOrigin) {
          setOriginSuggestions(response.data.stations);
          setShowOriginSuggestions(true);
        } else {
          setDestinationSuggestions(response.data.stations);
          setShowDestinationSuggestions(true);
        }
      }
    } catch (error) {
      console.error('Error fetching stations:', error);
    }
  };

  const handleOriginChange = (value) => {
    setSearchConfig({ ...searchConfig, origin: value });
    searchStations(value, true);
  };

  const handleDestinationChange = (value) => {
    setSearchConfig({ ...searchConfig, destination: value });
    searchStations(value, false);
  };

  const selectOriginStation = (station) => {
    setSearchConfig({ ...searchConfig, origin: station.station, originCode: station.codeStation });
    setShowOriginSuggestions(false);
  };

  const selectDestinationStation = (station) => {
    setSearchConfig({ ...searchConfig, destination: station.station, destinationCode: station.codeStation });
    setShowDestinationSuggestions(false);
  };

  const handleSearch = async () => {
    if (!searchConfig.originCode || !searchConfig.destinationCode || !searchConfig.date) {
      alert('Veuillez remplir tous les champs');
      return;
    }

    setLoading(true);
    try {
      const response = await axios.post(`${API_URL}/api/search`, null, {
        params: {
          origin: searchConfig.originCode,
          destination: searchConfig.destinationCode,
          departure_date: searchConfig.date + 'T00:00:00.000Z',
          time_start: '00:00',
          time_end: '23:59'
        }
      });
      setSearchResults(response.data);
    } catch (error) {
      console.error('Error searching:', error);
      const errorMsg = error.response?.data?.detail?.message || 'Erreur lors de la recherche';
      alert(errorMsg);
    }
    setLoading(false);
  };

  const handleStartMonitor = async () => {
    if (!token) {
      setShowLogin(true);
      return;
    }

    if (monitorConfig.notificationType === 'email' && !monitorConfig.email) {
      alert('Veuillez entrer votre email');
      return;
    }

    if (monitorConfig.notificationType === 'sms' && !monitorConfig.phone) {
      alert('Veuillez entrer votre numéro de téléphone');
      return;
    }

    setLoading(true);
    try {
      await axios.post(
        `${API_URL}/api/monitor/start`,
        {
          origin: searchConfig.originCode,
          destination: searchConfig.destinationCode,
          dates: [searchConfig.date + 'T00:00:00.000Z'],
          time_range: {
            start: monitorConfig.timeStart,
            end: monitorConfig.timeEnd
          },
          notification_type: monitorConfig.notificationType,
          email: monitorConfig.email || null,
          phone: monitorConfig.phone || null,
          check_interval: 180
        },
        {
          headers: { Authorization: `Bearer ${token}` }
        }
      );

      alert('Monitoring démarré avec succès !');
      setShowMonitorModal(false);
      fetchMonitors();
    } catch (error) {
      console.error('Error starting monitor:', error);
      const errorMsg = error.response?.status === 401 
        ? 'Session expirée, veuillez vous reconnecter'
        : 'Erreur lors du démarrage du monitoring';
      alert(errorMsg);
      if (error.response?.status === 401) {
        handleLogout();
      }
    }
    setLoading(false);
  };

  const handleStopMonitor = async (monitorId) => {
    if (!token) {
      alert('Veuillez vous connecter');
      return;
    }

    try {
      await axios.delete(`${API_URL}/api/monitor/stop/${monitorId}`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      fetchMonitors();
    } catch (error) {
      console.error('Error stopping monitor:', error);
      if (error.response?.status === 401) {
        handleLogout();
      }
    }
  };

  if (showLogin) {
    return <Login onLoginSuccess={handleLoginSuccess} />;
  }

  return (
    <div className="app">
      <div className="container">
        <header className="header">
          <div className="header-left">
            <Train size={40} />
            <div>
              <h1>SNCF Max Jeune Monitor</h1>
              <p>Recherchez les trains disponibles et activez les notifications</p>
            </div>
          </div>
          <div className="header-right">
            {user ? (
              <div className="user-info">
                {user.picture ? (
                  <img 
                    src={user.picture} 
                    alt={user.name} 
                    className="user-avatar"
                    referrerPolicy="no-referrer"
                    onError={(e) => {
                      e.target.style.display = 'none';
                      e.target.nextSibling.style.display = 'flex';
                    }}
                  />
                ) : null}
                <div className="user-avatar-fallback" style={{ display: user.picture ? 'none' : 'flex' }}>
                  {user.name ? user.name.charAt(0).toUpperCase() : 'U'}
                </div>
                <span>{user.name}</span>
                <button className="btn-logout" onClick={handleLogout}>
                  Déconnexion
                </button>
              </div>
            ) : (
              <button className="btn-login" onClick={() => setShowLogin(true)}>
                Se connecter
              </button>
            )}
          </div>
        </header>

        <div className="main-content">
          <div className="search-section">
            <h2>🔍 Rechercher des trains</h2>

            <div className="search-form">
              <div className="form-group autocomplete-wrapper">
                <label>
                  <MapPin size={18} />
                  Gare de départ
                </label>
                <input
                  type="text"
                  value={searchConfig.origin}
                  onChange={(e) => handleOriginChange(e.target.value)}
                  placeholder="Tapez au moins 3 caractères..."
                  autoComplete="off"
                />
                {showOriginSuggestions && originSuggestions.length > 0 && (
                  <div className="suggestions-list">
                    {originSuggestions.map((station) => (
                      <div
                        key={station.codeStation}
                        className="suggestion-item"
                        onClick={() => selectOriginStation(station)}
                      >
                        <strong>{station.station}</strong>
                        <span className="station-code">{station.codeStation}</span>
                      </div>
                    ))}
                  </div>
                )}
              </div>

              <div className="form-group autocomplete-wrapper">
                <label>
                  <MapPin size={18} />
                  Gare d'arrivée
                </label>
                <input
                  type="text"
                  value={searchConfig.destination}
                  onChange={(e) => handleDestinationChange(e.target.value)}
                  placeholder="Tapez au moins 3 caractères..."
                  autoComplete="off"
                />
                {showDestinationSuggestions && destinationSuggestions.length > 0 && (
                  <div className="suggestions-list">
                    {destinationSuggestions.map((station) => (
                      <div
                        key={station.codeStation}
                        className="suggestion-item"
                        onClick={() => selectDestinationStation(station)}
                      >
                        <strong>{station.station}</strong>
                        <span className="station-code">{station.codeStation}</span>
                      </div>
                    ))}
                  </div>
                )}
              </div>

              <div className="form-group">
                <label>
                  <Calendar size={18} />
                  Date de voyage
                </label>
                <input
                  type="date"
                  value={searchConfig.date}
                  onChange={(e) => setSearchConfig({ ...searchConfig, date: e.target.value })}
                />
              </div>

              <button 
                className="btn-primary" 
                onClick={handleSearch}
                disabled={loading}
              >
                {loading ? 'Recherche...' : 'Rechercher'}
              </button>
            </div>
          </div>

          {searchResults && (
            <div className="results-section">
              <h2>🚄 Trains disponibles ({searchResults.filtered})</h2>
              
              {searchResults.trains.length === 0 ? (
                <p className="no-results">Aucun train disponible pour cette recherche</p>
              ) : (
                <div className="trains-grid">
                  {searchResults.trains.map((train, index) => (
                    <div key={index} className="train-card">
                      <div className="train-header">
                        <h3>Train {train.num}</h3>
                        <span className="train-type">{train.type}</span>
                      </div>
                      <div className="train-details">
                        <div className="train-time">
                          <Clock size={16} />
                          <span>{train.dep.substring(11, 16)} → {train.arr.substring(11, 16)}</span>
                        </div>
                        <div className="train-route">
                          <MapPin size={16} />
                          <span>{train.orig} → {train.dest}</span>
                        </div>
                        <div className="train-seats">
                          <strong>{train.count} places disponibles</strong>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              )}

              <div className="alert-cta">
                <h3>🔔 Ton train n'est pas là ?</h3>
                <p>Configure une alerte pour être prévenu dès qu'un train est disponible sur ta plage horaire</p>
                <button 
                  className="btn-alert"
                  onClick={() => setShowMonitorModal(true)}
                >
                  <Bell size={20} />
                  Configurer une alerte
                </button>
              </div>
            </div>
          )}

          {Object.keys(monitors).length > 0 && (
            <div className="monitors-section">
              <h2>📡 Monitorings actifs</h2>
              <div className="monitors-list">
                {Object.entries(monitors).map(([id, monitor]) => (
                  <div key={id} className="monitor-card">
                    <div className="monitor-info">
                      <strong>{monitor.config.origin} → {monitor.config.destination}</strong>
                      <span>Horaires: {monitor.config.time_range.start} - {monitor.config.time_range.end}</span>
                      <span>Démarré: {new Date(monitor.started_at).toLocaleString()}</span>
                    </div>
                    <button 
                      className="btn-stop"
                      onClick={() => handleStopMonitor(id)}
                    >
                      Arrêter
                    </button>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>

      {showMonitorModal && (
        <div className="modal-overlay" onClick={() => setShowMonitorModal(false)}>
          <div className="modal-content" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <h2>
                <Bell size={24} />
                Configurer les notifications
              </h2>
              <button className="btn-close" onClick={() => setShowMonitorModal(false)}>
                <X size={24} />
              </button>
            </div>

            <div className="modal-body">
              <div className="form-group">
                <label>
                  <Clock size={18} />
                  Plage horaire de surveillance
                </label>
                <div className="time-range">
                  <input
                    type="time"
                    value={monitorConfig.timeStart}
                    onChange={(e) => setMonitorConfig({ ...monitorConfig, timeStart: e.target.value })}
                  />
                  <span>à</span>
                  <input
                    type="time"
                    value={monitorConfig.timeEnd}
                    onChange={(e) => setMonitorConfig({ ...monitorConfig, timeEnd: e.target.value })}
                  />
                </div>
              </div>

              <div className="form-group">
                <label>Type de notification</label>
                <div className="notification-types">
                  <label className="radio-label">
                    <input
                      type="radio"
                      value="email"
                      checked={monitorConfig.notificationType === 'email'}
                      onChange={(e) => setMonitorConfig({ ...monitorConfig, notificationType: e.target.value })}
                    />
                    <Mail size={18} />
                    Email
                  </label>
                  <label className="radio-label">
                    <input
                      type="radio"
                      value="sms"
                      checked={monitorConfig.notificationType === 'sms'}
                      onChange={(e) => setMonitorConfig({ ...monitorConfig, notificationType: e.target.value })}
                    />
                    <MessageSquare size={18} />
                    SMS
                  </label>
                </div>
              </div>

              {monitorConfig.notificationType === 'email' && (
                <div className="form-group">
                  <label>
                    <Mail size={18} />
                    Adresse email
                  </label>
                  <input
                    type="email"
                    value={monitorConfig.email}
                    onChange={(e) => setMonitorConfig({ ...monitorConfig, email: e.target.value })}
                    placeholder="votre@email.com"
                  />
                </div>
              )}

              {monitorConfig.notificationType === 'sms' && (
                <div className="form-group">
                  <label>
                    <MessageSquare size={18} />
                    Numéro de téléphone
                  </label>
                  <input
                    type="tel"
                    value={monitorConfig.phone}
                    onChange={(e) => setMonitorConfig({ ...monitorConfig, phone: e.target.value })}
                    placeholder="+33612345678"
                  />
                </div>
              )}
            </div>

            <div className="modal-footer">
              <button className="btn-secondary" onClick={() => setShowMonitorModal(false)}>
                Annuler
              </button>
              <button className="btn-primary" onClick={handleStartMonitor} disabled={loading}>
                {loading ? 'Démarrage...' : 'Démarrer le monitoring'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default App;
