
import "./App.css";
import SoilAnalysis from "./SoilAnalysis";
import { API_BASE_URL } from "./api";
import MarketPrices from "./MarketPrices";
import LabourMarketplace from "./LabourMarketplace";
import EquipmentRental from "./EquipmentRental";
import FarmerMarketplace from "./FarmerMarketplace";
import SmartAgriLoader from "./SmartAgriLoader";
import DiseaseDetection from "./DiseaseDetection";
import ProfitCalculator from "./ProfitCalculator";
import { useState, useEffect } from "react";
import { useAuth } from "./auth/AuthContext";
import Login from "./auth/Login";
import Register from "./auth/Register";
// ========================================
// FARMING SERVICES
// ========================================

const features = [
  {
    icon: "🌱",
    title: "Crop Recommendation",
    description: "Find the best crops for your land.",
    target: "crop-planning",
  },
  {
    icon: "🧪",
    title: "Soil Analysis",
    description: "Check soil health and nutrients.",
    target: "soil-analysis",
  },
  {
    icon: "🌿",
    title: "Plant Disease Detection",
    description: "Upload a crop image to detect diseases.",
    target: "disease-detection",
  },
  {
    icon: "📈",
    title: "Market Price Forecast",
    description: "Explore crop prices and trends.",
    target: "market",
  },
  {
    icon: "👨‍🌾",
    title: "Find Labourers",
    description: "Connect with nearby farm workers.",
    target: "labour",
  },
  {
    icon: "🚜",
    title: "Equipment Rental",
    description: "Find tractors and farming equipment.",
    target: "equipment",
  },
  {
    icon: "🛒",
    title: "Sell Your Crops",
    description: "Connect directly with buyers.",
    target: "sell-crops",
  },
  {
    icon: "💰",
    title: "Profit Calculator",
    description: "Estimate your farming profit.",
    target: "profit",
  },
];

// ========================================
// CROP RECOMMENDATION API TYPES
// ========================================

interface CropRecommendationItem {
  crop: string;
  score: number;
}

interface CropAdvisory {
  state: string;
  district: string;
  crop: string;
  season: string;
  calendar: {
    sowing?: string;
    harvesting?: string;
  };
  duration_days?: {
    minimum?: number;
    maximum?: number;
    scope?: string;
  };
  water_management?: {
    guidance?: string;
    verified?: boolean;
  };
  cultivation_practices?: string[];
  precautions?: string[];
  sources?: {
    name: string;
    reference?: string;
    url?: string;
  }[];
  data_status?: string;
}

interface RegionalAdvisoryResponse {
  available: boolean;
  advisory?: CropAdvisory;
  message?: string;
}

interface CropRecommendationResponse {
  success: boolean;
  message: string;
  location: {
    state: string;
    district: string;
    season: string;
  };
  recommended_crop: string;
  prediction_score: number;
  top_recommendations: CropRecommendationItem[];
  regional_advisory?: RegionalAdvisoryResponse;
  feature_importance: {
    feature: string;
    importance: number;
  }[];
}

// const API_BASE_URL = "http://127.0.0.1:8000";

const INDIAN_STATES_AND_UTS = [
  "Andhra Pradesh",
  "Arunachal Pradesh",
  "Assam",
  "Bihar",
  "Chhattisgarh",
  "Goa",
  "Gujarat",
  "Haryana",
  "Himachal Pradesh",
  "Jharkhand",
  "Karnataka",
  "Kerala",
  "Madhya Pradesh",
  "Maharashtra",
  "Manipur",
  "Meghalaya",
  "Mizoram",
  "Nagaland",
  "Odisha",
  "Punjab",
  "Rajasthan",
  "Sikkim",
  "Tamil Nadu",
  "Telangana",
  "Tripura",
  "Uttar Pradesh",
  "Uttarakhand",
  "West Bengal",
  "Andaman and Nicobar Islands",
  "Chandigarh",
  "Dadra and Nagar Haveli and Daman and Diu",
  "Delhi",
  "Jammu and Kashmir",
  "Ladakh",
  "Lakshadweep",
  "Puducherry",
];

// District data is loaded from the public India States & Districts JSON dataset.
// The source is kept external so the district list can be updated without editing this file.
const DISTRICTS_DATA_URL =
  "https://raw.githubusercontent.com/codingmation/indian-states-districts/main/data/india_states_districts.json";

type DistrictDatasetRecord = {
  code?: string;
  name?: string;
  state?: string;
  districts?: string[] | { name?: string }[];
};

function buildDistrictMap(payload: unknown): Record<string, string[]> {
  const result: Record<string, string[]> = {};
  const add = (stateName: string, districts: unknown) => {
    if (!stateName || !Array.isArray(districts)) return;
    const names = districts
      .map((district) =>
        typeof district === "string" ? district :
        district && typeof district === "object" && "name" in district
          ? String((district as { name?: unknown }).name ?? "")
          : ""
      )
      .map((name) => name.trim())
      .filter(Boolean);
    if (names.length) result[stateName] = [...new Set(names)].sort((a, b) => a.localeCompare(b));
  };

  if (Array.isArray(payload)) {
    payload.forEach((record) => {
      if (record && typeof record === "object") {
        const item = record as DistrictDatasetRecord;
        add(item.name ?? item.state ?? "", item.districts);
      }
    });
  } else if (payload && typeof payload === "object") {
    const data = payload as Record<string, unknown>;
    const records = data.states ?? data.data ?? data.records;
    if (Array.isArray(records)) {
      records.forEach((record) => {
        if (record && typeof record === "object") {
          const item = record as DistrictDatasetRecord;
          add(item.name ?? item.state ?? "", item.districts);
        }
      });
    }
  }
  return result;
}

// ========================================
// MAIN APPLICATION
// ========================================


function FarmerDashboard() {

  const { user, logout } = useAuth();

  // ========================================
  // INITIAL LOADING SCREEN
  // ========================================

  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const timer = setTimeout(() => {
      setIsLoading(false);
    }, 2500);

    return () => clearTimeout(timer);
  }, []);

  // ========================================
  // SIDEBAR STATE
  // ========================================

  const [sidebarOpen, setSidebarOpen] = useState(
  () => window.innerWidth > 768
);

  // ========================================
  // CROP GROWTH
  // ========================================

  const [growth, setGrowth] = useState(65);
  const [crop, setCrop] = useState("Tomato");

  // ========================================
  // SOIL AND WEATHER INPUTS
  // ========================================

  const [ph, setPh] = useState(6.5);
  const [nitrogen, setNitrogen] = useState(90);
  const [phosphorus, setPhosphorus] = useState(42);
  const [potassium, setPotassium] = useState(43);
  const [rainfall, setRainfall] = useState(202.93);
  const [temperature, setTemperature] = useState(20.87);
  const [humidity, setHumidity] = useState(82);

  // Regional context for India-wide agricultural advisory
  const [selectedState, setSelectedState] = useState("Karnataka");
  const [district, setDistrict] = useState("Mysuru");
  const [season, setSeason] = useState("Kharif");
  const [districtsByState, setDistrictsByState] = useState<Record<string, string[]>>({});
  const [districtsLoading, setDistrictsLoading] = useState(true);
  const [districtsError, setDistrictsError] = useState("");

  useEffect(() => {
    const controller = new AbortController();
    async function loadDistricts() {
      try {
        setDistrictsLoading(true);
        const response = await fetch(DISTRICTS_DATA_URL, { signal: controller.signal });
        if (!response.ok) throw new Error("Unable to load the district list.");
        const payload: unknown = await response.json();
        const map = buildDistrictMap(payload);
        if (Object.keys(map).length === 0) {
          throw new Error("The district dataset format was not recognized.");
        }
        setDistrictsByState(map);
        setDistrictsError("");
        const currentStateDistricts = map[selectedState] ?? [];
        if (currentStateDistricts.length) {
          setDistrict((current) =>
            currentStateDistricts.some((name) => name.toLowerCase() === current.toLowerCase())
              ? currentStateDistricts.find((name) => name.toLowerCase() === current.toLowerCase())!
              : ""
          );
        }
      } catch (error) {
        if (!controller.signal.aborted) {
          console.error("District list error:", error);
          setDistrictsError("District list could not be loaded. Check your internet connection and refresh.");
        }
      } finally {
        if (!controller.signal.aborted) setDistrictsLoading(false);
      }
    }
    loadDistricts();
    return () => controller.abort();
  }, []);

  const availableDistricts = districtsByState[selectedState] ?? [];

  const [recommendations, setRecommendations] =
    useState<CropRecommendationResponse | null>(null);

  const [formError, setFormError] = useState("");
  const [isCropLoading, setIsCropLoading] = useState(false);

  // ========================================
  // GENERATE CROP RECOMMENDATIONS USING API
  // ========================================

  async function generateRecommendations() {
    const values = [
      ph,
      nitrogen,
      phosphorus,
      potassium,
      rainfall,
      temperature,
      humidity,
    ];

    if (
      !values.every(Number.isFinite) ||
      ph < 0 || ph > 14 ||
      nitrogen < 0 || nitrogen > 200 ||
      phosphorus < 0 || phosphorus > 200 ||
      potassium < 0 || potassium > 250 ||
      rainfall < 0 || rainfall > 1000 ||
      temperature < -10 || temperature > 60 ||
      humidity < 0 || humidity > 100 ||
      !selectedState.trim() ||
      !district.trim() ||
      !season.trim()
    ) {
      setFormError("Please enter valid values within the allowed ranges.");
      setRecommendations(null);
      return;
    }

    setFormError("");
    setIsCropLoading(true);
    setRecommendations(null);

    try {
      const response = await fetch(`${API_BASE_URL}/api/crop-recommendation`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "Accept": "application/json",
        },
        body: JSON.stringify({
          state: selectedState,
          district: district.trim(),
          season,
          nitrogen,
          phosphorus,
          potassium,
          temperature,
          humidity,
          ph,
          rainfall,
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        const detail =
          typeof data.detail === "string"
            ? data.detail
            : "The crop recommendation request failed.";
        throw new Error(detail);
      }

      if (!data.success || !Array.isArray(data.top_recommendations)) {
        throw new Error("The API returned an unexpected response.");
      }

      setRecommendations(data as CropRecommendationResponse);
    } catch (error) {
      console.error("Crop recommendation error:", error);
      setFormError(
        error instanceof Error
          ? error.message
          : "Unable to connect to the crop recommendation server."
      );
    } finally {
      setIsCropLoading(false);
    }
  }

  // ========================================
  // SMOOTH SCROLL
  // ========================================

  function scrollToSection(id: string) {
    document.getElementById(id)?.scrollIntoView({
      behavior: "smooth",
      block: "start",
    });
  }

  // ========================================
  // LOADING SCREEN RENDER
  // ========================================

  if (isLoading) {
    return <SmartAgriLoader />;
  }

  // ========================================
  // MAIN DASHBOARD
  // ========================================

  return (

    <div
      className={`app ${
        sidebarOpen ? "sidebar-open" : "sidebar-closed"
      }`}
    >

      {/* MOBILE SIDEBAR TOGGLE - kept outside main-content stacking context */}
      <button
        type="button"
        className={`menu-toggle ${sidebarOpen ? "is-open" : ""}`}
        onClick={() => setSidebarOpen((previous) => !previous)}
        aria-label={sidebarOpen ? "Close sidebar" : "Open sidebar"}
        aria-expanded={sidebarOpen}
        aria-controls="app-sidebar"
      >
        <span></span>
        <span></span>
        <span></span>
      </button>

      {/* Tap outside the drawer to close it on mobile */}
      {sidebarOpen && (
        <button
          type="button"
          className="sidebar-backdrop"
          aria-label="Close navigation menu"
          onClick={() => setSidebarOpen(false)}
        />
      )}

      {/* ==================================
          SIDEBAR
      ================================== */}

      <aside className="sidebar" id="app-sidebar">

        <h2>🌾 SmartFarm AI</h2>

        <p className="menu-label">MAIN MENU</p>

        <nav>

          <a
            className="active"
            href="#home"
            onClick={(e) => {
              e.preventDefault();
              scrollToSection("home");
            }}
          >
            🏠 Dashboard
          </a>

          <a href="#crop-planning" onClick={() => setSidebarOpen(false)}>🌱 Crop Planning</a>

          <a href="#soil-analysis" onClick={() => setSidebarOpen(false)}>🧪 Soil Analysis</a>

          <a href="#disease-detection" onClick={() => setSidebarOpen(false)}>🌿 Disease Detection</a>

          <a href="#market" onClick={() => setSidebarOpen(false)}>📈 Market Prices</a>

          <a href="#labour" onClick={() => setSidebarOpen(false)}>👨‍🌾 Labour Services</a>

          <a href="#equipment" onClick={() => setSidebarOpen(false)}>🚜 Equipment Rental</a>

          <a href="#sell-crops" onClick={() => setSidebarOpen(false)}>🛒 Sell Crops</a>

          <a href="#profit" onClick={() => setSidebarOpen(false)}>💰 Profit Calculator</a>

          

        </nav>

      </aside>

      {/* ==================================
          MAIN DASHBOARD
      ================================== */}

      <main className="main-content" id="home">

        {/* ==================================
            TOPBAR
        ================================== */}

        <header className="topbar">

          <div>
            <h2>Farmer Dashboard</h2>
            <p>Welcome to your smart farming assistant.</p>
          </div>

          <div style={{ display: "flex", alignItems: "center", gap: "14px" }}>
            <div className="profile">
              👤 {user?.name || "Farmer"}
              <small style={{ display: "block", fontSize: "12px" }}>
                {user?.role || "farmer"}
              </small>
            </div>
            <button
              type="button"
              onClick={logout}
              style={{
                padding: "11px 18px",
                border: "none",
                borderRadius: "10px",
                background: "#dc3545",
                color: "#fff",
                cursor: "pointer",
                fontWeight: 700,
              }}
            >
              Logout
            </button>
          </div>

        </header>

        {/* ==================================
            WELCOME BANNER
        ================================== */}

        <section className="welcome">

          <div>

            <h1>Grow Smarter with AI! 🌱</h1>

            <p>
              Plan your crops, understand your soil and grow your profits.
            </p>

            <button
              onClick={() => scrollToSection("features")}
            >
              Explore Services
            </button>

          </div>

          <div className="welcome-icon">
            🌾
          </div>

        </section>

        {/* ==================================
            FARMING SERVICES
        ================================== */}

        <section className="section" id="features">

          <h2>🚜 Farming Services</h2>

          <div className="feature-grid">

            {features.map((feature) => (

              <article
                className="feature-card"
                key={feature.title}
              >

                <span className="feature-icon">
                  {feature.icon}
                </span>

                <h3>{feature.title}</h3>

                <p>{feature.description}</p>

                <button
                  onClick={() => {

                    const target = document.getElementById(
                      feature.target
                    );

                    if (target) {

                      target.scrollIntoView({
                        behavior: "smooth",
                        block: "start",
                      });

                    } else {

                      alert(
                        `${feature.title} module is coming soon!`
                      );

                    }

                  }}
                >
                  Explore →
                </button>

              </article>

            ))}

          </div>

        </section>

        {/* ==================================
            WEATHER OVERVIEW
        ================================== */}

        <section className="dashboard-section">

          <h2>🌤️ Farm Weather Overview</h2>

          <div className="weather-card">

            <div className="weather-main">

              <span className="weather-icon">
                ⛅
              </span>

              <div>
                <h1>28°C</h1>
                <p>Partly Cloudy</p>
                <small>Demo weather data</small>
              </div>

            </div>

            <div className="weather-details">

              <div>
                💧 <strong>Humidity</strong>
                <span>68%</span>
              </div>

              <div>
                💨 <strong>Wind</strong>
                <span>12 km/h</span>
              </div>

              <div>
                🌧️ <strong>Rain Chance</strong>
                <span>25%</span>
              </div>

              <div>
                ☀️ <strong>UV Index</strong>
                <span>Moderate</span>
              </div>

            </div>

          </div>

        </section>

        {/* ==================================
            AI CROP RECOMMENDATION
        ================================== */}

        <section
          className="dashboard-section"
          id="crop-planning"
        >

          <h2>🤖 AI Crop Recommendation</h2>

          <div className="recommendation-card">

            <div className="recommendation-heading">

              <div>
                <h3>Find the Best Crop for Your Land</h3>
                <p>Enter your soil and weather information.</p>
              </div>

              <span className="ai-badge">
                ✨ AI Assistant
              </span>

            </div>

            <div className="input-grid">

              <div className="input-group">
                <label htmlFor="state">State / Union Territory</label>
                <select
                  id="state"
                  value={selectedState}
                  onChange={(e) => {
                    setSelectedState(e.target.value);
                    const nextDistricts = districtsByState[e.target.value] ?? [];
                    setDistrict(nextDistricts.length === 1 ? nextDistricts[0] : "");
                  }}
                >
                  {INDIAN_STATES_AND_UTS.map((stateName) => (
                    <option key={stateName} value={stateName}>
                      {stateName}
                    </option>
                  ))}
                </select>
              </div>

              <div className="input-group">
                <label htmlFor="district">District</label>
                <select
                  id="district"
                  value={district}
                  onChange={(e) => setDistrict(e.target.value)}
                  disabled={districtsLoading || availableDistricts.length === 0}
                >
                  <option value="">
                    {districtsLoading ? "Loading districts..." : "Select your district"}
                  </option>
                  {availableDistricts.map((districtName) => (
                    <option key={districtName} value={districtName}>
                      {districtName}
                    </option>
                  ))}
                </select>
                {districtsError && <small className="form-error">{districtsError}</small>}
              </div>

              <div className="input-group">
                <label htmlFor="season">Growing Season</label>
                <select
                  id="season"
                  value={season}
                  onChange={(e) => setSeason(e.target.value)}
                >
                  <option value="Kharif">Kharif</option>
                  <option value="Rabi">Rabi</option>
                  <option value="Zaid">Zaid</option>
                </select>
              </div>

              <div className="input-group">

                <label htmlFor="ph">Soil pH</label>

                <input
                  id="ph"
                  type="number"
                  min="0"
                  max="14"
                  step="0.1"
                  value={ph}
                  onChange={(e) =>
                    setPh(Number(e.target.value))
                  }
                />

              </div>

              <div className="input-group">

                <label htmlFor="nitrogen">Nitrogen (N)</label>

                <input
                  id="nitrogen"
                  type="number"
                  min="0"
                  value={nitrogen}
                  onChange={(e) =>
                    setNitrogen(Number(e.target.value))
                  }
                />

              </div>

              <div className="input-group">

                <label htmlFor="phosphorus">
                  Phosphorus (P)
                </label>

                <input
                  id="phosphorus"
                  type="number"
                  min="0"
                  value={phosphorus}
                  onChange={(e) =>
                    setPhosphorus(Number(e.target.value))
                  }
                />

              </div>

              <div className="input-group">

                <label htmlFor="potassium">
                  Potassium (K)
                </label>

                <input
                  id="potassium"
                  type="number"
                  min="0"
                  value={potassium}
                  onChange={(e) =>
                    setPotassium(Number(e.target.value))
                  }
                />

              </div>

              <div className="input-group">

                <label htmlFor="rainfall">
                  Rainfall (mm)
                </label>

                <input
                  id="rainfall"
                  type="number"
                  min="0"
                  value={rainfall}
                  onChange={(e) =>
                    setRainfall(Number(e.target.value))
                  }
                />

              </div>

              <div className="input-group">

                <label htmlFor="temperature">
                  Temperature (°C)
                </label>

                <input
                  id="temperature"
                  type="number"
                  min="-10"
                  max="60"
                  step="0.1"
                  value={temperature}
                  onChange={(e) =>
                    setTemperature(Number(e.target.value))
                  }
                />

              </div>

              <div className="input-group">

                <label htmlFor="humidity">
                  Humidity (%)
                </label>

                <input
                  id="humidity"
                  type="number"
                  min="0"
                  max="100"
                  step="0.1"
                  value={humidity}
                  onChange={(e) =>
                    setHumidity(Number(e.target.value))
                  }
                />

              </div>

            </div>

            {formError && (
              <p className="form-error">
                {formError}
              </p>
            )}

            <button
              className="recommend-button"
              onClick={generateRecommendations}
              disabled={isCropLoading}
            >
              {isCropLoading
                ? "⏳ Analyzing your farm conditions..."
                : "🤖 Generate Crop Recommendations"}
            </button>

            {recommendations && (
              <div
                className="recommendation-results"
                aria-live="polite"
              >
                <h3>🌱 AI Crop Recommendations</h3>

                <p className="demo-note">
                  Location: {recommendations.location.district},{" "}
                  {recommendations.location.state} · Season:{" "}
                  {recommendations.location.season}
                </p>

                <div className="result-item">
                  <span className="result-icon">🌾</span>

                  <div className="result-details">
                    <h4>
                      Best Match: {recommendations.recommended_crop}
                    </h4>
                    <p>
                      Highest model score among the 22 crops evaluated.
                    </p>
                  </div>

                  <span className="result-score">
                    {recommendations.prediction_score.toFixed(2)}%
                  </span>
                </div>

                <h4>Top 3 Predicted Crops</h4>

                {recommendations.top_recommendations.map((item, index) => (
                  <div className="result-item" key={item.crop}>
                    <span className="result-icon">
                      {index === 0 ? "🥇" : index === 1 ? "🥈" : "🥉"}
                    </span>

                    <div className="result-details">
                      <h4>{item.crop}</h4>
                      <p>
                        {index === 0
                          ? "Highest-scoring model prediction."
                          : "Alternative model prediction."}
                      </p>
                    </div>

                    <span className="result-score">
                      {item.score.toFixed(2)}%
                    </span>
                  </div>
                ))}

                {/* REGIONAL CROP ADVISORY */}
                <section
                  className="regional-advisory"
                  style={{
                    marginTop: "24px",
                    padding: "20px",
                    borderRadius: "16px",
                    border: "1px solid rgba(92, 180, 115, 0.35)",
                    background: "rgba(35, 105, 65, 0.12)",
                  }}
                >
                  <h3>📍 Regional Crop Advisory</h3>

                  {recommendations.regional_advisory?.available &&
                  recommendations.regional_advisory.advisory ? (
                    <>
                      {(() => {
                        const advisory =
                          recommendations.regional_advisory!.advisory!;

                        return (
                          <>
                            <p className="demo-note">
                              Advisory for {advisory.crop} in {advisory.district},{" "}
                              {advisory.state} · {advisory.season} season
                            </p>

                            <div
                              className="advisory-grid"
                              style={{
                                display: "grid",
                                gridTemplateColumns:
                                  "repeat(auto-fit, minmax(220px, 1fr))",
                                gap: "14px",
                                marginTop: "16px",
                              }}
                            >
                              <article className="result-item">
                                <span className="result-icon">🌱</span>
                                <div className="result-details">
                                  <h4>Sowing period</h4>
                                  <p>
                                    {advisory.calendar?.sowing ||
                                      "Not available in the advisory record."}
                                  </p>
                                </div>
                              </article>

                              <article className="result-item">
                                <span className="result-icon">🌾</span>
                                <div className="result-details">
                                  <h4>Harvesting period</h4>
                                  <p>
                                    {advisory.calendar?.harvesting ||
                                      "Not available in the advisory record."}
                                  </p>
                                </div>
                              </article>

                              <article className="result-item">
                                <span className="result-icon">⏳</span>
                                <div className="result-details">
                                  <h4>Crop duration</h4>
                                  <p>
                                    {advisory.duration_days?.minimum != null &&
                                    advisory.duration_days?.maximum != null
                                      ? `${advisory.duration_days.minimum}–${advisory.duration_days.maximum} days`
                                      : "Not available"}
                                  </p>
                                  {advisory.duration_days?.scope && (
                                    <small>{advisory.duration_days.scope}</small>
                                  )}
                                </div>
                              </article>

                              <article className="result-item">
                                <span className="result-icon">💧</span>
                                <div className="result-details">
                                  <h4>Water management</h4>
                                  <p>
                                    {advisory.water_management?.guidance ||
                                      "No water-management guidance is available."}
                                  </p>
                                </div>
                              </article>
                            </div>

                            {advisory.cultivation_practices &&
                              advisory.cultivation_practices.length > 0 && (
                                <div style={{ marginTop: "18px" }}>
                                  <h4>🧑‍🌾 Cultivation practices</h4>
                                  <ul>
                                    {advisory.cultivation_practices.map(
                                      (practice, index) => (
                                        <li key={index}>{practice}</li>
                                      )
                                    )}
                                  </ul>
                                </div>
                              )}

                            {advisory.precautions &&
                              advisory.precautions.length > 0 && (
                                <div style={{ marginTop: "18px" }}>
                                  <h4>⚠️ Precautions</h4>
                                  <ul>
                                    {advisory.precautions.map(
                                      (precaution, index) => (
                                        <li key={index}>{precaution}</li>
                                      )
                                    )}
                                  </ul>
                                </div>
                              )}

                            <div style={{ marginTop: "18px" }}>
                              <h4>📚 Reference sources</h4>
                              {advisory.sources && advisory.sources.length > 0 ? (
                                <ul>
                                  {advisory.sources.map((source, index) => (
                                    <li key={`${source.name}-${index}`}>
                                      {source.url ? (
                                        <a
                                          href={source.url}
                                          target="_blank"
                                          rel="noopener noreferrer"
                                        >
                                          {source.name}
                                        </a>
                                      ) : (
                                        source.name
                                      )}
                                      {source.reference
                                        ? ` — ${source.reference}`
                                        : ""}
                                    </li>
                                  ))}
                                </ul>
                              ) : (
                                <p>No reference sources are listed.</p>
                              )}
                            </div>

                            <p className="demo-note" style={{ marginTop: "16px" }}>
                              Data status:{" "}
                              {advisory.data_status || "Status not provided."}
                            </p>

                            {advisory.water_management?.verified === false && (
                              <p className="demo-note">
                                ⚠️ Water-management guidance has not been
                                independently verified. Confirm local practices
                                with an agricultural expert before use.
                              </p>
                            )}
                          </>
                        );
                      })()}
                    </>
                  ) : (
                    <p className="demo-note">
                      {recommendations.regional_advisory?.message ||
                        "No regional advisory is currently available for this crop, district and season. The AI crop prediction is still available."}
                    </p>
                  )}
                </section>

                <p className="demo-note">
                  These scores are Random Forest model outputs, not calibrated
                  probabilities or guarantees of real-world crop suitability.
                  Validate recommendations against local conditions and consult
                  an agricultural expert before making planting decisions.
                </p>
              </div>
            )}

          </div>

        </section>

        {/* ==================================
            SOIL ANALYSIS
        ================================== */}

        <SoilAnalysis />

        {/* ==================================
            CROP GROWTH TRACKER
        ================================== */}

        <section className="dashboard-section">

          <h2>🌱 Crop Growth Tracker</h2>

          <div className="growth-card">

            <div className="growth-heading">

              <div>
                <h3>My Farm Progress</h3>
                <p>Track your crop development</p>
              </div>

              <span className="growth-badge">
                Growing 🌿
              </span>

            </div>

            <label htmlFor="crop-select">
              Select crop
            </label>

            <select
              id="crop-select"
              value={crop}
              onChange={(e) => setCrop(e.target.value)}
            >
              <option>Tomato</option>
              <option>Rice</option>
              <option>Wheat</option>
              <option>Maize</option>
            </select>

            <div className="growth-visual">
              <span>🌱</span>
              <span>🌿</span>
              <span>🌳</span>
              <span>🌾</span>
            </div>

            <div className="growth-info">
              <strong>{crop} growth progress</strong>
              <strong>{growth}%</strong>
            </div>

            <div className="progress-track">

              <div
                className="progress-fill"
                style={{ width: `${growth}%` }}
              />

            </div>

            <label htmlFor="growth-range">
              Update growth progress
            </label>

            <input
              id="growth-range"
              type="range"
              min="0"
              max="100"
              value={growth}
              onChange={(e) =>
                setGrowth(Number(e.target.value))
              }
            />

            <p className="growth-note">
              {growth < 30
                ? "🌱 Early growth stage"
                : growth < 70
                ? "🌿 Your crop is developing"
                : growth < 100
                ? "🌾 Your crop is approaching maturity"
                : "🎉 Your crop has reached 100% progress!"}
            </p>

          </div>

        </section>

        {/* ==================================
            MARKET PRICE FORECAST
        ================================== */}

        <MarketPrices />

        {/* ==================================
            AGRICULTURAL LABOUR MARKETPLACE
        ================================== */}

        <LabourMarketplace />

        {/* ==================================
            AGRICULTURAL EQUIPMENT RENTAL
        ================================== */}

        <EquipmentRental />

        {/* ==================================
            FARMER-BUYER MARKETPLACE
        ================================== */}

        <FarmerMarketplace />

        {/* ==================================
            FARM PROFIT CALCULATOR
        ================================== */}
        <ProfitCalculator />

        <DiseaseDetection />
        {/* ==================================
            FOOTER
        ================================== */}


        <footer>
          🌱 Smart Agriculture AI | Empowering Farmers with Technology
        </footer>

      </main>

    </div>

  );
}

// ========================================
// WORKER DASHBOARD
// ========================================

interface WorkerHiringRequest {
  id: number;
  labourer_id: number;
  farmer_name: string;
  work_description: string;
  work_date: string;
  status: "Pending" | "Accepted" | "Rejected" | "Completed" | string;
}

interface WorkerProfile {
  id: number;
  name: string;
  availability: boolean;
  daily_wage: number;
  skills: string;
  state: string;
  district: string;
  village: string;
}

function WorkerDashboard() {
  const { user, logout, authFetch } = useAuth();
  const [profile, setProfile] = useState<WorkerProfile | null>(null);
  const [requests, setRequests] = useState<WorkerHiringRequest[]>([]);
  const [loading, setLoading] = useState(true);
  const [availabilityBusy, setAvailabilityBusy] = useState(false);
  const [updatingRequestId, setUpdatingRequestId] = useState<number | null>(null);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  async function loadWorkerDashboard() {
    if (!user?.labourer_id) {
      setError("No worker profile is linked to this account. Please contact the administrator.");
      setLoading(false);
      return;
    }

    try {
      setError("");
      const [profileResponse, requestsResponse] = await Promise.all([
        authFetch(`/api/labourers/${user.labourer_id}`),
        authFetch("/api/labourers/hiring-requests/"),
      ]);

      if (!profileResponse.ok) {
        throw new Error("Unable to load your worker profile.");
      }
      if (!requestsResponse.ok) {
        throw new Error("Unable to load your hiring requests.");
      }

      const profileData: WorkerProfile = await profileResponse.json();
      const requestData: WorkerHiringRequest[] = await requestsResponse.json();
      setProfile(profileData);
      setRequests(requestData);
    } catch (err) {
      console.error("Worker dashboard loading error:", err);
      setError(err instanceof Error ? err.message : "Unable to load worker dashboard.");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadWorkerDashboard();
    // authFetch is supplied by AuthContext; user identity determines this load.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [user?.id, user?.labourer_id]);

  async function toggleAvailability() {
    if (!profile) return;
    const nextAvailability = !profile.availability;
    setAvailabilityBusy(true);
    setError("");
    setMessage("");

    try {
      const response = await authFetch(`/api/labourers/${profile.id}`, {
        method: "PATCH",
        body: JSON.stringify({ availability: nextAvailability }),
      });
      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.detail || "Unable to update availability.");
      }
      setProfile((current) =>
        current ? { ...current, availability: nextAvailability } : current
      );
      setMessage(
        nextAvailability
          ? "You are now available for work."
          : "You are now marked as unavailable for work."
      );
    } catch (err) {
      setError(err instanceof Error ? err.message : "Availability update failed.");
    } finally {
      setAvailabilityBusy(false);
    }
  }

  async function updateRequestStatus(requestId: number, status: "Accepted" | "Rejected" | "Completed") {
    setUpdatingRequestId(requestId);
    setError("");
    setMessage("");

    try {
      const response = await authFetch(
        `/api/labourers/hiring-requests/${requestId}/status`,
        {
          method: "PATCH",
          body: JSON.stringify({ status }),
        }
      );
      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.detail || "Unable to update this hiring request.");
      }
      setMessage(`Request #${requestId} was ${status.toLowerCase()}.`);
      await loadWorkerDashboard();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Request update failed.");
    } finally {
      setUpdatingRequestId(null);
    }
  }

  const pendingCount = requests.filter((request) => request.status === "Pending").length;
  const acceptedCount = requests.filter((request) => request.status === "Accepted").length;

  return (
    <div style={{
      minHeight: "100vh",
      padding: "32px 20px",
      background: "linear-gradient(135deg, #e8f7ed, #f7fcf8)",
      color: "#174b32",
    }}>
      <div style={{ maxWidth: "1100px", margin: "0 auto" }}>
        <header style={{
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          flexWrap: "wrap",
          gap: "16px",
          marginBottom: "28px",
        }}>
          <div>
            <h1 style={{ margin: 0 }}>🌱 Worker Dashboard</h1>
            <p style={{ margin: "8px 0 0", color: "#638071" }}>
              Welcome, {user?.name || "Worker"}
            </p>
          </div>
          <div style={{ display: "flex", alignItems: "center", gap: "12px", flexWrap: "wrap" }}>
            <div style={{
              background: "#fff",
              padding: "10px 16px",
              borderRadius: "12px",
              boxShadow: "0 4px 16px rgba(0,0,0,.06)",
            }}>
              👤 {user?.name}
              <small style={{ display: "block", color: "#638071" }}>Worker account</small>
            </div>
            <button
              type="button"
              onClick={logout}
              style={{
                padding: "12px 18px",
                border: 0,
                borderRadius: "10px",
                background: "#dc3545",
                color: "#fff",
                cursor: "pointer",
                fontWeight: 700,
              }}
            >
              Logout
            </button>
          </div>
        </header>

        {error && <div role="alert" style={{ padding: "13px", marginBottom: "16px", borderRadius: "10px", background: "#fde8e8", color: "#a32626" }}>{error}</div>}
        {message && <div role="status" style={{ padding: "13px", marginBottom: "16px", borderRadius: "10px", background: "#def7e6", color: "#17653a" }}>{message}</div>}

        {loading ? (
          <div style={{ background: "#fff", padding: "28px", borderRadius: "16px" }}>Loading your dashboard...</div>
        ) : (
          <>
            <section style={{
              display: "grid",
              gridTemplateColumns: "repeat(auto-fit, minmax(190px, 1fr))",
              gap: "16px",
              marginBottom: "24px",
            }}>
              <div style={{ background: "#fff", padding: "22px", borderRadius: "16px" }}>
                <p style={{ margin: 0, color: "#638071" }}>Pending requests</p>
                <h2 style={{ marginBottom: 0 }}>{pendingCount}</h2>
              </div>
              <div style={{ background: "#fff", padding: "22px", borderRadius: "16px" }}>
                <p style={{ margin: 0, color: "#638071" }}>Accepted requests</p>
                <h2 style={{ marginBottom: 0 }}>{acceptedCount}</h2>
              </div>
              <div style={{ background: "#fff", padding: "22px", borderRadius: "16px" }}>
                <p style={{ margin: 0, color: "#638071" }}>Daily wage</p>
                <h2 style={{ marginBottom: 0 }}>₹{profile?.daily_wage ?? "—"}</h2>
              </div>
            </section>

            <section style={{
              display: "flex",
              justifyContent: "space-between",
              alignItems: "center",
              flexWrap: "wrap",
              gap: "18px",
              padding: "24px",
              marginBottom: "24px",
              background: "#fff",
              borderRadius: "16px",
              boxShadow: "0 5px 20px rgba(0,0,0,.04)",
            }}>
              <div>
                <h2 style={{ margin: "0 0 8px" }}>Work availability</h2>
                <p style={{ margin: 0, color: "#638071" }}>
                  {profile?.availability
                    ? "Your profile is visible to farmers looking for workers."
                    : "Your profile is hidden from available-worker searches."}
                </p>
                <strong style={{
                  display: "inline-block",
                  marginTop: "12px",
                  padding: "7px 12px",
                  borderRadius: "20px",
                  background: profile?.availability ? "#def7e6" : "#fce8e8",
                  color: profile?.availability ? "#17653a" : "#a32626",
                }}>
                  {profile?.availability ? "● Available for work" : "● Not available"}
                </strong>
              </div>
              <button
                type="button"
                onClick={toggleAvailability}
                disabled={availabilityBusy || !profile}
                aria-pressed={!!profile?.availability}
                style={{
                  padding: "13px 22px",
                  border: 0,
                  borderRadius: "10px",
                  background: profile?.availability ? "#dc3545" : "#198754",
                  color: "#fff",
                  fontWeight: 700,
                  cursor: availabilityBusy ? "wait" : "pointer",
                  opacity: availabilityBusy ? 0.7 : 1,
                }}
              >
                {availabilityBusy
                  ? "Updating..."
                  : profile?.availability
                    ? "Switch to Unavailable"
                    : "Switch to Available"}
              </button>
            </section>

            <section style={{ background: "#fff", padding: "24px", borderRadius: "16px", marginBottom: "24px" }}>
              <h2 style={{ marginTop: 0 }}>My Worker Profile</h2>
              {profile ? (
                <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(180px, 1fr))", gap: "14px" }}>
                  <p><strong>Name:</strong> {profile.name}</p>
                  <p><strong>Skills:</strong> {profile.skills}</p>
                  <p><strong>Location:</strong> {[profile.village, profile.district, profile.state].filter(Boolean).join(", ")}</p>
                  <p><strong>Daily wage:</strong> ₹{profile.daily_wage}</p>
                </div>
              ) : (
                <p>Worker profile details are unavailable.</p>
              )}
            </section>

            <section style={{ background: "#fff", padding: "24px", borderRadius: "16px" }}>
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: "12px" }}>
                <h2 style={{ marginTop: 0 }}>Hiring Requests</h2>
                <button type="button" onClick={loadWorkerDashboard} style={{ padding: "9px 14px", border: "1px solid #b8d9c4", borderRadius: "9px", background: "#f3fbf5", cursor: "pointer" }}>
                  Refresh
                </button>
              </div>
              {requests.length === 0 ? (
                <p style={{ color: "#638071" }}>You do not have any hiring requests yet.</p>
              ) : (
                <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(260px, 1fr))", gap: "16px" }}>
                  {requests.map((request) => (
                    <article key={request.id} style={{ border: "1px solid #e0eee4", borderRadius: "14px", padding: "18px" }}>
                      <h3 style={{ marginTop: 0 }}>Request #{request.id}</h3>
                      <p>👨‍🌾 Farmer: {request.farmer_name}</p>
                      <p>📝 {request.work_description}</p>
                      <p>📅 {request.work_date}</p>
                      <p>
                        <strong>Status: </strong>
                        <span style={{ color: request.status === "Accepted" ? "#198754" : request.status === "Rejected" ? "#dc3545" : "#a66a00" }}>
                          {request.status}
                        </span>
                      </p>
                      {request.status === "Pending" && (
                        <div style={{ display: "flex", gap: "10px", flexWrap: "wrap" }}>
                          <button
                            type="button"
                            disabled={updatingRequestId === request.id}
                            onClick={() => updateRequestStatus(request.id, "Accepted")}
                            style={{ padding: "9px 14px", border: 0, borderRadius: "8px", background: "#198754", color: "#fff", cursor: "pointer" }}
                          >
                            {updatingRequestId === request.id ? "Updating..." : "Accept"}
                          </button>
                          <button
                            type="button"
                            disabled={updatingRequestId === request.id}
                            onClick={() => updateRequestStatus(request.id, "Rejected")}
                            style={{ padding: "9px 14px", border: 0, borderRadius: "8px", background: "#dc3545", color: "#fff", cursor: "pointer" }}
                          >
                            Reject
                          </button>
                        </div>
                      )}
                      {request.status === "Accepted" && (
                        <button
                          type="button"
                          disabled={updatingRequestId === request.id}
                          onClick={() => updateRequestStatus(request.id, "Completed")}
                          style={{ padding: "9px 14px", border: 0, borderRadius: "8px", background: "#246b45", color: "#fff", cursor: "pointer" }}
                        >
                          Mark as Completed
                        </button>
                      )}
                    </article>
                  ))}
                </div>
              )}
            </section>
          </>
        )}
      </div>
    </div>
  );
}

// ========================================
// MAIN APPLICATION AUTHENTICATION
// ========================================

export default function App() {
  
  const { user, isLoading, isAuthenticated } = useAuth();
  const [showRegister, setShowRegister] = useState(false);

  if (isLoading) {
    return <SmartAgriLoader />;
  }

  if (!isAuthenticated) {
    return showRegister ? (
      <Register onShowLogin={() => setShowRegister(false)} />
    ) : (
      <Login onShowRegister={() => setShowRegister(true)} />
    );
  }

  if (user?.role === "farmer") {
    return <FarmerDashboard />;
  }

  if (user?.role === "worker") {
    return <WorkerDashboard />;
  }

  return (<Login onShowRegister={() => setShowRegister(true)} />);
}
