import "./SmartAgriLoader.css";

export default function SmartAgriLoader() {
  return (
    <div className="smart-loader-screen">
      <div className="smart-loader-card">

        {/* Animated SMART AGRI Text */}
        <div className="smart-agri-animation">
          {"SMART".split("").map((letter, index) => (
            <span
              key={`smart-${index}`}
              style={{ animationDelay: `${index * 0.12}s` }}
            >
              {letter}
            </span>
          ))}

          <span className="loader-space"></span>

          {"AGRI".split("").map((letter, index) => (
            <span
              key={`agri-${index}`}
              style={{ animationDelay: `${(index + 5) * 0.12}s` }}
            >
              {letter}
            </span>
          ))}
        </div>

        {/* Brand Description */}
        <p className="smart-loader-description">
          Intelligent Agriculture. Sustainable Future.
        </p>

        {/* Loading Progress Bar */}
        <div className="smart-loader-bar">
          <div className="smart-loader-progress"></div>
        </div>

        {/* Loading Status */}
        <p className="smart-loader-status">
          Preparing your farming dashboard...
        </p>

      </div>

      {/* Footer */}
      <div className="smart-loader-footer">
        POWERED BY SMART AGRICULTURE AI
      </div>
    </div>
  );
}