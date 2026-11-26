import React from 'react';
import {
  ResponsiveContainer,
  LineChart,
  Line,
  XAxis,
  YAxis,
  Tooltip,
  Legend,
  CartesianGrid,
  ReferenceArea
} from 'recharts';
import { TrendingDown, Clock, AlertTriangle, ShieldCheck } from 'lucide-react';

export default function SurgeForecastChart({ forecastData }) {
  if (!forecastData || !forecastData.forecast_timeline) {
    return (
      <div className="bg-slate-900/60 border border-slate-800 rounded-2xl p-8 text-center text-slate-500">
        Forecast will appear here once a route is estimated.
      </div>
    );
  }

  const { forecast_timeline, insights } = forecastData;
  const bestCab = insights?.best_window_cab;
  const bestAuto = insights?.best_window_auto;

  // Custom chart tooltip
  const CustomTooltip = ({ active, payload, label }) => {
    if (active && payload && payload.length) {
      return (
        <div className="bg-slate-950/95 border border-slate-700/80 rounded-xl p-3 shadow-2xl backdrop-blur-md text-xs">
          <div className="font-bold text-slate-200 border-b border-slate-800 pb-1.5 mb-2 flex items-center justify-between">
            <span>Time: {label}</span>
            {payload[0]?.payload?.is_peak && (
              <span className="text-[10px] text-amber-400 bg-amber-500/10 px-1.5 py-0.5 rounded border border-amber-500/30">
                Peak Rush
              </span>
            )}
          </div>
          <div className="space-y-1.5">
            {payload.map((entry, index) => (
              <div key={`tooltip-${index}`} className="flex items-center justify-between gap-4">
                <span className="flex items-center gap-1.5 font-medium" style={{ color: entry.color }}>
                  <span className="w-2 h-2 rounded-full" style={{ backgroundColor: entry.color }}></span>
                  {entry.name}:
                </span>
                <span className="font-bold text-slate-100">
                  ₹{entry.value}
                  <span className="text-slate-400 font-normal ml-1">
                    ({entry.payload.surges[entry.name]}x)
                  </span>
                </span>
              </div>
            ))}
          </div>
        </div>
      );
    }
    return null;
  };

  return (
    <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-5 shadow-xl space-y-4">
      {/* Header & Window Recommendations */}
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3">
        <div>
          <div className="flex items-center gap-2">
            <h3 className="text-base font-bold text-slate-100">12-Hour Surge Price Curve</h3>
            <span className="text-[10px] bg-emerald-500/10 text-emerald-400 border border-emerald-500/30 px-2 py-0.5 rounded-full font-bold">
              Hourly ML Forecast
            </span>
          </div>
          <p className="text-xs text-slate-400 mt-0.5">
            Visualizing hourly demand fluctuations to pick the cheapest departure window.
          </p>
        </div>

        {/* Highlighted Window Pill */}
        {bestCab && bestCab.savings > 0 ? (
          <div className="bg-emerald-950/60 border border-emerald-700/60 rounded-xl px-3 py-2 flex items-center gap-2 text-xs">
            <div className="w-7 h-7 rounded-lg bg-emerald-500/20 text-emerald-400 flex items-center justify-center shrink-0">
              <TrendingDown className="w-4 h-4" />
            </div>
            <div>
              <div className="text-emerald-400 font-bold">
                Save ₹{bestCab.savings} at {bestCab.time}!
              </div>
              <div className="text-[11px] text-slate-400">
                Cab drops to ₹{bestCab.price} ({bestCab.surge}x surge)
              </div>
            </div>
          </div>
        ) : (
          <div className="bg-slate-800/60 border border-slate-700/60 rounded-xl px-3 py-1.5 flex items-center gap-1.5 text-xs text-slate-300">
            <ShieldCheck className="w-4 h-4 text-emerald-400" />
            <span>Optimal time to travel is <b>Now</b></span>
          </div>
        )}
      </div>

      {/* Chart Canvas */}
      <div className="w-full h-64 sm:h-72">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={forecast_timeline} margin={{ top: 10, right: 10, left: -15, bottom: 0 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
            <XAxis
              dataKey="time_label"
              stroke="#64748b"
              fontSize={11}
              tickLine={false}
              axisLine={{ stroke: '#334155' }}
            />
            <YAxis
              stroke="#64748b"
              fontSize={11}
              tickLine={false}
              axisLine={{ stroke: '#334155' }}
              tickFormatter={(v) => `₹${v}`}
            />
            <Tooltip content={<CustomTooltip />} />
            <Legend
              wrapperStyle={{ paddingTop: '10px', fontSize: '12px' }}
              iconType="circle"
            />

            {/* Price Curves per Mode */}
            <Line
              type="monotone"
              dataKey="Bike Taxi"
              name="Bike Taxi"
              stroke="#F9A825"
              strokeWidth={2.5}
              dot={{ r: 3, fill: '#F9A825' }}
              activeDot={{ r: 5 }}
            />
            <Line
              type="monotone"
              dataKey="Auto"
              name="Auto"
              stroke="#10b981"
              strokeWidth={2.5}
              dot={{ r: 3, fill: '#10b981' }}
              activeDot={{ r: 5 }}
            />
            <Line
              type="monotone"
              dataKey="Mini Cab"
              name="Mini Cab"
              stroke="#38bdf8"
              strokeWidth={3}
              dot={{ r: 3.5, fill: '#38bdf8' }}
              activeDot={{ r: 6 }}
            />
            <Line
              type="monotone"
              dataKey="Sedan"
              name="Sedan"
              stroke="#a855f7"
              strokeWidth={2.5}
              strokeDasharray="4 2"
              dot={{ r: 3, fill: '#a855f7' }}
              activeDot={{ r: 5 }}
            />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
