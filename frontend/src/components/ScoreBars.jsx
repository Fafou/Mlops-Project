const NAMES = {
  toxic: "Toxique",
  severe_toxic: "Très toxique",
  obscene: "Obscène",
  threat: "Menace",
  insult: "Insulte",
  identity_hate: "Haine identitaire",
};

export default function ScoreBars({ scores, threshold }) {
  return (
    <div className="bars">
      {Object.entries(scores).map(([label, score]) => (
        <div key={label} className="bar-row">
          <span className="bar-label">{NAMES[label] ?? label}</span>
          <div className="bar-track">
            <div
              className={`bar-fill ${score >= threshold ? "over" : ""}`}
              style={{ width: `${Math.round(score * 100)}%` }}
            />
            <div className="bar-threshold" style={{ left: `${threshold * 100}%` }} />
          </div>
          <span className="bar-value">{(score * 100).toFixed(1)} %</span>
        </div>
      ))}
    </div>
  );
}
