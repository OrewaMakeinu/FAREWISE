import React, { useState, useEffect } from 'react';
import Navbar from './components/Navbar';
import RouteSearchBar from './components/RouteSearchBar';
import ChatInterface from './components/ChatInterface';
import RouteSummaryCard from './components/RouteSummaryCard';
import FareComparison from './components/FareComparison';
import SurgeForecastChart from './components/SurgeForecastChart';
import { estimateFares, forecastSurge, sendChatMessage, fetchLandmarks } from './services/api';
import { Layers } from 'lucide-react';

export default function App() {
  const [activeCity, setActiveCity] = useState('Delhi NCR');
  const [isRaining, setIsRaining] = useState(false);
  const [isLoading, setIsLoading] = useState(false);

  // Manual Search Bar State
  const [origin, setOrigin] = useState('Malviya Nagar');
  const [destination, setDestination] = useState('New Delhi Railway Station');
  const [bookingTime, setBookingTime] = useState('21:00');
  const [bookingDate, setBookingDate] = useState('today');
  const [bookingTimeLabel, setBookingTimeLabel] = useState('Now');
  const [landmarks, setLandmarks] = useState([]);

  // Active route & comparison state
  const [activeRoute, setActiveRoute] = useState(null);
  const [comparisonData, setComparisonData] = useState(null);
  const [forecastData, setForecastData] = useState(null);

  // Chat message thread
  const [messages, setMessages] = useState([
    {
      sender: 'bot',
      text: "👋 **Namaste! I'm FareWise AI**, your personal ride-fare & surge intelligence assistant.\n\nI compare live fares across **Rapido, Uber, and Ola** and forecast hourly surge trends. You can search any route manually above (e.g. **Delhi to Mumbai**) or ask me questions directly in chat!",
      time: 'Just now'
    }
  ]);

  // Load landmarks and initial route on mount
  useEffect(() => {
    loadLandmarksList();
    handleSearch({
      origin: "Malviya Nagar",
      destination: "New Delhi Railway Station",
      bookingTime: null,
      bookingDate: null,
      isRaining: false
    });
  }, []);

  const loadLandmarksList = async () => {
    try {
      const data = await fetchLandmarks();
      setLandmarks(data);
    } catch (e) {
      console.error("Failed to load landmarks:", e);
    }
  };

  const handleSearch = async (params) => {
    const { origin: orig, destination: dest, bookingTime: bTime, bookingDate: bDate, isRaining: rain } = params;
    setIsLoading(true);

    try {
      const comp = await estimateFares(orig, dest, rain, bTime, bDate);
      const fc = await forecastSurge(orig, dest, rain, bTime, bDate);
      
      setActiveRoute(comp.route);
      setComparisonData(comp);
      setForecastData(fc);
      setOrigin(orig);
      setDestination(dest);

      if (bTime) {
        setBookingTimeLabel(`${bTime} (${bDate || 'Today'})`);
      } else {
        setBookingTimeLabel('Now');
      }
    } catch (err) {
      console.error("Search error:", err);
    } finally {
      setIsLoading(false);
    }
  };

  const handleSendMessage = async (text) => {
    const userMsg = {
      sender: 'user',
      text,
      time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
    };
    setMessages((prev) => [...prev, userMsg]);
    setIsLoading(true);

    try {
      const result = await sendChatMessage(text);
      if (result) {
        const botMsg = {
          sender: 'bot',
          text: result.reply,
          time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
        };
        setMessages((prev) => [...prev, botMsg]);

        if (result.comparison_data) {
          setComparisonData(result.comparison_data);
          setActiveRoute(result.comparison_data.route);
          setOrigin(result.comparison_data.route.origin_name);
          setDestination(result.comparison_data.route.destination_name);
        }
        if (result.forecast_data) {
          setForecastData(result.forecast_data);
        }
      }
    } catch (err) {
      console.error("Chat error:", err);
      setMessages((prev) => [
        ...prev,
        {
          sender: 'bot',
          text: "⚠️ Sorry, I encountered a temporary connection issue. Please verify the backend is running.",
          time: 'Just now'
        }
      ]);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex flex-col bg-slate-950 text-slate-100 font-['Plus_Jakarta_Sans',sans-serif]">
      {/* Top Navigation */}
      <Navbar
        activeCity={activeCity}
        setActiveCity={setActiveCity}
        isRaining={isRaining}
        setIsRaining={setIsRaining}
      />

      {/* Main Content Area */}
      <main className="flex-1 max-w-7xl w-full mx-auto p-3 sm:p-5 lg:p-6 space-y-5">
        
        {/* Prominent Manual Route & Booking Time Search Bar */}
        <RouteSearchBar
          origin={origin}
          setOrigin={setOrigin}
          destination={destination}
          setDestination={setDestination}
          bookingTime={bookingTime}
          setBookingTime={setBookingTime}
          bookingDate={bookingDate}
          setBookingDate={setBookingDate}
          isRaining={isRaining}
          setIsRaining={setIsRaining}
          onSearch={handleSearch}
          isLoading={isLoading}
          landmarks={landmarks}
        />

        {/* Split Screen Layout: Left AI Chat, Right Analytics */}
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-5 items-start">
          
          {/* Left Column: Conversational AI Agent (5 Cols) */}
          <section className="lg:col-span-5 order-2 lg:order-1">
            <ChatInterface
              messages={messages}
              onSendMessage={handleSendMessage}
              isLoading={isLoading}
            />
          </section>

          {/* Right Column: Live Fare Matrix & Hourly Surge Trend (7 Cols) */}
          <section className="lg:col-span-7 space-y-5 order-1 lg:order-2">
            {/* Active Route Summary */}
            <RouteSummaryCard
              route={activeRoute}
              isRaining={isRaining}
              bookingTimeLabel={bookingTimeLabel}
            />

            {/* 12-Hour Hourly Surge Trend Chart */}
            <SurgeForecastChart forecastData={forecastData} />

            {/* Multi-Platform Multi-Mode Comparison Cards */}
            <div className="space-y-3">
              <div className="flex items-center justify-between">
                <h3 className="text-base font-bold text-slate-100 flex items-center gap-2">
                  <Layers className="w-4 h-4 text-emerald-400" />
                  Live Fare Comparison Matrix
                </h3>
                <span className="text-xs text-slate-400">Rapido vs Uber vs Ola</span>
              </div>
              <FareComparison comparisonData={comparisonData} />
            </div>
          </section>
        </div>
      </main>
    </div>
  );
}
