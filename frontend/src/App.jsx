import { useEffect, useState } from "react";
import { getHealth, getMetadata, visualize } from "./services/api.js";
import ScoreBars from "./components/ScoreBars.jsx";
import WordHighlight from "./components/WordHighlight.jsx";
import LatencyChart from "./components/LatencyChart.jsx";
import ModelInfo from "./components/ModelInfo.jsx";

const EXAMPLES = [
  "Thank you for your help, this article is really well written.",
  "You are a stupid idiot and nobody wants you here.",
  "I will find you and hurt you.",
  "This edit is wrong, please check the sources before changing it.",
  "Shut up, you worthless piece of garbage.",
];

export default function App() {
  const [text, setText] = useState(EXAMPLES[1]);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [history, setHistory] = useState([]);
  const [health, setHealth] = useState(null);
  const [metadata, setMetadata] = useState(null);

  useEffect(() => {
    getHealth()
      .then((h) => {
        setHealth(h);
        if (h.model_loaded) return getMetadata().then(setMetadata);
      })
      .catch(() => setHealth(null));
  }, []);

  async function analyse(value = text) {
    if (!value.trim()) return;
    setLoading(true);
    setError("");
    try {
      const r = await visualize(value);
      setResult(r);
      setHistory((h) => [...h.slice(-19), { apiMs: r.latency_ms, roundTripMs: r.roundTripMs }]);
    } catch (e) {
      setError(e.message);
      setResult(null);
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="page">
      <header className="header">
        <h1>
          ToxiGuard <span className="muted">— détection de commentaires toxiques</span>
        </h1>
        <ModelInfo health={health} metadata={metadata} />
      </header>

      <section className="card">
        <textarea
          value={text}
          maxLength={5000}
          onChange={(e) => setText(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && e.ctrlKey && analyse()}
          placeholder="Collez un commentaire (en anglais)…"
        />
        <div className="actions">
          <span className="muted">{text.length} / 5000 · Ctrl+Entrée</span>
          <button onClick={() => analyse()} disabled={loading || !text.trim()}>
            {loading ? "Analyse…" : "Analyser"}
          </button>
        </div>
        <div className="examples">
          {EXAMPLES.map((example) => (
            <button
              key={example}
              className="chip"
              onClick={() => {
                setText(example);
                analyse(example);
              }}
            >
              {example.length > 40 ? `${example.slice(0, 40)}…` : example}
            </button>
          ))}
        </div>
      </section>

      {error && <div className="error">Erreur {error}</div>}

      {result && (
        <div className="grid">
          <section className="card">
            <div className={`verdict ${result.flagged ? "bad" : "good"}`}>
              {result.flagged ? "⚠ À vérifier par un modérateur" : "✓ Commentaire acceptable"}
            </div>
            <ScoreBars scores={result.scores} threshold={result.threshold} />
          </section>
          <section className="card">
            <h2>Pourquoi ?</h2>
            <WordHighlight words={result.words} />
            <h2>Latence</h2>
            <p className="latency">
              <strong>{result.latency_ms} ms</strong> modèle · <strong>{result.roundTripMs} ms</strong>{" "}
              aller-retour
            </p>
            <LatencyChart history={history} />
          </section>
        </div>
      )}
    </main>
  );
}
