
from pathlib import Path

code = r'''import { useCallback, useEffect, useMemo, useState } from "react";
import { authFetch } from "./auth/AuthContext";

type Equipment = {
  id: number;
  owner_id: number;
  name: string;
  category: string;
  description: string;
  location: string;
  price_per_day: number;
  availability: boolean;
};

type RentalRequest = {
  id: number;
  equipment_id: number;
  equipment_name: string;
  owner_id: number;
  farmer_id: number;
  start_date: string;
  rental_days: number;
  estimated_cost: number;
  status: "Pending" | "Accepted" | "Rejected" | "Completed";
};

const categories = [
  "All Equipment",
  "Tractors",
  "Harvesters",
  "Drones",
  "Field Equipment",
  "Planting Equipment",
  "Irrigation",
];

const icons: Record<string, string> = {
  Tractors: "🚜",
  Harvesters: "🌾",
  Drones: "🚁",
  "Field Equipment": "⚙️",
  "Planting Equipment": "🌱",
  Irrigation: "💧",
};

const money = (value: number) =>
  `₹${Number(value || 0).toLocaleString("en-IN")}`;

async function readResponse<T>(response: Response): Promise<T> {
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(data.detail || data.message || `Request failed (${response.status})`);
  }
  return data as T;
}

export default function EquipmentRental() {
  const [equipment, setEquipment] = useState<Equipment[]>([]);
  const [myListings, setMyListings] = useState<Equipment[]>([]);
  const [myRequests, setMyRequests] = useState<RentalRequest[]>([]);
  const [ownerRequests, setOwnerRequests] = useState<RentalRequest[]>([]);
  const [search, setSearch] = useState("");
  const [category, setCategory] = useState("All Equipment");
  const [location, setLocation] = useState("");
  const [selectedEquipment, setSelectedEquipment] = useState<Equipment | null>(null);
  const [bookingDate, setBookingDate] = useState("");
  const [bookingDays, setBookingDays] = useState(1);
  const [confirmation, setConfirmation] = useState("");
  const [activeTab, setActiveTab] = useState<"browse" | "listings" | "requests">("browse");
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [showAddForm, setShowAddForm] = useState(false);
  const [newEquipment, setNewEquipment] = useState({
    name: "",
    category: "Tractors",
    description: "",
    location: "",
    price_per_day: "1000",
  });

  const loadData = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const [allRes, listingsRes, requestsRes, ownerRes] = await Promise.all([
        authFetch("/api/equipment/"),
        authFetch("/api/equipment/my-listings"),
        authFetch("/api/equipment/rental-requests/"),
        authFetch("/api/equipment/owner-requests/"),
      ]);
      const [all, listings, requests, incoming] = await Promise.all([
        readResponse<Equipment[]>(allRes),
        readResponse<Equipment[]>(listingsRes),
        readResponse<RentalRequest[]>(requestsRes),
        readResponse<RentalRequest[]>(ownerRes),
      ]);
      setEquipment(all);
      setMyListings(listings);
      setMyRequests(requests);
      setOwnerRequests(incoming);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to load equipment data.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadData();
  }, [loadData]);

  const filteredEquipment = useMemo(() => equipment.filter((item) => {
    const term = search.toLowerCase().trim();
    const matchesSearch = !term ||
      item.name.toLowerCase().includes(term) ||
      item.category.toLowerCase().includes(term) ||
      item.description.toLowerCase().includes(term);
    const matchesCategory = category === "All Equipment" || item.category === category;
    const matchesLocation = item.location.toLowerCase().includes(location.toLowerCase().trim());
    return matchesSearch && matchesCategory && matchesLocation;
  }), [equipment, search, category, location]);

  const handleBooking = async () => {
    if (!selectedEquipment || !bookingDate) return;
    setSaving(true);
    setError("");
    try {
      const response = await authFetch("/api/equipment/rental-requests/", {
        method: "POST",
        body: JSON.stringify({
          equipment_id: selectedEquipment.id,
          start_date: bookingDate,
          rental_days: bookingDays,
        }),
      });
      await readResponse<RentalRequest>(response);
      setConfirmation(`Your rental request for ${selectedEquipment.name} has been submitted. Estimated cost: ${money(selectedEquipment.price_per_day * bookingDays)}.`);
      setNotice("Rental request submitted successfully.");
      await loadData();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to submit rental request.");
    } finally {
      setSaving(false);
    }
  };

  const closeModal = () => {
    setSelectedEquipment(null);
    setBookingDate("");
    setBookingDays(1);
    setConfirmation("");
  };

  const addEquipment = async (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setSaving(true);
    setError("");
    setNotice("");
    try {
      const response = await authFetch("/api/equipment/", {
        method: "POST",
        body: JSON.stringify({
          ...newEquipment,
          price_per_day: Number(newEquipment.price_per_day),
        }),
      });
      await readResponse<Equipment>(response);
      setNewEquipment({ name: "", category: "Tractors", description: "", location: "", price_per_day: "1000" });
      setShowAddForm(false);
      setNotice("Equipment listing created successfully.");
      await loadData();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to create listing.");
    } finally {
      setSaving(false);
    }
  };

  const updateRentalStatus = async (requestId: number, status: "Accepted" | "Rejected" | "Completed") => {
    setSaving(true);
    setError("");
    setNotice("");
    try {
      const response = await authFetch(`/api/equipment/rental-requests/${requestId}?status=${status}`, {
        method: "PATCH",
      });
      await readResponse<RentalRequest>(response);
      setNotice(`Rental request ${status.toLowerCase()}.`);
      await loadData();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to update rental request.");
    } finally {
      setSaving(false);
    }
  };

  const availableCount = equipment.filter((item) => item.availability).length;
  const pendingCount = ownerRequests.filter((request) => request.status === "Pending").length;

  return (
    <section className="equipment-dashboard" id="equipment">
      <div className="equipment-heading">
        <div>
          <span className="equipment-tag">SMART FARMING SERVICES</span>
          <h2>🚜 Agricultural Equipment Rental</h2>
          <p>Find, rent, and list agricultural machinery for your farm.</p>
        </div>
        <div className="equipment-heading-icon">🌾</div>
      </div>

      <div className="equipment-banner">
        <div>
          <h3>Access Machinery Without Buying It!</h3>
          <p>Reduce farming investment by renting equipment whenever your field needs it.</p>
        </div>
        <span>🚜</span>
      </div>

      <div className="equipment-stat-grid">
        <div className="equipment-stat-card"><span>🚜</span><h3>{equipment.length}</h3><p>Equipment Listings</p></div>
        <div className="equipment-stat-card"><span>✅</span><h3>{availableCount}</h3><p>Currently Available</p></div>
        <div className="equipment-stat-card"><span>📩</span><h3>{pendingCount}</h3><p>Pending Owner Requests</p></div>
      </div>

      <div className="equipment-tabs" style={{ display: "flex", gap: 10, flexWrap: "wrap", margin: "20px 0" }}>
        <button className="rent-equipment-btn" onClick={() => setActiveTab("browse")}>Browse Equipment</button>
        <button className="rent-equipment-btn" onClick={() => setActiveTab("listings")}>My Listings ({myListings.length})</button>
        <button className="rent-equipment-btn" onClick={() => setActiveTab("requests")}>Rental Requests ({myRequests.length + ownerRequests.length})</button>
      </div>

      {error && <div className="equipment-error" role="alert" style={{ padding: 12, margin: "12px 0", color: "#b42318", background: "#fee4e2", borderRadius: 10 }}>{error}</div>}
      {notice && <div className="equipment-notice" role="status" style={{ padding: 12, margin: "12px 0", color: "#067647", background: "#dcfae6", borderRadius: 10 }}>{notice}</div>}

      {activeTab === "browse" && (
        <>
          <div className="equipment-search-card">
            <h3>🔍 Find Agricultural Equipment</h3>
            <div className="equipment-search-grid">
              <input placeholder="Search equipment..." value={search} onChange={(e) => setSearch(e.target.value)} />
              <select value={category} onChange={(e) => setCategory(e.target.value)}>
                {categories.map((item) => <option key={item} value={item}>{item}</option>)}
              </select>
              <input placeholder="Enter location..." value={location} onChange={(e) => setLocation(e.target.value)} />
            </div>
          </div>

          <div className="equipment-list-heading">
            <h3>Available Agricultural Equipment</h3>
            <span>{filteredEquipment.length} listings found</span>
          </div>

          {loading ? <p>Loading equipment from the server...</p> : (
            <div className="equipment-grid">
              {filteredEquipment.map((item) => (
                <div className="equipment-card" key={item.id}>
                  <div className="equipment-card-top">
                    <span className="equipment-icon">{icons[item.category] || "🚜"}</span>
                    <span className={`equipment-status ${item.availability ? "available" : "booked"}`}>
                      {item.availability ? "Available" : "Booked"}
                    </span>
                  </div>
                  <h3>{item.name}</h3>
                  <p className="equipment-category">{item.category}</p>
                  <p className="equipment-description">{item.description}</p>
                  <div className="equipment-details">
                    <span>📍 {item.location}</span>
                    <span>🏢 Owner #{item.owner_id}</span>
                  </div>
                  <div className="equipment-price">{money(item.price_per_day)}<span> / day</span></div>
                  <button className="rent-equipment-btn" disabled={!item.availability || saving} onClick={() => setSelectedEquipment(item)}>
                    {item.availability ? "Request Rental →" : "Currently Booked"}
                  </button>
                </div>
              ))}
            </div>
          )}
          {!loading && filteredEquipment.length === 0 && (
            <div className="equipment-empty"><span>🔍</span><h3>No equipment found</h3><p>Try changing your search or filters.</p></div>
          )}
        </>
      )}

      {activeTab === "listings" && (
        <div className="equipment-owner-panel">
          <div className="equipment-list-heading">
            <h3>My Equipment Listings</h3>
            <button className="rent-equipment-btn" onClick={() => setShowAddForm((value) => !value)}>
              {showAddForm ? "Cancel" : "+ Add Equipment"}
            </button>
          </div>
          {showAddForm && (
            <form className="equipment-search-card" onSubmit={addEquipment}>
              <h3>List Your Equipment</h3>
              <div className="equipment-search-grid">
                <input required placeholder="Equipment name" value={newEquipment.name} onChange={(e) => setNewEquipment({ ...newEquipment, name: e.target.value })} />
                <select value={newEquipment.category} onChange={(e) => setNewEquipment({ ...newEquipment, category: e.target.value })}>
                  {categories.filter((item) => item !== "All Equipment").map((item) => <option key={item}>{item}</option>)}
                </select>
                <input required placeholder="Village / District / Location" value={newEquipment.location} onChange={(e) => setNewEquipment({ ...newEquipment, location: e.target.value })} />
                <input required type="number" min="1" step="0.01" placeholder="Price per day (₹)" value={newEquipment.price_per_day} onChange={(e) => setNewEquipment({ ...newEquipment, price_per_day: e.target.value })} />
              </div>
              <textarea required placeholder="Describe your equipment" value={newEquipment.description} onChange={(e) => setNewEquipment({ ...newEquipment, description: e.target.value })} />
              <button className="equipment-confirm-btn" type="submit" disabled={saving}>{saving ? "Saving..." : "Publish Listing"}</button>
            </form>
          )}
          {loading ? <p>Loading your listings...</p> : myListings.length === 0 ? <p>You have not listed any equipment yet.</p> : (
            <div className="equipment-grid">
              {myListings.map((item) => (
                <div className="equipment-card" key={item.id}>
                  <div className="equipment-card-top"><span className="equipment-icon">{icons[item.category] || "🚜"}</span><span className={`equipment-status ${item.availability ? "available" : "booked"}`}>{item.availability ? "Available" : "Booked"}</span></div>
                  <h3>{item.name}</h3><p className="equipment-category">{item.category}</p><p className="equipment-description">{item.description}</p>
                  <div className="equipment-details"><span>📍 {item.location}</span></div>
                  <div className="equipment-price">{money(item.price_per_day)}<span> / day</span></div>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {activeTab === "requests" && (
        <div className="equipment-requests-panel">
          <h3>Requests I Sent</h3>
          {myRequests.length === 0 ? <p>You have not requested any equipment yet.</p> : myRequests.map((request) => (
            <div className="equipment-search-card" key={`sent-${request.id}`}>
              <strong>#{request.id} · {request.equipment_name}</strong>
              <p>Start: {request.start_date} · {request.rental_days} day(s) · {money(request.estimated_cost)}</p>
              <span className={`equipment-status ${request.status.toLowerCase()}`}>{request.status}</span>
            </div>
          ))}
          <h3 style={{ marginTop: 24 }}>Requests for My Equipment</h3>
          {ownerRequests.length === 0 ? <p>No one has requested your equipment yet.</p> : ownerRequests.map((request) => (
            <div className="equipment-search-card" key={`incoming-${request.id}`}>
              <strong>#{request.id} · {request.equipment_name}</strong>
              <p>Requested start: {request.start_date} · {request.rental_days} day(s) · {money(request.estimated_cost)}</p>
              <p>Status: <strong>{request.status}</strong> · Farmer account #{request.farmer_id}</p>
              {request.status === "Pending" && (
                <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
                  <button className="rent-equipment-btn" disabled={saving} onClick={() => void updateRentalStatus(request.id, "Accepted")}>Accept</button>
                  <button className="rent-equipment-btn" disabled={saving} onClick={() => void updateRentalStatus(request.id, "Rejected")}>Reject</button>
                </div>
              )}
              {request.status === "Accepted" && (
                <button className="rent-equipment-btn" disabled={saving} onClick={() => void updateRentalStatus(request.id, "Completed")}>Mark Completed</button>
              )}
            </div>
          ))}
        </div>
      )}

      <p className="equipment-disclaimer">
        Rental requests and equipment listings are stored in your account. Prices shown are per day; payments are not processed by this module.
      </p>

      {selectedEquipment && (
        <div className="equipment-modal-overlay">
          <div className="equipment-modal">
            <button className="equipment-modal-close" onClick={closeModal}>×</button>
            <h2>Request Equipment Rental</h2>
            <div className="equipment-selected-info">
              <span>{icons[selectedEquipment.category] || "🚜"}</span>
              <div><h3>{selectedEquipment.name}</h3><p>{money(selectedEquipment.price_per_day)} / day</p></div>
            </div>
            {!confirmation ? (
              <>
                <label>Rental Start Date</label>
                <input type="date" min={new Date().toISOString().split("T")[0]} value={bookingDate} onChange={(e) => setBookingDate(e.target.value)} />
                <label>Number of Rental Days</label>
                <input type="number" min="1" max="30" value={bookingDays} onChange={(e) => setBookingDays(Math.max(1, Math.min(30, Number(e.target.value) || 1)))} />
                <div className="equipment-total">Estimated Total: <strong>{money(selectedEquipment.price_per_day * bookingDays)}</strong></div>
                <button className="equipment-confirm-btn" onClick={() => void handleBooking()} disabled={!bookingDate || saving}>{saving ? "Submitting..." : "Submit Rental Request"}</button>
              </>
            ) : (
              <div className="equipment-confirmation"><span>✅</span><h3>Request Submitted!</h3><p>{confirmation}</p><button className="equipment-confirm-btn" onClick={closeModal}>Close</button></div>
            )}
            <p className="equipment-demo-note">The owner must accept your request before the rental is confirmed.</p>
          </div>
        </div>
      )}
    </section>
  );
}
'''
path = Path("/mnt/data/EquipmentRental_Authenticated.tsx")
path.write_text(code, encoding="utf-8")
print(f"Created: {path}")
