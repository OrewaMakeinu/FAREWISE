import React from 'react';
import { Compass, Sparkles, CloudRain, Clock, ShieldCheck } from 'lucide-react';

export default function Navbar({ activeCity, setActiveCity, isRaining, setIsRaining }) {
  const cities = ['Delhi NCR', 'Bengaluru', 'Mumbai', 'Jaipur'];

  return (
    <header className="border-b border-slate-800 bg-slate-900/80 backdrop-blur-md sticky top-0 z-50 px-4 lg:px-8 py-3">
      <div className="max-w-7xl mx-auto flex flex-col sm:flex-row items-center justify-between gap-3">
        {/* Brand */}
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-emerald-500 to-teal-400 flex items-center justify-center shadow-lg shadow-emerald-500/20 text-slate-950 font-black text-xl">
            ₹
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h1 className="text-xl font-bold bg-gradient-to-r from-emerald-400 to-teal-200 bg-clip-text text-transparent">
                FareWise AI
              </h1>
              <span className="text-[10px] uppercase font-bold tracking-wider px-2 py-0.5 rounded-full bg-emerald-500/10 text-emerald-400 border border-emerald-500/30">
                Live Indian Surge Predictor
              </span>
            </div>
            <p className="text-xs text-slate-400">Rapido • Uber • Ola Multi-Mode Price Intelligence</p>
          </div>
        </div>

        {/* City Filter & Weather Controls */}
        <div className="flex items-center flex-wrap gap-2">
          {/* City selector pills */}
          <div className="flex items-center bg-slate-950/70 p-1 rounded-lg border border-slate-800">
            {cities.map((city) => (
              <button
                key={city}
                onClick={() => setActiveCity(city)}
                className={`px-2.5 py-1 text-xs font-medium rounded-md transition-all ${
                  activeCity === city
                    ? 'bg-emerald-500 text-slate-950 shadow font-semibold'
                    : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800/50'
                }`}
              >
                {city}
              </button>
            ))}
          </div>

          {/* Rain Surge Toggle */}
          <button
            onClick={() => setIsRaining(!isRaining)}
            className={`flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold border transition-all ${
              isRaining
                ? 'bg-blue-500/20 text-blue-300 border-blue-500/50 shadow-md shadow-blue-500/10 animate-pulse'
                : 'bg-slate-800/60 text-slate-400 border-slate-700/60 hover:text-slate-200'
            }`}
            title="Simulate Rain Surge"
          >
            <CloudRain className={`w-3.5 h-3.5 ${isRaining ? 'text-blue-400' : ''}`} />
            <span>Rain Surge: {isRaining ? 'ON' : 'OFF'}</span>
          </button>

          {/* ML Status Badge */}
          <div className="hidden lg:flex items-center gap-1.5 text-xs text-emerald-400 bg-emerald-950/40 border border-emerald-800/50 px-2.5 py-1.5 rounded-lg">
            <span className="w-2 h-2 rounded-full bg-emerald-400 animate-ping"></span>
            <span>ML Model Active (MAE 0.02)</span>
          </div>
        </div>
      </div>
    </header>
  );
}
