// Courbe des dernières latences : côté API (modèle) et aller-retour navigateur.
export default function LatencyChart({ history }) {
  if (history.length < 2) return <p className="muted">La courbe apparaît après 2 analyses.</p>;
  const width = 320;
  const height = 90;
  const max = Math.max(...history.map((h) => h.roundTripMs), 1);
  const line = (key) =>
    history
      .map((h, i) => `${(i / (history.length - 1)) * width},${height - (h[key] / max) * (height - 10)}`)
      .join(" ");
  return (
    <svg viewBox={`0 0 ${width} ${height}`} className="chart" role="img" aria-label="Latences">
      <polyline points={line("roundTripMs")} className="line-trip" />
      <polyline points={line("apiMs")} className="line-api" />
      <text x="4" y="12" className="chart-text">max {max} ms</text>
    </svg>
  );
}
