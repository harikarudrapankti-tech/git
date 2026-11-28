'import = React {useState, useEffect}';
export function VirtualIoTSimulator() {
  const [isOffline, setIsOffline] = useState(false);
  const [offlineQueue, setOfflineQueue] = useState(0);
  const [bins, setBins] = useState([
    { id: 1, name: "Agri-Mandi Compost Pit", type: "Organic", fill: 68, temp: 52, moisture: 45 },
    { id: 2, name: "Main Chowk Plastic Bin", type: "Plastic", fill: 82, temp: 31, moisture: 10 },
    { id: 3, name: "Farm Pesticide Drop Bin", type: "Hazardous", fill: 35, temp: 29, moisture: 8 },
  ]);

  // Subtle realistic sensor jitter every 3 seconds
  useEffect(() => {
    const timer = setInterval(() => {
      setBins((prev) =>
        prev.map((b) => ({
          ...b,
          temp: +(b.temp + (Math.random() * 0.4 - 0.2)).toFixed(1),
        }))
      );
      if (isOffline) setOfflineQueue((q) => q + 1);
    }, 3000);
    return () => clearInterval(timer);
  }, [isOffline]);

  const updateFill = (id, newFill) => {
    setBins((prev) => prev.map((b) => (b.id === id ? { ...b, fill: Number(newFill) } : b)));
    if (isOffline) setOfflineQueue((q) => q + 1);
  };

  const toggleNetwork = () => {
    if (isOffline) {
      setOfflineQueue(0); // Flush queue on reconnect
    }
    setIsOffline(!isOffline);
  };

  return (
    <div className="p-6 max-w-4xl mx-auto bg-slate-50 rounded-xl border border-slate-200 space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold text-slate-800">Virtual Rural IoT Telemetry</h2>
          <p className="text-sm text-slate-500">Live simulated edge nodes across Panchayat wards</p>
        </div>

        <button
          onClick={toggleNetwork}
          className={`px-4 py-2 rounded-lg font-medium text-sm transition ${
            isOffline ? "bg-amber-600 text-white" : "bg-emerald-600 text-white"
          }`}
        >
          {isOffline ? ` Offline (Buffered: ${offlineQueue} packets)` : "🟢 Edge Nodes Online"}
        </button>
      </div>

      {/* Live Alerts */}
      <div className="space-y-2">
        {bins
          .filter((b) => b.fill >= 80)
          .map((b) => (
            <div key={b.id} className="p-3 bg-red-100 border-l-4 border-red-600 text-red-900 rounded text-sm font-medium">
               DISPATCH ALERT: {b.name} ({b.type}) reached {b.fill}% capacity. Pickup tractor assigned!
            </div>
          ))}
      </div>

      {/* Sensor Cards + Simulator Sliders */}
      <div className="grid md:grid-cols-3 gap-4">
        {bins.map((bin) => (
          <div key={bin.id} className="p-4 bg-white rounded-lg shadow-sm border border-slate-200 space-y-3">
            <div className="flex justify-between items-start">
              <h3 className="font-semibold text-slate-800">{bin.name}</h3>
              <span className="text-xs px-2 py-1 rounded bg-slate-100 text-slate-600">{bin.type}</span>
            </div>

            <div className="text-2xl font-bold text-slate-900">{bin.fill}% Full</div>
            <div className="w-full bg-slate-200 h-2.5 rounded-full overflow-hidden">
              <div
                className={`h-full transition-all ${bin.fill >= 80 ? "bg-red-500" : "bg-emerald-500"}`}
                style={{ width: `${bin.fill}%` }}
              />
            </div>

            <div className="text-xs text-slate-500 flex justify-between">
              <span> {bin.temp}</span>
              <span> {bin.moisture}</span>
            </div>

            <div className="pt-2 border-t border-slate-100">
              <label className="text-xs text-slate-400 block mb-1">Simulate Fill Level:</label>
              <input
                type="range"
                min="0"
                max="100"
                value={bin.fill}
                onChange={(e) => updateFill(bin.id, e.target.value)}
                className="w-full accent-emerald-600 cursor-pointer"
              />
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}