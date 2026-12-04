import { useEffect, useMemo, useState } from "react";
import { useAuth } from "./auth/AuthContext";

// ==========================================
// TYPES
// ==========================================

type Worker = {
  id: number;
  name: string;
  phone: string;
  state: string;
  district: string;
  village: string;
  skills: string;
  experience: number;
  daily_wage: number;
  availability: boolean;
};

type HiringRequest = {
  id: number;
  labourer_id: number;
  farmer_name: string;
  work_description: string;
  work_date: string;
  status: string;
};

// ==========================================
// CONSTANTS
// ==========================================

const categories = [
  "All Services",
  "Tractor Driving",
  "Ploughing",
  "Harvesting",
  "Sowing",
  "Irrigation",
  "Drone Operator",
  "Farm Labour",
];

// ==========================================
// HELPER FUNCTIONS
// ==========================================

function getWorkerIcon(skills: string) {
  const value = skills.toLowerCase();

  if (value.includes("tractor") || value.includes("plough")) return "🚜";
  if (value.includes("drone")) return "🚁";
  if (value.includes("harvest")) return "🌾";
  if (value.includes("irrigation")) return "💧";
  if (value.includes("soil")) return "🧪";
  if (value.includes("electric")) return "⚡";

  return "👨‍🌾";
}

function getLocalDate() {
  const today = new Date();
  const offset = today.getTimezoneOffset();

  return new Date(today.getTime() - offset * 60000)
    .toISOString()
    .split("T")[0];
}

// ==========================================
// MAIN COMPONENT
// ==========================================

function LabourMarketplace() {
  const { user, authFetch } = useAuth();
  // ==========================================
  // WORKER STATES
  // ==========================================

  const [workers, setWorkers] = useState<Worker[]>([]);
  const [requests, setRequests] = useState<HiringRequest[]>([]);

  const [search, setSearch] = useState("");
  const [category, setCategory] = useState("All Services");
  const [location, setLocation] = useState("");

  const [minWage, setMinWage] = useState("");
  const [maxWage, setMaxWage] = useState("");

  // ==========================================
  // BOOKING STATES
  // ==========================================

  const [bookingWorker, setBookingWorker] = useState<Worker | null>(null);

  const [bookingDate, setBookingDate] = useState("");
  const [bookingDescription, setBookingDescription] = useState("");

  const [bookingMessage, setBookingMessage] = useState("");
  const [confirmation, setConfirmation] = useState("");

  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");

  const [showRequests, setShowRequests] = useState(false);

  // ==========================================
  // FETCH WORKERS
  // ==========================================
// Dashboard statistics
const availableCount = workers.filter(
  (worker) => worker.availability
).length;

const totalRequests = requests.length;

const pendingRequests = requests.filter(
  (request) => request.status === "Pending"
).length;

const acceptedRequests = requests.filter(
  (request) => request.status === "Accepted"
).length;
  async function fetchWorkers() {
    try {
      setLoading(true);
      setError("");

      const params = new URLSearchParams();

      if (location.trim()) {
        params.append("district", location.trim());
      }

      if (category !== "All Services") {
        params.append("skill", category);
      }

      if (minWage) {
        params.append("min_wage", minWage);
      }

      if (maxWage) {
        params.append("max_wage", maxWage);
      }

      params.append("available", "true");

      const response = await authFetch(`/api/labourers/?${params.toString()}`);

      if (!response.ok) {
        throw new Error("Unable to retrieve labourers.");
      }

      const data: Worker[] = await response.json();

      setWorkers(data);
    } catch (err) {
      console.error("Worker fetching error:", err);

      setError(
        "Unable to connect to the Labour Marketplace. Check whether the backend is running."
      );
    } finally {
      setLoading(false);
    }
  }

  // ==========================================
  // FETCH HIRING REQUESTS
  // ==========================================

  async function fetchRequests() {
    try {
      const response = await authFetch("/api/labourers/hiring-requests/");

      if (!response.ok) {
        throw new Error("Unable to retrieve hiring requests.");
      }

      const data: HiringRequest[] = await response.json();

      setRequests(data);
    } catch (err) {
      console.error("Hiring request error:", err);
      setError("Unable to load hiring requests.");
    }
  }

  // ==========================================
  // INITIAL DATA LOADING
  // ==========================================

  useEffect(() => {
    if (user?.role === "farmer") fetchWorkers();
  }, [user?.role, category, location, minWage, maxWage]);

  useEffect(() => {
    if (user?.role === "farmer") fetchRequests();
  }, [user?.role]);

  // ==========================================
  // CLIENT-SIDE SEARCH
  // ==========================================

  const filteredWorkers = useMemo(() => {
    return workers.filter((worker) => {
      const searchValue = search.toLowerCase();

      return (
        worker.name.toLowerCase().includes(searchValue) ||
        worker.skills.toLowerCase().includes(searchValue) ||
        worker.village.toLowerCase().includes(searchValue) ||
        worker.district.toLowerCase().includes(searchValue)
      );
    });
  }, [workers, search]);

  // ==========================================
  // OPEN BOOKING MODAL
  // ==========================================

  function openBooking(worker: Worker) {
    setBookingWorker(worker);

    setBookingDate("");
    setBookingDescription("");

    setBookingMessage("");
    setConfirmation("");
  }

  // ==========================================
  // CREATE HIRING REQUEST
  // ==========================================

  async function confirmBooking() {
    if (!bookingWorker) return;

    if (!bookingDate) {
      setBookingMessage("Please select a work date.");
      return;
    }

    if (!bookingDescription.trim()) {
      setBookingMessage("Please describe the agricultural work.");
      return;
    }

    if (bookingDate < getLocalDate()) {
      setBookingMessage("Work date cannot be in the past.");
      return;
    }

    try {
      setSubmitting(true);
      setBookingMessage("");

      const response = await authFetch(
        "/api/labourers/hiring-requests/",
        {
          method: "POST",
          body: JSON.stringify({
            labourer_id: bookingWorker.id,
            work_description: bookingDescription.trim(),
            work_date: bookingDate,
          }),
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail || "Unable to create hiring request."
        );
      }

      setConfirmation(
        `Hiring request #${data.id} successfully submitted for ${bookingWorker.name}. Status: ${data.status}.`
      );

      setBookingWorker(null);

      await fetchWorkers();
      await fetchRequests();

    } catch (err) {
      setBookingMessage(
        err instanceof Error
          ? err.message
          : "Something went wrong."
      );
    } finally {
      setSubmitting(false);
    }
  }

  // ==========================================
  // STATISTICS
// RENDER
  // ==========================================

  if (user?.role !== "farmer") return null;

  return (
    <section className="labour-dashboard" id="labour">

      {/* =====================================
          HEADER
      ===================================== */}

      <div className="labour-heading">

        <div>
          <h2>👨‍🌾 Agricultural Labour Marketplace</h2>

          <p>
            Find skilled agricultural workers and service providers.
          </p>
        </div>

        <div className="labour-header-actions">
          <span className="labour-badge">🤝 Farm Connect · {user?.name}</span>
        </div>

      </div>

      {/* =====================================
          BANNER
      ===================================== */}

      <div className="labour-banner">

        <div>
          <h2>Find the Right People for Your Farm 🌱</h2>

          <p>
            Connect with experienced workers, technicians and
            agricultural equipment operators.
          </p>
        </div>

        <span>🚜</span>

      </div>

      {/* =====================================
          STATISTICS
      ===================================== */}

      <div className="labour-stat-grid">

        <div className="labour-stat">
          <span>👨‍🌾</span>
          <p>Available Workers</p>
          <h2>{availableCount}</h2>
        </div>

        <div className="labour-stat">
          <span>📋</span>
          <p>Total Hiring Requests</p>
          <h2>{totalRequests}</h2>
        </div>

        <div className="labour-stat">
          <span>⏳</span>
          <p>Pending Requests</p>
          <h2>{pendingRequests}</h2>
        </div>

        <div className="labour-stat">
          <span>✅</span>
          <p>Accepted Requests</p>
          <h2>{acceptedRequests}</h2>
        </div>

      </div>

      {/* =====================================
          SEARCH AND FILTER
      ===================================== */}

      <div className="labour-search-card">

        <h3>🔍 Find Agricultural Services</h3>

        <div className="labour-search-grid">

          <input
            type="text"
            placeholder="Search worker or skill..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />

          <select
            value={category}
            onChange={(e) => setCategory(e.target.value)}
          >
            {categories.map((item) => (
              <option key={item} value={item}>
                {item}
              </option>
            ))}
          </select>

          <input
            type="text"
            placeholder="Enter district..."
            value={location}
            onChange={(e) => setLocation(e.target.value)}
          />

        </div>

        <div className="labour-search-grid">

          <input
            type="number"
            min="0"
            placeholder="Minimum daily wage ₹"
            value={minWage}
            onChange={(e) => setMinWage(e.target.value)}
          />

          <input
            type="number"
            min="0"
            placeholder="Maximum daily wage ₹"
            value={maxWage}
            onChange={(e) => setMaxWage(e.target.value)}
          />

          <button
            className="book-worker-btn"
            onClick={() => {
              setSearch("");
              setCategory("All Services");
              setLocation("");
              setMinWage("");
              setMaxWage("");
            }}
          >
            Clear Filters
          </button>

        </div>

      </div>

      {/* =====================================
          AVAILABLE WORKERS
      ===================================== */}

      <div className="worker-section">

        <div className="worker-section-heading">

          <h3>Available Service Providers</h3>

          <span>
            {filteredWorkers.length} workers found
          </span>

        </div>

        {loading && (
          <div className="no-workers">
            <h3>⏳ Loading agricultural workers...</h3>
          </div>
        )}

        {error && (
          <div className="booking-error" role="alert">
            {error}
          </div>
        )}

        {!loading && !error && (

          <div className="worker-grid">

            {filteredWorkers.map((worker) => (

              <article className="worker-card" key={worker.id}>

                <div className="worker-top">

                  <span className="worker-icon">
                    {getWorkerIcon(worker.skills)}
                  </span>

                  <span
                    className={
                      worker.availability
                        ? "availability available"
                        : "availability busy"
                    }
                  >
                    {worker.availability
                      ? "Available"
                      : "Unavailable"}
                  </span>

                </div>

                <h3>{worker.name}</h3>

                <p className="worker-occupation">
                  {worker.skills}
                </p>

                <span className="verified-badge">
                  ✓ Registered Worker
                </span>

                <div className="worker-details">

                  <p>📍 {worker.village}, {worker.district}</p>

                  <p>🗺️ {worker.state}</p>

                  <p>
                    💼 {worker.experience} years experience
                  </p>

                  <p>📞 {worker.phone}</p>

                </div>

                <div className="worker-price">

                  <strong>
                    ₹{worker.daily_wage.toLocaleString("en-IN")}
                  </strong>

                  <span>/ day</span>

                </div>

                <button
                  className="book-worker-btn"
                  disabled={!worker.availability}
                  onClick={() => openBooking(worker)}
                >
                  {worker.availability
                    ? "Hire Now →"
                    : "Currently Unavailable"}
                </button>

              </article>

            ))}

          </div>

        )}

        {!loading && !error && filteredWorkers.length === 0 && (

          <div className="no-workers">

            <span>🔎</span>

            <h3>No workers found</h3>

            <p>
              Try another skill, wage range or location.
            </p>

          </div>

        )}

      </div>

      {/* =====================================
          HIRING REQUEST HISTORY
      ===================================== */}

      <div className="labour-search-card">

        <div className="worker-section-heading">

          <h3>📋 Hiring Request History</h3>

          <button
            className="book-worker-btn"
            style={{ width: "auto", marginTop: 0 }}
            onClick={async () => {
              if (!showRequests) {
                await fetchRequests();
              }

              setShowRequests(!showRequests);
            }}
          >
            {showRequests ? "Hide Requests" : "View Requests"}
          </button>

        </div>

        {showRequests && (

          <div className="worker-grid">

            {requests.map((request) => (

              <article
                className="worker-card"
                key={request.id}
              >

                <h3>Request #{request.id}</h3>

                <div className="worker-details">

                  <p>👨‍🌾 Farmer: {request.farmer_name}</p>

                  <p>👤 Labourer ID: {request.labourer_id}</p>

                  <p>📝 {request.work_description}</p>

                  <p>📅 {request.work_date}</p>

                </div>

                <span className="availability available">
                  {request.status}
                </span>

              </article>

            ))}

            {requests.length === 0 && (
              <p>No hiring requests found.</p>
            )}

          </div>

        )}

      </div>

      {/* =====================================
          BOOKING SUCCESS
      ===================================== */}

      {confirmation && (

        <div className="booking-success" role="status">
          ✅ {confirmation}
        </div>

      )}

      {/* =====================================
          HIRING / BOOKING MODAL
      ===================================== */}

      {bookingWorker && (

        <div className="booking-overlay">

          <div className="booking-modal">

            <button
              className="close-booking"
              onClick={() => setBookingWorker(null)}
              aria-label="Close booking dialog"
            >
              ✕
            </button>

            <span className="booking-icon">
              {getWorkerIcon(bookingWorker.skills)}
            </span>

            <h2>Hire Agricultural Worker</h2>

            <p>
              You are sending a hiring request to
              <strong> {bookingWorker.name}</strong>.
            </p>

            <div className="booking-worker-info">

              <span>{bookingWorker.skills}</span>

              <strong>
                ₹{bookingWorker.daily_wage.toLocaleString("en-IN")} / day
              </strong>

            </div>

            <label htmlFor="booking-date">
              Select Work Date
            </label>

            <input
              id="booking-date"
              type="date"
              min={getLocalDate()}
              value={bookingDate}
              onChange={(e) => setBookingDate(e.target.value)}
            />

            <label htmlFor="work-description">
              Work Description
            </label>

            <textarea
              id="work-description"
              placeholder="Describe the agricultural work required..."
              value={bookingDescription}
              onChange={(e) => setBookingDescription(e.target.value)}
              rows={3}
            />

            {bookingMessage && (

              <p className="booking-error" role="alert">
                {bookingMessage}
              </p>

            )}

            <button
              className="confirm-booking-btn"
              onClick={confirmBooking}
              disabled={submitting}
            >
              {submitting
                ? "Submitting Request..."
                : "Submit Hiring Request"}
            </button>

            <small>
              Your request will be stored in the Smart Agriculture database.
            </small>

          </div>

        </div>

      )}

    </section>
  );
}

export default LabourMarketplace;