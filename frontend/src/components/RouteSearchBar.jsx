import React, { useState } from 'react';
import { Search, MapPin, Navigation, ArrowLeftRight, Clock, Calendar, CloudRain, Sparkles } from 'lucide-react';

export default function RouteSearchBar({
  origin,
  setOrigin,
  destination,
  setDestination,
  bookingTime,
  setBookingTime,
  bookingDate,
  setBookingDate,
  isRaining,
  setIsRaining,
  onSearch,
  isLoading,
  landmarks = []
}) {
  const [isScheduled, setIsScheduled] = useState(false);

  const popularRoutes = [
    { from: "Delhi", to: "Mumbai", label: "Delhi ➔ Mumbai (Intercity)" },
    { from: "Malviya Nagar", to: "New Delhi Railway Station", label: "Malviya Nagar ➔ NDLS" },
    { from: "Cyber Hub, Gurugram", to: "Connaught Place", label: "Cyber Hub ➔ CP" },
    { from: "Indiranagar", to: "Kempegowda International Airport", label: "Indiranagar ➔ BLR Airport" },
    { from: "Bandra Kurla Complex", to: "Chhatrapati Shivaji Airport", label: "BKC ➔ Mumbai Airport" },
  ];

  const handleSwap = () => {
    const temp = origin;
    setOrigin(destination);
    setDestination(temp);
  };

  const handleFormSubmit = (e) => {
    e.preventDefault();
    if (!origin.trim() || !destination.trim() || isLoading) return;
    onSearch({
      origin: origin.trim(),
      destination: destination.trim(),
      bookingTime: isScheduled ? bookingTime : null,
      bookingDate: isScheduled ? bookingDate : null,
      isRaining
    });
  };

  const handleChipClick = (route) => {
    setOrigin(route.from);
    setDestination(route.to);
    onSearch({
      origin: route.from,
      destination: route.to,
      bookingTime: isScheduled ? bookingTime : null,
      bookingDate: isScheduled ? bookingDate : null,
      isRaining
    });
  };

  return (
    <div className="bg-slate-900/90 border border-slate-800 rounded-3xl p-4 sm:p-5 shadow-2xl backdrop-blur-md relative z-20">
      <form onSubmit={handleFormSubmit} className="space-y-4">
        {/* Main Row: Inputs + Time + Search Button */}
        <div className="grid grid-cols-1 md:grid-cols-12 gap-3 items-center">
          
          {/* Pickup Input (4 cols) */}
          <div className="md:col-span-4 relative">
            <label className="block text-[11px] font-bold uppercase tracking-wider text-slate-400 mb-1 flex items-center gap-1">
              <MapPin className="w-3.5 h-3.5 text-emerald-400" />
              Pickup Location
            </label>
            <div className="relative">
              <input
                type="text"
                value={origin}
                onChange={(e) => setOrigin(e.target.value)}
                placeholder="Enter city or landmark (e.g. Delhi)"
                className="w-full bg-slate-950/80 border border-slate-800 rounded-xl px-3.5 py-2.5 text-xs text-slate-100 placeholder-slate-500 focus:outline-none focus:border-emerald-500/80 focus:ring-1 focus:ring-emerald-500/50"
                required
              />
            </div>
          </div>

          {/* Swap Button (1 col) */}
          <div className="md:col-span-1 flex items-end justify-center pb-0.5">
            <button
              type="button"
              onClick={handleSwap}
              className="p-2.5 rounded-xl bg-slate-800/80 hover:bg-slate-700/80 text-slate-300 hover:text-emerald-400 border border-slate-700/60 transition-all shadow-sm"
              title="Swap Locations"
            >
              <ArrowLeftRight className="w-4 h-4" />
            </button>
          </div>

          {/* Destination Input (4 cols) */}
          <div className="md:col-span-4 relative">
            <label className="block text-[11px] font-bold uppercase tracking-wider text-slate-400 mb-1 flex items-center gap-1">
              <Navigation className="w-3.5 h-3.5 text-emerald-400" />
              Drop-off Location
            </label>
            <div className="relative">
              <input
                type="text"
                value={destination}
                onChange={(e) => setDestination(e.target.value)}
                placeholder="Enter city or landmark (e.g. Mumbai)"
                className="w-full bg-slate-950/80 border border-slate-800 rounded-xl px-3.5 py-2.5 text-xs text-slate-100 placeholder-slate-500 focus:outline-none focus:border-emerald-500/80 focus:ring-1 focus:ring-emerald-500/50"
                required
              />
            </div>
          </div>

          {/* Search Button (3 cols) */}
          <div className="md:col-span-3 flex items-end">
            <button
              type="submit"
              disabled={isLoading || !origin.trim() || !destination.trim()}
              className="w-full bg-emerald-500 hover:bg-emerald-400 disabled:bg-slate-800 text-slate-950 disabled:text-slate-500 font-bold py-2.5 px-4 rounded-xl text-xs flex items-center justify-center gap-2 shadow-lg shadow-emerald-500/20 transition-all shrink-0"
            >
              <Search className="w-4 h-4 stroke-[2.5]" />
              <span>{isLoading ? 'Estimating...' : 'Search Fares'}</span>
            </button>
          </div>
        </div>

        {/* Secondary Controls: Time Scheduling + Rain Toggle */}
        <div className="pt-3 border-t border-slate-800/80 flex flex-wrap items-center justify-between gap-3 text-xs">
          {/* Booking Time Options */}
          <div className="flex items-center flex-wrap gap-2">
            <span className="text-[11px] font-semibold text-slate-400 flex items-center gap-1">
              <Clock className="w-3.5 h-3.5 text-emerald-400" />
              Departure:
            </span>

            {/* Now vs Scheduled Toggle */}
            <div className="bg-slate-950/90 p-0.5 rounded-lg border border-slate-800 flex items-center">
              <button
                type="button"
                onClick={() => setIsScheduled(false)}
                className={`px-2.5 py-1 rounded-md text-[11px] font-semibold transition-all ${
                  !isScheduled
                    ? 'bg-emerald-500 text-slate-950 font-bold shadow'
                    : 'text-slate-400 hover:text-slate-200'
                }`}
              >
                Book Now
              </button>
              <button
                type="button"
                onClick={() => setIsScheduled(true)}
                className={`px-2.5 py-1 rounded-md text-[11px] font-semibold transition-all ${
                  isScheduled
                    ? 'bg-emerald-500 text-slate-950 font-bold shadow'
                    : 'text-slate-400 hover:text-slate-200'
                }`}
              >
                Schedule Time
              </button>
            </div>

            {/* Time & Date Pickers if Scheduled */}
            {isScheduled && (
              <div className="flex items-center gap-2 animate-fadeIn">
                <input
                  type="time"
                  value={bookingTime}
                  onChange={(e) => setBookingTime(e.target.value)}
                  className="bg-slate-950 border border-slate-700 rounded-lg px-2 py-1 text-[11px] text-slate-100 focus:outline-none focus:border-emerald-500"
                />
                <select
                  value={bookingDate}
                  onChange={(e) => setBookingDate(e.target.value)}
                  className="bg-slate-950 border border-slate-700 rounded-lg px-2 py-1 text-[11px] text-slate-100 focus:outline-none focus:border-emerald-500"
                >
                  <option value="today">Today</option>
                  <option value="tomorrow">Tomorrow</option>
                </select>
              </div>
            )}
          </div>

          {/* Rain Simulation Toggle */}
          <button
            type="button"
            onClick={() => setIsRaining(!isRaining)}
            className={`flex items-center gap-1.5 px-3 py-1 rounded-lg text-xs font-semibold border transition-all ${
              isRaining
                ? 'bg-blue-500/20 text-blue-300 border-blue-500/50 shadow-sm'
                : 'bg-slate-800/60 text-slate-400 border-slate-700/60 hover:text-slate-200'
            }`}
          >
            <CloudRain className={`w-3.5 h-3.5 ${isRaining ? 'text-blue-400 animate-bounce' : ''}`} />
            <span>Monsoon Rain Surge: {isRaining ? 'Active (+35%)' : 'Off'}</span>
          </button>
        </div>

        {/* Quick Route Suggestions */}
        <div className="flex items-center gap-2 overflow-x-auto no-scrollbar pt-1">
          <span className="text-[10px] font-bold uppercase tracking-wider text-slate-500 shrink-0">Popular:</span>
          {popularRoutes.map((r, i) => (
            <button
              key={i}
              type="button"
              onClick={() => handleChipClick(r)}
              className="text-[11px] text-slate-400 hover:text-emerald-300 bg-slate-950/70 hover:bg-slate-800 border border-slate-800 rounded-full px-2.5 py-0.5 whitespace-nowrap transition-all shrink-0"
            >
              {r.label}
            </button>
          ))}
        </div>
      </form>
    </div>
  );
}
