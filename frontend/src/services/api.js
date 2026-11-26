const API_BASE = '/api';

export async function fetchLandmarks() {
  const res = await fetch(`${API_BASE}/locations`);
  const data = await res.json();
  return data.data || [];
}

export async function estimateFares(origin, destination, isRaining = false, bookingTime = null, bookingDate = null) {
  const res = await fetch(`${API_BASE}/routes/estimate`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      origin,
      destination,
      is_raining: isRaining,
      booking_time: bookingTime,
      booking_date: bookingDate
    })
  });
  const data = await res.json();
  return data.data;
}

export async function forecastSurge(origin, destination, isRaining = false, startTime = null, startDate = null) {
  const res = await fetch(`${API_BASE}/routes/forecast`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      origin,
      destination,
      is_raining: isRaining,
      start_time: startTime,
      start_date: startDate
    })
  });
  const data = await res.json();
  return data.data;
}

export async function sendChatMessage(message) {
  const res = await fetch(`${API_BASE}/chat`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ message })
  });
  const data = await res.json();
  return data.data;
}
