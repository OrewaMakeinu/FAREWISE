import React, { useState } from 'react';
import { Zap, Sparkles, CheckCircle2 } from 'lucide-react';

export default function FareComparison({ comparisonData }) {
  const [activeTab, setActiveTab] = useState('All');

  if (!comparisonData || !comparisonData.all_options) {
    return (
      <div className="bg-slate-900/60 border border-slate-800 rounded-2xl p-8 text-center text-slate-500">
        Enter locations above or ask the AI chatbot to view live multi-platform fares.
      </div>
    );
  }

  const { all_options, recommendations } = comparisonData;
  const cheapestOverall = recommendations?.cheapest_overall;

  const categories = ['All', 'Bike Taxi', 'Auto', 'Mini Cab', 'Sedan'];

  const filteredOptions = activeTab === 'All'
    ? all_options
    : all_options.filter((opt) => opt.category === activeTab);

  return (
    <div className="space-y-4">
      {/* Category Tabs */}
      <div className="flex items-center justify-between flex-wrap gap-2">
        <div className="flex items-center gap-1.5 bg-slate-950/70 p-1 rounded-xl border border-slate-800">
          {categories.map((cat) => (
            <button
              key={cat}
              onClick={() => setActiveTab(cat)}
              className={`px-3 py-1.5 text-xs font-semibold rounded-lg transition-all ${
                activeTab === cat
                  ? 'bg-emerald-500 text-slate-950 shadow-md font-bold'
                  : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800/40'
              }`}
            >
              {cat}
            </button>
          ))}
        </div>

        <div className="text-xs text-slate-400 flex items-center gap-1">
          <Sparkles className="w-3.5 h-3.5 text-emerald-400 shrink-0" />
          <span>GST & Platform Fee Included</span>
        </div>
      </div>

      {/* Grid of Fare Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
        {filteredOptions.map((opt, idx) => {
          const isBest = cheapestOverall && opt.platform === cheapestOverall.platform && opt.vehicle_key === cheapestOverall.vehicle_key;
          const isHighSurge = opt.surge_multiplier >= 1.5;
          const isModerateSurge = opt.surge_multiplier > 1.15 && opt.surge_multiplier < 1.5;

          // Platform styling
          const platformBrand = {
            rapido: { badge: 'bg-amber-500/10 text-amber-400 border-amber-500/30', label: 'Rapido' },
            uber: { badge: 'bg-slate-800 text-slate-200 border-slate-700', label: 'Uber' },
            ola: { badge: 'bg-emerald-500/10 text-emerald-400 border-emerald-500/30', label: 'Ola' },
          }[opt.platform] || { badge: 'bg-slate-800 text-slate-200', label: opt.platform };

          return (
            <div
              key={`${opt.platform}-${opt.vehicle_key}-${idx}`}
              className={`rounded-2xl p-4 transition-all duration-200 border relative ${
                isBest
                  ? 'bg-gradient-to-b from-emerald-950/40 to-slate-900 border-emerald-500/60 shadow-lg shadow-emerald-500/10 ring-1 ring-emerald-500/40'
                  : 'bg-slate-900/80 border-slate-800 hover:border-slate-700 hover:bg-slate-900'
              }`}
            >
              {/* Header inside the card without negative margins */}
              <div className="flex items-start justify-between gap-2">
                <div className="space-y-1">
                  <div className="flex items-center flex-wrap gap-1.5">
                    <span className={`text-[10px] font-bold uppercase tracking-wider px-2 py-0.5 rounded border ${platformBrand.badge}`}>
                      {platformBrand.label}
                    </span>
                    <span className="text-xs text-slate-400 font-medium">{opt.category}</span>
                    
                    {/* Safe in-card Best Pick Badge */}
                    {isBest && (
                      <span className="bg-emerald-500 text-slate-950 text-[10px] font-black uppercase tracking-wider px-2 py-0.5 rounded-full flex items-center gap-1 shadow-sm">
                        <CheckCircle2 className="w-2.5 h-2.5 shrink-0" /> Cheapest
                      </span>
                    )}
                  </div>
                  <h4 className="text-base font-bold text-slate-100 flex items-center gap-1.5">
                    {opt.display_name}
                  </h4>
                </div>

                {/* Price Display */}
                <div className="text-right shrink-0">
                  <div className="text-2xl font-black text-slate-100 flex items-baseline justify-end">
                    <span className="text-emerald-400 text-lg mr-0.5">₹</span>
                    {opt.estimated_fare}
                  </div>
                  <div className="text-[11px] text-slate-400">
                    Base: ₹{opt.base_fare_inr}
                  </div>
                </div>
              </div>

              {/* Bottom Specs: Surge Multiplier & ETA */}
              <div className="mt-4 pt-3 border-t border-slate-800/80 flex items-center justify-between text-xs">
                {/* Surge Badge */}
                <div className="flex items-center gap-1.5">
                  <span
                    className={`inline-flex items-center gap-1 font-semibold px-2 py-0.5 rounded-full text-[11px] border ${
                      isHighSurge
                        ? 'bg-red-500/15 text-red-400 border-red-500/30'
                        : isModerateSurge
                        ? 'bg-yellow-500/15 text-yellow-300 border-yellow-500/30'
                        : 'bg-emerald-500/10 text-emerald-400 border-emerald-500/20'
                    }`}
                  >
                    <Zap className="w-2.5 h-2.5 shrink-0" />
                    {opt.surge_multiplier}x {opt.surge_level}
                  </span>
                </div>

                {/* Pickup ETA */}
                <div className="text-slate-400 flex items-center gap-1 font-medium">
                  <span>Pickup ETA:</span>
                  <span className="text-slate-200 font-bold">~{opt.eta_mins} mins</span>
                </div>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
