import React from 'react';
import { Navigation, CloudRain, Clock, MapPin } from 'lucide-react';

export default function RouteSummaryCard({ route, isRaining, bookingTimeLabel }) {
  if (!route) return null;

  return (
    <div className="bg-slate-900/90 border border-slate-800 rounded-3xl p-4 sm:p-5 shadow-xl backdrop-blur-sm overflow-hidden relative">
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3 border-b border-slate-800/80 pb-3 mb-3">
        {/* Origin & Destination */}
        <div className="flex items-center gap-3">
          <div className="w-9 h-9 rounded-xl bg-emerald-500/10 text-emerald-400 flex items-center justify-center shrink-0 border border-emerald-500/20">
            <Navigation className="w-4 h-4" />
          </div>
          <div>
            <div className="flex items-center flex-wrap gap-1.5 text-xs text-slate-300">
              <span className="font-bold text-slate-100">{route.origin_name}</span>
              <span className="text-emerald-400 font-bold">➔</span>
              <span className="font-bold text-slate-100">{route.destination_name}</span>
            </div>
            <div className="flex items-center flex-wrap gap-2 mt-1">
              <span className="text-[10px] text-slate-400 bg-slate-950/80 px-2 py-0.5 rounded-md border border-slate-800">
                Source: {route.routing_source}
              </span>
              {route.is_intercity && (
                <span className="text-[10px] text-amber-400 bg-amber-500/10 px-2 py-0.5 rounded-md border border-amber-500/30">
                  Intercity Highway Route
                </span>
              )}
              {bookingTimeLabel && (
                <span className="text-[10px] text-emerald-400 bg-emerald-500/10 px-2 py-0.5 rounded-md border border-emerald-500/30 flex items-center gap-1">
                  <Clock className="w-3 h-3" /> Booking for: {bookingTimeLabel}
                </span>
              )}
              {isRaining && (
                <span className="text-[10px] text-blue-400 bg-blue-500/10 px-2 py-0.5 rounded-md border border-blue-500/30 flex items-center gap-1">
                  <CloudRain className="w-2.5 h-2.5" /> Rain Surge Active
                </span>
              )}
            </div>
          </div>
        </div>

        {/* Distance & Duration Badges */}
        <div className="flex items-center gap-2 self-stretch sm:self-auto justify-end">
          <div className="bg-slate-950/90 border border-slate-800 px-3 py-1.5 rounded-xl text-center min-w-[70px]">
            <div className="text-[10px] uppercase tracking-wider text-slate-500 font-bold">Distance</div>
            <div className="text-xs sm:text-sm font-black text-slate-100">{route.distance_km} km</div>
          </div>
          <div className="bg-slate-950/90 border border-slate-800 px-3 py-1.5 rounded-xl text-center min-w-[70px]">
            <div className="text-[10px] uppercase tracking-wider text-slate-500 font-bold">Est. Time</div>
            <div className="text-xs sm:text-sm font-black text-emerald-400">
              {route.duration_min > 120 
                ? `${Math.floor(route.duration_min / 60)}h ${Math.round(route.duration_min % 60)}m`
                : `~${Math.round(route.duration_min)} mins`}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
