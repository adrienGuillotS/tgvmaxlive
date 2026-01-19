import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { Train, Mail, MessageSquare, Clock, Calendar, MapPin, Bell, Play, Square } from 'lucide-react';
import './App.css';

const API_URL = 'http://localhost:8000';


function App() {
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
    phone: '',
    checkInterval: 180
  });

  const [monitors, setMonitors] = useState({});
  const [searchResults, setSearchResults] = useState(null);
  const [loading, setLoading] = useState(false);
  const [selectedTrain, setSelectedTrain] = useState(null);
  const [showMonitorModal, setShowMonitorModal] = useState(false);
  const [originSuggestions, setOriginSuggestions] = useState([]);
  const [destinationSuggestions, setDestinationSuggestions] = useState([]);
  const [showOriginSuggestions, setShowOriginSuggestions] = useState(false);
  const [showDestinationSuggestions, setShowDestinationSuggestions] = useState(false);

  useEffect(() => {
    fetchMonitors();
    const interval = setInterval(fetchMonitors, 5000);
    return () => clearInterval(interval);
  }, []);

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

  const openMonitorModal = (train) => {
    setSelectedTrain(train);
    setShowMonitorModal(true);
  };

  const handleStartMonitor = async () => {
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
      await axios.post(`${API_URL}/api/monitor/start`, {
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
        check_interval: monitorConfig.checkInterval
      });

      alert('Monitoring démarré avec succès !');
      setShowMonitorModal(false);
      fetchMonitors();
    } catch (error) {
      console.error('Error starting monitor:', error);
      alert('Erreur lors du démarrage du monitoring');
    }
    setLoading(false);
  };

  const handleStopMonitor = async (monitorId) => {
    try {
      await axios.delete(`${API_URL}/api/monitor/stop/${monitorId}`);
      fetchMonitors();
    } catch (error) {
      console.error('Error stopping monitor:', error);
    }
  };

  return (
    <div className="app">
      <div className="container">
        <header className="header">
          <Train size={40} />
          <h1>SNCF Max Jeune Monitor</h1>
          <p>Surveillez les places disponibles et recevez des notifications</p>
        </header>

        <div className="main-content">
          <div className="config-section">
            <h2>Configuration</h2>

            <div className="form-group autocomplete-wrapper">
              <label>
                <MapPin size={18} />
                Gare de départ
              </label>
              <input
                type="text"
                value={config.origin}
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
                value={config.destination}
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
                Date(s) de voyage
              </label>
              {config.dates.map((date, index) => (
                <div key={index} className="date-input-group">
                  <input
                    type="date"
                    value={date}
                    onChange={(e) => handleDateChange(index, e.target.value)}
                  />
                  {config.dates.length > 1 && (
                    <button
                      className="btn-remove"
                      onClick={() => removeDate(index)}
                    >
                      ×
                    </button>
                  )}
                </div>
              ))}
              <button className="btn-add" onClick={addDate}>
                + Ajouter une date
              </button>
            </div>

            <div className="form-row">
              <div className="form-group">
                <label>
                  <Clock size={18} />
                  Heure de départ min
                </label>
                <input
                  type="time"
                  value={config.timeStart}
                  onChange={(e) => setConfig({ ...config, timeStart: e.target.value })}
                />
              </div>

              <div className="form-group">
                <label>
                  <Clock size={18} />
                  Heure de départ max
                </label>
                <input
                  type="time"
                  value={config.timeEnd}
                  onChange={(e) => setConfig({ ...config, timeEnd: e.target.value })}
                />
              </div>
            </div>

            <div className="form-group">
              <label>
                <Bell size={18} />
                Type de notification
              </label>
              <div className="notification-types">
                <label className="radio-label">
                  <input
                    type="radio"
                    value="email"
                    checked={config.notificationType === 'email'}
                    onChange={(e) => setConfig({ ...config, notificationType: e.target.value })}
                  />
                  <Mail size={18} />
                  Email
                </label>
                <label className="radio-label">
                  <input
                    type="radio"
                    value="sms"
                    checked={config.notificationType === 'sms'}
                    onChange={(e) => setConfig({ ...config, notificationType: e.target.value })}
                  />
                  <MessageSquare size={18} />
                  SMS
                </label>
                <label className="radio-label">
                  <input
                    type="radio"
                    value="both"
                    checked={config.notificationType === 'both'}
                    onChange={(e) => setConfig({ ...config, notificationType: e.target.value })}
                  />
                  Les deux
                </label>
              </div>
            </div>

            {(config.notificationType === 'email' || config.notificationType === 'both') && (
              <div className="form-group">
                <label>
                  <Mail size={18} />
                  Email
                </label>
                <input
                  type="email"
                  placeholder="votre@email.com"
                  value={config.email}
                  onChange={(e) => setConfig({ ...config, email: e.target.value })}
                />
              </div>
            )}

            {(config.notificationType === 'sms' || config.notificationType === 'both') && (
              <div className="form-group">
                <label>
                  <MessageSquare size={18} />
                  Téléphone
                </label>
                <input
                  type="tel"
                  placeholder="+33612345678"
                  value={config.phone}
                  onChange={(e) => setConfig({ ...config, phone: e.target.value })}
                />
              </div>
            )}

            <div className="form-group">
              <label>
                <Clock size={18} />
                Intervalle de vérification (secondes)
              </label>
              <input
                type="number"
                min="60"
                step="60"
                value={config.checkInterval}
                onChange={(e) => setConfig({ ...config, checkInterval: parseInt(e.target.value) })}
              />
            </div>

            <div className="button-group">
              <button
                className="btn btn-primary"
                onClick={handleSearch}
                disabled={loading}
              >
                Rechercher maintenant
              </button>
              <button
                className="btn btn-success"
                onClick={handleStartMonitor}
                disabled={loading}
              >
                <Play size={18} />
                Démarrer le monitoring
              </button>
            </div>
          </div>

          {searchResults && (
            <div className="results-section">
              <h2>Résultats de recherche</h2>
              <p className="results-summary">
                {searchResults.filtered} train(s) trouvé(s) sur {searchResults.total} au total
              </p>
              <div className="trains-list">
                {searchResults.trains.map((train, index) => (
                  <div key={index} className="train-card">
                    <div className="train-header">
                      <span className="train-number">Train {train.num}</span>
                      <span className="train-type">{train.type}</span>
                    </div>
                    <div className="train-details">
                      <div className="train-time">
                        <span className="time">{train.dep.substring(11, 16)}</span>
                        <span className="station">{train.orig}</span>
                      </div>
                      <div className="train-arrow">→</div>
                      <div className="train-time">
                        <span className="time">{train.arr.substring(11, 16)}</span>
                        <span className="station">{train.dest}</span>
                      </div>
                    </div>
                    <div className="train-footer">
                      <span className="places-count">{train.count} place(s) disponible(s)</span>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {Object.keys(monitors).length > 0 && (
            <div className="monitors-section">
              <h2>Monitorings actifs</h2>
              <div className="monitors-list">
                {Object.entries(monitors).map(([id, monitor]) => (
                  <div key={id} className="monitor-card">
                    <div className="monitor-header">
                      <span className="monitor-route">
                        {STATIONS[monitor.config.origin]} → {STATIONS[monitor.config.destination]}
                      </span>
                      <button
                        className="btn-stop"
                        onClick={() => handleStopMonitor(id)}
                      >
                        <Square size={16} />
                        Arrêter
                      </button>
                    </div>
                    <div className="monitor-details">
                      <p>Dates: {monitor.config.dates.map(d => d.substring(0, 10)).join(', ')}</p>
                      <p>Horaires: {monitor.config.time_range.start} - {monitor.config.time_range.end}</p>
                      <p>Notification: {monitor.config.notification_type}</p>
                      {monitor.last_notification && (
                        <p className="notification-info">
                          Dernière notification: {new Date(monitor.last_notification).toLocaleString('fr-FR')}
                          ({monitor.found_trains} train(s))
                        </p>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export default App;
