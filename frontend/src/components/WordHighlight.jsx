// Rouge = le mot pousse vers "toxique", vert = vers "non toxique" (poids TF-IDF x coefficient).
export default function WordHighlight({ words }) {
  const max = Math.max(...words.map((w) => Math.abs(w.weight)), 1e-6);
  return (
    <p className="words">
      {words.map((w, i) => {
        const alpha = Math.min(Math.abs(w.weight) / max, 1) * 0.75;
        const color = w.weight > 0 ? `rgba(229, 72, 77, ${alpha})` : `rgba(48, 164, 108, ${alpha})`;
        return (
          <span key={i} className="word" style={{ background: color }} title={`poids ${w.weight}`}>
            {w.word}
          </span>
        );
      })}
    </p>
  );
}
