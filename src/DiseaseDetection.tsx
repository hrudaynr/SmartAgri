import { useState } from "react";
import "./DiseaseDetection.css";

// ==========================================
// TYPES
// ==========================================

interface Prediction {
  class_name: string;
  plant: string;
  disease: string;
  confidence: number;

  prediction_status?: "high" | "moderate" | "low";
  requires_confirmation?: boolean;
  message?: string;
}

interface Recommendations {
  available: boolean;
  class_name?: string;
  category?: string;
  title?: string;
  summary?: string;
  immediate_actions?: string[];
  prevention?: string[];
  recovery?: string[];
  caution?: string;
  message?: string;
}

interface DetectionResponse {
  success: boolean;
  filename: string;
  image_dimensions: {
    width: number;
    height: number;
  };
  prediction: Prediction;
  top_predictions: Prediction[];
  recommendations?: Recommendations;
}

// ==========================================
// COMPONENT
// ==========================================

export default function DiseaseDetection() {
  const [image, setImage] = useState<string | null>(null);
  const [fileName, setFileName] = useState("");
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<DetectionResponse | null>(null);
  const [error, setError] = useState("");

  // ==========================================
  // IMAGE UPLOAD
  // ==========================================

  const handleImageUpload = (
    event: React.ChangeEvent<HTMLInputElement>
  ) => {
    const file = event.target.files?.[0];

    if (!file) return;

    if (!["image/jpeg", "image/png", "image/webp"].includes(file.type)) {
      setError("Please upload a JPG, PNG or WEBP image.");
      event.target.value = "";
      return;
    }

    if (file.size > 5 * 1024 * 1024) {
      setError("Image size must be below 5 MB.");
      event.target.value = "";
      return;
    }

    if (image) {
      URL.revokeObjectURL(image);
    }

    const imageURL = URL.createObjectURL(file);

    setImage(imageURL);
    setFileName(file.name);
    setSelectedFile(file);

    setResult(null);
    setError("");
  };

  // ==========================================
  // REMOVE IMAGE
  // ==========================================

  const removeImage = () => {
    if (image) {
      URL.revokeObjectURL(image);
    }

    setImage(null);
    setFileName("");
    setSelectedFile(null);
    setResult(null);
    setError("");
  };

  // ==========================================
  // DISEASE PREDICTION API
  // ==========================================

  const analyzeImage = async () => {
    if (!selectedFile) {
      setError("Please upload a leaf image first.");
      return;
    }

    setLoading(true);
    setError("");
    setResult(null);

    try {
      const formData = new FormData();
      formData.append("file", selectedFile);

      const response = await fetch(
        "http://127.0.0.1:8000/api/disease-detection",
        {
          method: "POST",
          body: formData,
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail || "Disease detection failed."
        );
      }

      setResult(data);

    } catch (err) {
      console.error("AI prediction error:", err);

      setError(
        err instanceof Error
          ? err.message
          : "Unable to connect to the AI server."
      );

    } finally {
      setLoading(false);
    }
  };

  // ==========================================
  // FORMAT TEXT
  // ==========================================

  const formatName = (name: string) => {
    return name
      .replaceAll("_", " ")
      .replaceAll("  ", " ")
      .trim();
  };

  // ==========================================
  // RECOMMENDATION CARD
  // ==========================================

  const RecommendationCard = ({
    icon,
    title,
    items,
  }: {
    icon: string;
    title: string;
    items?: string[];
  }) => {
    if (!items || items.length === 0) return null;

    return (
      <div className="recommendation-card">
        <div className="recommendation-card-heading">
          <span>{icon}</span>
          <h4>{title}</h4>
        </div>

        <ul>
          {items.map((item, index) => (
            <li key={index}>{item}</li>
          ))}
        </ul>
      </div>
    );
  };

  // ==========================================
  // UI
  // ==========================================

  return (
    <section
      className="disease-section"
      id="disease-detection"
    >
      {/* HEADING */}

      <div className="disease-heading">
        <div>
          <span className="disease-tag">
            AI POWERED AGRICULTURE
          </span>

          <h2>Plant Disease Detection 🌿</h2>

          <p>
            Detect crop diseases early and protect your harvest
            using intelligent image analysis.
          </p>
        </div>

        <div className="disease-heading-icon">
          🔬
        </div>
      </div>

      {/* MAIN CONTAINER */}

      <div className="disease-container">

        {/* IMAGE UPLOAD */}

        <div className="disease-upload-card">
          <div className="disease-card-heading">
            <h3>Upload Crop Image</h3>
            <span>Step 01</span>
          </div>

          {!image ? (
            <label className="disease-upload-area">
              <input
                type="file"
                accept="image/jpeg,image/png,image/webp"
                onChange={handleImageUpload}
                hidden
              />

              <div className="upload-icon">📸</div>

              <h3>Upload a leaf image</h3>

              <p>
                Drag and drop your image here or browse files
              </p>

              <span className="upload-button">
                Choose Image
              </span>

              <small>
                PNG, JPG or WEBP · Maximum 5 MB
              </small>
            </label>
          ) : (
            <div className="disease-preview">
              <img
                src={image}
                alt="Uploaded crop leaf"
              />

              <div className="preview-details">
                <span>✓ Image uploaded successfully</span>
                <p>{fileName}</p>
              </div>

              <button
                className="remove-image-button"
                onClick={removeImage}
                disabled={loading}
              >
                Remove Image
              </button>
            </div>
          )}

          {/* ANALYZE BUTTON */}

          {image && (
            <button
              className="analyze-button"
              onClick={analyzeImage}
              disabled={loading}
            >
              {loading
                ? "🔄 Analyzing Image..."
                : "🔬 Analyze Plant Disease"}
            </button>
          )}
        </div>

        {/* INFORMATION SECTION */}

        <div className="disease-info-card">
          <div className="disease-card-heading">
            <h3>Analysis Information</h3>
            <span>Step 02</span>
          </div>

          <div className="disease-info-item">
            <span>🌱</span>
            <div>
              <h4>Image Analysis</h4>
              <p>
                AI examines the uploaded leaf image
                using computer vision.
              </p>
            </div>
          </div>

          <div className="disease-info-item">
            <span>🦠</span>
            <div>
              <h4>Disease Identification</h4>
              <p>
                MobileNetV3-Large classifies the image
                into one of 38 trained categories.
              </p>
            </div>
          </div>

          <div className="disease-info-item">
            <span>📊</span>
            <div>
              <h4>Prediction Confidence</h4>
              <p>
                View the top three predictions
                and their model confidence scores.
              </p>
            </div>
          </div>

          <div className="disease-info-item">
            <span>💡</span>
            <div>
              <h4>Smart Recommendations</h4>
              <p>
                Receive plant care, prevention
                and management guidance.
              </p>
            </div>
          </div>
        </div>
      </div>

      {/* ERROR MESSAGE */}

      {error && (
        <div className="disease-error">
          ⚠️ {error}
        </div>
      )}

      {/* LOADING MESSAGE */}

      {loading && (
        <div className="disease-loading">
          <div className="loading-spinner"></div>

          <h3>AI is analyzing your leaf image...</h3>

          <p>
            MobileNetV3-Large is examining the image.
            Please wait.
          </p>
        </div>
      )}

      {/* RESULT SECTION */}

      <div className="disease-result-card">

        {!result && !loading && (
          <>
            <div className="result-icon">🤖</div>

            <div>
              <h3>AI Analysis Results</h3>

              <p>
                {image
                  ? "Your image is ready. Click Analyze Plant Disease to start prediction."
                  : "Upload a crop image to begin the disease detection process."}
              </p>

              <span className="model-status">
                MOBILENETV3-LARGE · 38 CLASSES
              </span>
            </div>
          </>
        )}

        {/* SUCCESSFUL PREDICTION */}

        {result && (
          <div className="prediction-results">

            <div className="result-icon">🌿</div>

            <h3>AI Analysis Completed!</h3>

            {/* MAIN PREDICTION */}

            <div className="prediction-main">
              <span className="prediction-label">
                IDENTIFIED PLANT
              </span>

              <h2>
                {formatName(result.prediction.plant)}
              </h2>

              <span className="prediction-label">
                DETECTED CONDITION
              </span>

              <h2>
                {formatName(result.prediction.disease)}
              </h2>

<div className="confidence-display">
  <span>Model Score (Softmax)</span>

  <strong>
    {result.prediction.confidence.toFixed(4)}%
  </strong>
</div>

<div className="confidence-bar">
  <div
    className="confidence-fill"
    style={{
      width: `${Math.min(
        Math.max(result.prediction.confidence, 0),
        100
      )}%`,
    }}
  />
</div>

<div className={`confidence-warning ${result.prediction.prediction_status || "moderate"}`}>
  <strong>
    {result.prediction.prediction_status === "high"
      ? "High model score"
      : result.prediction.prediction_status === "moderate"
      ? "Moderate model score"
      : "Low model score"}
  </strong>

  <p>
    {result.prediction.message ||
      "Please verify this result before taking agricultural action."}
  </p>
</div>

              <div className="confidence-bar">
                <div
                  className="confidence-fill"
                  style={{
                    width: `${Math.min(
                      result.prediction.confidence,
                      100
                    )}%`,
                  }}
                />
              </div>
            </div>

            {/* TOP THREE PREDICTIONS */}

            <div className="top-predictions">
              <h3>Top 3 Predictions</h3>

              {result.top_predictions.map((item, index) => (
                <div
                  className="prediction-item"
                  key={item.class_name}
                >
                  <div className="prediction-rank">
                    #{index + 1}
                  </div>

                  <div className="prediction-details">
                    <strong>
                      {formatName(item.plant)}
                    </strong>

                    <p>
                      {formatName(item.disease)}
                    </p>
                  </div>

                  <span className="prediction-percentage">
                    {item.confidence.toFixed(2)}%
                  </span>
                </div>
              ))}
            </div>

            {/* ==================================
                AI RECOMMENDATIONS
            ================================== */}

            {result.recommendations && (
              <div className="recommendations-section">

                <div className="recommendations-header">
                  <span className="recommendations-icon">
                    💡
                  </span>

                  <div>
                    <span className="recommendations-tag">
                      SMART AGRICULTURE AI
                    </span>

                    <h3>
                      {result.recommendations.available
                        ? result.recommendations.title
                        : "Recommendations"}
                    </h3>
                  </div>
                </div>

                {result.recommendations.available ? (
                  <>
                    <p className="recommendations-summary">
                      {result.recommendations.summary}
                    </p>

                    <div className="recommendations-grid">

                      <RecommendationCard
                        icon="🚨"
                        title="Immediate Actions"
                        items={
                          result.recommendations.immediate_actions
                        }
                      />

                      <RecommendationCard
                        icon="🛡️"
                        title="Prevention Methods"
                        items={
                          result.recommendations.prevention
                        }
                      />

                      <RecommendationCard
                        icon="🌱"
                        title="Recovery Guidance"
                        items={
                          result.recommendations.recovery
                        }
                      />

                    </div>

                    {result.recommendations.caution && (
                      <div className="recommendation-caution">
                        <span>⚠️</span>

                        <div>
                          <strong>Important Precaution</strong>

                          <p>
                            {result.recommendations.caution}
                          </p>
                        </div>
                      </div>
                    )}
                  </>
                ) : (
                  <p className="recommendations-summary">
                    {result.recommendations.message ||
                      "Recommendations are currently unavailable."}
                  </p>
                )}
              </div>
            )}

            {!result.recommendations && (
              <div className="recommendations-summary">
                Recommendations were not included in the API response.
              </div>
            )}

            {/* DISCLAIMER */}

            <div className="prediction-disclaimer">
              ⚠️ AI prediction is an initial screening result,
              not a confirmed agricultural diagnosis.
              Verify uncertain results with an agricultural expert.
            </div>

          </div>
        )}
      </div>
    </section>
  );
}