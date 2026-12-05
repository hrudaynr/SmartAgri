import { useState } from "react";

// const API_BASE_URL = "http://127.0.0.1:8000";
import { API_BASE_URL } from "./api";

type SoilFinding = {
  parameter: string;
  status: string;
  message: string;
};

type SoilAnalysisResponse = {
  success: boolean;
  assessment_type: string;
  soil_health_score: number;
  score_label: string;
  measurements: {
    ph: number;
    nitrogen_mg_kg: number;
    phosphorus_mg_kg: number;
    potassium_mg_kg: number;
    organic_carbon_percent: number;
  };
  summary: {
    ph_status: string;
    nutrient_status: {
      nitrogen: string;
      phosphorus: string;
      potassium: string;
    };
    organic_carbon_status: string;
  };
  findings: SoilFinding[];
  alerts: string[];
  recommendations: string[];
  limitations: string[];
};

function SoilAnalysis() {
  const [ph, setPh] = useState(6.5);
  const [nitrogen, setNitrogen] = useState(50);
  const [phosphorus, setPhosphorus] = useState(40);
  const [potassium, setPotassium] = useState(40);
  const [organicCarbon, setOrganicCarbon] = useState(0.8);

  const [result, setResult] = useState<SoilAnalysisResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function analyzeSoil() {
    const values = [ph, nitrogen, phosphorus, potassium, organicCarbon];

    if (
      !values.every(Number.isFinite) ||
      ph < 0 || ph > 14 ||
      nitrogen < 0 || nitrogen > 10000 ||
      phosphorus < 0 || phosphorus > 10000 ||
      potassium < 0 || potassium > 10000 ||
      organicCarbon < 0 || organicCarbon > 100
    ) {
      setError(
        "Enter valid values: pH 0–14, N/P/K 0–10,000 mg/kg, and organic carbon 0–100%."
      );
      setResult(null);
      return;
    }

    setLoading(true);
    setError("");
    setResult(null);

    try {
      const response = await fetch(`${API_BASE_URL}/api/soil-analysis`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          ph,
          nitrogen,
          phosphorus,
          potassium,
          organic_carbon: organicCarbon,
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data?.detail || data?.message || "Soil analysis request failed."
        );
      }

      if (!data?.success) {
        throw new Error(data?.message || "The backend could not analyze these values.");
      }

      setResult(data as SoilAnalysisResponse);
    } catch (err) {
      const message =
        err instanceof Error ? err.message : "Unable to connect to the soil analysis service.";

      setError(
        message.includes("Failed to fetch")
          ? "Could not connect to the backend. Please check your internet connection and try again."
          : message
      );
    } finally {
      setLoading(false);
    }
  }

  const nutrients = result
    ? [
        { name: "Nitrogen (N)", value: result.measurements.nitrogen_mg_kg },
        { name: "Phosphorus (P)", value: result.measurements.phosphorus_mg_kg },
        { name: "Potassium (K)", value: result.measurements.potassium_mg_kg },
      ]
    : [];

  return (
    <section className="soil-dashboard" id="soil-analysis">
      <div className="soil-heading">
        <div>
          <h2>🧪 Smart Soil Analysis</h2>
          <p>Understand your soil measurements and screening results.</p>
        </div>

        <span className="soil-ai-badge">✨ Soil Intelligence</span>
      </div>

      <div className="soil-input-card">
        <h3>Enter Your Soil Test Values</h3>

        <div className="soil-input-grid">
          <label>
            Soil pH
            <input
              type="number"
              min="0"
              max="14"
              step="0.1"
              value={ph}
              onChange={(e) => {
                setPh(e.target.value === "" ? Number.NaN : Number(e.target.value));
                setResult(null);
              }}
            />
          </label>

          <label>
            Nitrogen (N) – mg/kg
            <input
              type="number"
              min="0"
              max="10000"
              step="any"
              value={Number.isNaN(nitrogen) ? "" : nitrogen}
              onChange={(e) => {
                setNitrogen(e.target.value === "" ? Number.NaN : Number(e.target.value));
                setResult(null);
              }}
            />
          </label>

          <label>
            Phosphorus (P) – mg/kg
            <input
              type="number"
              min="0"
              max="10000"
              step="any"
              value={Number.isNaN(phosphorus) ? "" : phosphorus}
              onChange={(e) => {
                setPhosphorus(e.target.value === "" ? Number.NaN : Number(e.target.value));
                setResult(null);
              }}
            />
          </label>

          <label>
            Potassium (K) – mg/kg
            <input
              type="number"
              min="0"
              max="10000"
              step="any"
              value={Number.isNaN(potassium) ? "" : potassium}
              onChange={(e) => {
                setPotassium(e.target.value === "" ? Number.NaN : Number(e.target.value));
                setResult(null);
              }}
            />
          </label>

          <label>
            Organic Carbon (%)
            <input
              type="number"
              min="0"
              max="100"
              step="0.1"
              value={Number.isNaN(organicCarbon) ? "" : organicCarbon}
              onChange={(e) => {
                setOrganicCarbon(e.target.value === "" ? Number.NaN : Number(e.target.value));
                setResult(null);
              }}
            />
          </label>
        </div>

        {error && <p className="form-error" role="alert">{error}</p>}

        <button
          className="soil-analyze-btn"
          onClick={analyzeSoil}
          disabled={loading}
          type="button"
        >
          {loading ? "⏳ Analyzing..." : "🔬 Analyze Soil Health"}
        </button>
      </div>

      {result && (
        <div className="soil-results">
          <div className="soil-score-card">
            <span>🌱</span>
            <h3>{result.soil_health_score}/100</h3>
            <p>{result.score_label}</p>

            <div
              className="soil-score-track"
              role="progressbar"
              aria-valuenow={result.soil_health_score}
              aria-valuemin={0}
              aria-valuemax={100}
              aria-label="Illustrative prototype soil score"
            >
              <div style={{ width: `${result.soil_health_score}%` }} />
            </div>
          </div>

          <div className="nutrient-card">
            <h3>📊 Nutrient Overview</h3>

            {nutrients.map((item) => (
              <div className="nutrient-row" key={item.name}>
                <div>
                  <strong>{item.name}</strong>
                  <span>{item.value} mg/kg</span>
                </div>

                <div className="nutrient-track">
                  <div
                    style={{
                      width: `${Math.min(100, (item.value / 100) * 100)}%`,
                    }}
                  />
                </div>
              </div>
            ))}

            <div className="ph-result">
              <strong>Soil pH</strong>
              <span>{result.measurements.ph}</span>
              <small>
                {result.findings.find((item) => item.parameter.toLowerCase() === "ph")?.message}
              </small>
            </div>

            <div className="ph-result">
              <strong>Organic Carbon</strong>
              <span>{result.measurements.organic_carbon_percent}%</span>
              <small>
                {result.findings.find((item) =>
                  item.parameter.toLowerCase().includes("organic")
                )?.message}
              </small>
            </div>
          </div>

          <div className="soil-alert-card">
            <h3>🔔 Soil Assessment Findings</h3>

            {result.findings.map((item, index) => (
              <p className="soil-alert" key={`${item.parameter}-${index}`}>
                <strong>{item.parameter}:</strong> {item.message}
              </p>
            ))}

            <h3>💡 Recommendations</h3>
            {result.recommendations.length > 0 ? (
              result.recommendations.map((item, index) => (
                <p className="soil-good" key={index}>• {item}</p>
              ))
            ) : (
              <p>No recommendations were returned.</p>
            )}

            {result.alerts.length > 0 && (
              <>
                <h3>⚠️ Alerts</h3>
                {result.alerts.map((item, index) => (
                  <p className="soil-alert" key={index}>⚠️ {item}</p>
                ))}
              </>
            )}
          </div>

          {result.limitations.length > 0 && (
            <div className="soil-disclaimer">
              <strong>Important limitations</strong>
              <ul>
                {result.limitations.map((item, index) => (
                  <li key={index}>{item}</li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}
    </section>
  );
}

export default SoilAnalysis;
