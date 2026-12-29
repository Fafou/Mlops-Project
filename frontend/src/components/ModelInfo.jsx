export default function ModelInfo({ health, metadata }) {
  if (!health) return <span className="badge badge-off">API injoignable</span>;
  if (!health.model_loaded) return <span className="badge badge-off">Modèle non chargé (503)</span>;
  const m = metadata?.metrics ?? {};
  return (
    <div className="model-info">
      <span className="badge badge-on">
        {metadata?.name ?? "toxiguard"} · {health.model_version} · {metadata?.source}
      </span>
      {m.roc_auc_macro !== undefined && (
        <span className="muted">
          ROC-AUC {m.roc_auc_macro} · F1 {m.f1_macro} · rappel {m.recall_macro}
        </span>
      )}
    </div>
  );
}
