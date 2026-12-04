import { useCallback, useEffect, useMemo, useState } from "react";
import { useAuth } from "./auth/AuthContext";
import { GlowCard } from "./components/ui/spotlight-card";

declare global {
  interface Window {
    Razorpay?: any;
  }
}

type CropListing = {
  id: number;
  farmer_id: number;
  crop: string;
  icon: string;
  farmer: string;
  location: string;
  quantity: number;
  price: number;
  quality: string;
  harvestDate: string;
  description: string;
  status: string;
};

type CropEnquiry = {
  id: number;
  listing_id: number;
  crop: string;
  buyer_id: number;
  buyer: string;
  farmer_id: number;
  farmer: string;
  offer_price: number | null;
  message: string;
  status: string;
  created_at: string | null;
};

type CropOrder = {
  id: number;
  enquiry_id: number;
  listing_id: number;
  crop: string;
  buyer_id: number;
  buyer: string;
  farmer_id: number;
  farmer: string;
  quantity_kg: number;
  price_per_quintal: number;
  total_amount: number;
  status: string;
  created_at: string | null;
};

const cropOptions = [
  "Tomato", "Rice", "Groundnut", "Maize", "Onion",
  "Potato", "Wheat", "Chilli", "Other",
];

function cropIcon(crop: string) {
  const value = crop.toLowerCase();
  if (value.includes("tomato")) return "🍅";
  if (value.includes("rice") || value.includes("paddy")) return "🌾";
  if (value.includes("groundnut")) return "🥜";
  if (value.includes("maize") || value.includes("corn")) return "🌽";
  if (value.includes("onion")) return "🧅";
  if (value.includes("potato")) return "🥔";
  if (value.includes("chilli") || value.includes("pepper")) return "🌶️";
  return "🌱";
}

function localDate() {
  const now = new Date();
  return new Date(now.getTime() - now.getTimezoneOffset() * 60000)
    .toISOString().slice(0, 10);
}

function getError(data: any, fallback: string) {
  return typeof data?.detail === "string" ? data.detail : fallback;
}

export default function FarmerMarketplace() {
  const { user, authFetch } = useAuth();

  const [listings, setListings] = useState<CropListing[]>([]);
  const [myListings, setMyListings] = useState<CropListing[]>([]);
  const [sentEnquiries, setSentEnquiries] = useState<CropEnquiry[]>([]);
  const [receivedEnquiries, setReceivedEnquiries] = useState<CropEnquiry[]>([]);
  const [buyerOrders, setBuyerOrders] = useState<CropOrder[]>([]);
  const [farmerOrders, setFarmerOrders] = useState<CropOrder[]>([]);
  const [paymentStatuses, setPaymentStatuses] = useState<Record<number, string>>({});

  const [search, setSearch] = useState("");
  const [location, setLocation] = useState("");
  const [sort, setSort] = useState("default");
  const [activeView, setActiveView] = useState<"browse" | "mine" | "enquiries" | "orders">("browse");

  const [showListingForm, setShowListingForm] = useState(false);
  const [selectedListing, setSelectedListing] = useState<CropListing | null>(null);
  const [enquiryMessage, setEnquiryMessage] = useState("");
  const [offerPrice, setOfferPrice] = useState("");

  const [newCrop, setNewCrop] = useState("");
  const [newLocation, setNewLocation] = useState("");
  const [newQuantity, setNewQuantity] = useState("");
  const [newPrice, setNewPrice] = useState("");
  const [newQuality, setNewQuality] = useState("Premium");
  const [newHarvestDate, setNewHarvestDate] = useState(localDate());
  const [newDescription, setNewDescription] = useState("");

  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  const loadData = useCallback(async () => {
    try {
      setLoading(true);
      setError("");
      const params = new URLSearchParams();
      if (search.trim()) params.set("search", search.trim());
      if (location.trim()) params.set("location", location.trim());
      if (sort !== "default") params.set("sort", sort);

      const [browseRes, mineRes, sentRes, receivedRes, buyerOrdersRes, farmerOrdersRes] = await Promise.all([
        authFetch(`/api/marketplace/listings?${params.toString()}`),
        authFetch("/api/marketplace/my-listings"),
        authFetch("/api/marketplace/enquiries/sent"),
        authFetch("/api/marketplace/enquiries/received"),
        authFetch("/api/orders/buyer"),
        authFetch("/api/orders/farmer"),
      ]);

      const responses = [browseRes, mineRes, sentRes, receivedRes, buyerOrdersRes, farmerOrdersRes];
      const payloads = await Promise.all(responses.map((response) => response.json()));

      const failed = responses.findIndex((response) => !response.ok);
      if (failed !== -1) {
        throw new Error(getError(payloads[failed], "Unable to load marketplace data."));
      }

      const toListing = (item: any): CropListing => ({
        ...item,
        icon: cropIcon(item.crop),
        harvestDate: item.harvest_date,
      });

      setListings(payloads[0].map(toListing));
      setMyListings(payloads[1].map(toListing));
      setSentEnquiries(payloads[2]);
      setReceivedEnquiries(payloads[3]);
      setBuyerOrders(payloads[4]);
      setFarmerOrders(payloads[5]);

      const allOrders: CropOrder[] = [...payloads[4], ...payloads[5]];
      const uniqueOrders = Array.from(new Map(allOrders.map((order) => [order.id, order])).values());
      const paymentEntries = await Promise.all(uniqueOrders.map(async (order) => {
        try {
          const paymentResponse = await authFetch(`/api/payments/order/${order.id}`);
          if (!paymentResponse.ok) return [order.id, "Unknown"] as const;
          const paymentData = await paymentResponse.json();
          return [order.id, paymentData.status || "Unpaid"] as const;
        } catch {
          return [order.id, "Unknown"] as const;
        }
      }));
      setPaymentStatuses(Object.fromEntries(paymentEntries));
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to load marketplace.");
    } finally {
      setLoading(false);
    }
  }, [authFetch, search, location, sort]);

  useEffect(() => {
    if (user?.role === "farmer") void loadData();
  }, [user?.role, loadData]);

  const filteredListings = useMemo(() => listings, [listings]);

  function resetListingForm() {
    setNewCrop("");
    setNewLocation("");
    setNewQuantity("");
    setNewPrice("");
    setNewQuality("Premium");
    setNewHarvestDate(localDate());
    setNewDescription("");
  }

  async function handleAddListing(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    if (!newCrop || !newLocation.trim() || !newQuantity || !newPrice || !newHarvestDate) return;

    try {
      setSubmitting(true);
      setError("");
      setNotice("");
      const response = await authFetch("/api/marketplace/listings", {
        method: "POST",
        body: JSON.stringify({
          crop: newCrop,
          location: newLocation.trim(),
          quantity: Number(newQuantity),
          price: Number(newPrice),
          quality: newQuality,
          harvest_date: newHarvestDate,
          description: newDescription.trim(),
        }),
      });
      const data = await response.json();
      if (!response.ok) throw new Error(getError(data, "Unable to publish crop listing."));

      setShowListingForm(false);
      resetListingForm();
      setNotice(`Your ${data.crop} listing has been published successfully.`);
      setActiveView("mine");
      await loadData();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to publish listing.");
    } finally {
      setSubmitting(false);
    }
  }

  async function handleEnquiry(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    if (!selectedListing || !enquiryMessage.trim()) return;

    try {
      setSubmitting(true);
      setError("");
      const response = await authFetch("/api/marketplace/enquiries", {
        method: "POST",
        body: JSON.stringify({
          listing_id: selectedListing.id,
          offer_price: offerPrice.trim() ? Number(offerPrice) : null,
          message: enquiryMessage.trim(),
        }),
      });
      const data = await response.json();
      if (!response.ok) throw new Error(getError(data, "Unable to send enquiry."));

      setNotice(`Enquiry #${data.id} sent to ${selectedListing.farmer}.`);
      setSelectedListing(null);
      setEnquiryMessage("");
      setOfferPrice("");
      setActiveView("enquiries");
      await loadData();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to send enquiry.");
    } finally {
      setSubmitting(false);
    }
  }

  async function updateEnquiry(enquiryId: number, status: "Accepted" | "Rejected" | "Completed") {
    try {
      setSubmitting(true);
      setError("");
      const response = await authFetch(
        `/api/marketplace/enquiries/${enquiryId}?status=${status}`,
        { method: "PATCH" }
      );
      const data = await response.json();
      if (!response.ok) throw new Error(getError(data, "Unable to update enquiry."));
      setNotice(`Enquiry #${enquiryId} marked ${status.toLowerCase()}.`);
      await loadData();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to update enquiry.");
    } finally {
      setSubmitting(false);
    }
  }

  async function startPayment(order: CropOrder) {
    try {
      setSubmitting(true);
      setError("");
      setNotice("");

      const scriptLoaded = await new Promise<boolean>((resolve) => {
        if (window.Razorpay) return resolve(true);
        const script = document.createElement("script");
        script.src = "https://checkout.razorpay.com/v1/checkout.js";
        script.onload = () => resolve(true);
        script.onerror = () => resolve(false);
        document.body.appendChild(script);
      });
      if (!scriptLoaded || !window.Razorpay) {
        throw new Error("Unable to load Razorpay Checkout. Check your internet connection.");
      }

      const createResponse = await authFetch(`/api/payments/create-order/${order.id}`, {
        method: "POST",
      });
      const paymentOrder = await createResponse.json();
      if (!createResponse.ok) throw new Error(getError(paymentOrder, "Unable to start payment."));

      const checkout = new window.Razorpay({
        key: paymentOrder.razorpay_key_id,
        amount: paymentOrder.amount,
        currency: paymentOrder.currency,
        name: "Smart Agriculture Marketplace",
        description: `Payment for ${order.crop} · Order #${order.id}`,
        order_id: paymentOrder.razorpay_order_id,
        handler: async (response: any) => {
          try {
            const verifyResponse = await authFetch("/api/payments/verify", {
              method: "POST",
              body: JSON.stringify({
                order_id: order.id,
                razorpay_order_id: response.razorpay_order_id,
                razorpay_payment_id: response.razorpay_payment_id,
                razorpay_signature: response.razorpay_signature,
              }),
            });
            const verifyData = await verifyResponse.json();
            if (!verifyResponse.ok) throw new Error(getError(verifyData, "Payment verification failed."));
            setNotice(verifyData.message || `Payment status: ${verifyData.status}`);
            setPaymentStatuses((current) => ({ ...current, [order.id]: verifyData.status }));
            await loadData();
          } catch (err) {
            setError(err instanceof Error ? err.message : "Payment verification failed.");
          }
        },
        modal: {
          ondismiss: () => setNotice("Payment window closed. You can retry payment from this order."),
        },
        theme: { color: "#176b45" },
      });
      checkout.on("payment.failed", (response: any) => {
        setError(response?.error?.description || "Payment failed. Please try again.");
      });
      checkout.open();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to start payment.");
    } finally {
      setSubmitting(false);
    }
  }

  async function updateOrderStatus(orderId: number, status: "Processing" | "Ready for Delivery" | "Delivered" | "Cancelled") {
    try {
      setSubmitting(true);
      setError("");
      const response = await authFetch(
        `/api/orders/${orderId}/status?status=${encodeURIComponent(status)}`,
        { method: "PATCH" }
      );
      const data = await response.json();
      if (!response.ok) throw new Error(getError(data, "Unable to update order status."));
      setNotice(`Order #${orderId} updated to ${status}.`);
      await loadData();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to update order.");
    } finally {
      setSubmitting(false);
    }
  }

  function closeEnquiry() {
    setSelectedListing(null);
    setEnquiryMessage("");
    setOfferPrice("");
  }

  if (user?.role !== "farmer") return null;

  return (
    <section className="farmer-marketplace farmer-marketplace-polished" id="sell-crops">
      <style>{`
        .farmer-marketplace-polished .farmer-modal-overlay {
          position: fixed; inset: 0; z-index: 9999; display: grid; place-items: center;
          padding: 22px; background: rgba(8, 28, 19, .62); backdrop-filter: blur(7px);
          overflow-y: auto;
        }
        .farmer-marketplace-polished .farmer-modal {
          position: relative; width: min(680px, 100%); max-height: min(90vh, 900px);
          overflow-y: auto; box-sizing: border-box; padding: 34px;
          border: 1px solid rgba(25, 110, 68, .12); border-radius: 24px;
          background: linear-gradient(180deg, #ffffff 0%, #f7fcf8 100%);
          box-shadow: 0 24px 80px rgba(0, 35, 20, .28); color: #183b2b;
        }
        .farmer-marketplace-polished .farmer-modal h2 {
          margin: 0 42px 8px 0; color: #145b39; font-size: clamp(23px, 3vw, 29px);
          line-height: 1.2; font-weight: 800;
        }
        .farmer-marketplace-polished .farmer-modal-intro {
          margin: 0 0 24px; color: #718278; font-size: 14px; line-height: 1.5;
        }
        .farmer-marketplace-polished .farmer-modal-close {
          position: absolute; top: 18px; right: 18px; width: 38px; height: 38px;
          display: grid; place-items: center; border: 0; border-radius: 12px;
          background: #eaf5ed; color: #245d40; font-size: 25px; cursor: pointer;
          transition: .2s ease;
        }
        .farmer-marketplace-polished .farmer-modal-close:hover { background: #d9efdf; transform: rotate(90deg); }
        .farmer-marketplace-polished .farmer-modal form {
          display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 17px 16px;
          align-items: start; margin: 0;
        }
        .farmer-marketplace-polished .farmer-form-field {
          display: flex; flex-direction: column; gap: 8px; min-width: 0;
        }
        .farmer-marketplace-polished .farmer-form-field.full { grid-column: 1 / -1; }
        .farmer-marketplace-polished .farmer-form-field label {
          display: block; color: #294b39; font-size: 13px; font-weight: 750;
          letter-spacing: .01em;
        }
        .farmer-marketplace-polished .farmer-modal input,
        .farmer-marketplace-polished .farmer-modal select,
        .farmer-marketplace-polished .farmer-modal textarea {
          display: block; width: 100%; min-width: 0; box-sizing: border-box;
          padding: 12px 14px; border: 1px solid #d8e7dc; border-radius: 11px;
          outline: none; background: #fff; color: #203c2d; font: inherit; font-size: 14px;
          transition: border-color .18s, box-shadow .18s, background .18s;
        }
        .farmer-marketplace-polished .farmer-modal input,
        .farmer-marketplace-polished .farmer-modal select { min-height: 46px; }
        .farmer-marketplace-polished .farmer-modal textarea { min-height: 104px; resize: vertical; }
        .farmer-marketplace-polished .farmer-modal input:focus,
        .farmer-marketplace-polished .farmer-modal select:focus,
        .farmer-marketplace-polished .farmer-modal textarea:focus {
          border-color: #268653; background: #fff; box-shadow: 0 0 0 4px rgba(38, 134, 83, .12);
        }
        .farmer-marketplace-polished .farmer-modal input::placeholder,
        .farmer-marketplace-polished .farmer-modal textarea::placeholder { color: #a0afa5; }
        .farmer-marketplace-polished .farmer-modal .farmer-submit-btn {
          grid-column: 1 / -1; width: 100%; min-height: 49px; margin-top: 4px;
          border: 0; border-radius: 12px; background: linear-gradient(135deg, #176b43, #258b55);
          color: white; font-size: 15px; font-weight: 800; cursor: pointer;
          box-shadow: 0 8px 18px rgba(23, 107, 67, .2); transition: transform .18s, box-shadow .18s;
        }
        .farmer-marketplace-polished .farmer-modal .farmer-submit-btn:hover:not(:disabled) {
          transform: translateY(-1px); box-shadow: 0 12px 24px rgba(23, 107, 67, .26);
        }
        .farmer-marketplace-polished .farmer-modal .farmer-submit-btn:disabled { opacity: .6; cursor: wait; }
        .farmer-marketplace-polished .farmer-modal-note {
          margin: 16px 0 0; color: #7b8d81; font-size: 12px; text-align: center;
        }
        .farmer-marketplace-polished .farmer-selected-crop {
          display: flex; gap: 15px; align-items: center; margin: 18px 0 22px;
          padding: 16px; border: 1px solid #dceee1; border-radius: 16px; background: #f0faf3;
        }
        .farmer-marketplace-polished .farmer-selected-crop > span { font-size: 36px; }
        .farmer-marketplace-polished .farmer-selected-crop h3 { margin: 0 0 5px; color: #175d39; }
        .farmer-marketplace-polished .farmer-selected-crop p { margin: 3px 0; color: #63786a; font-size: 13px; }
        @media (max-width: 600px) {
          .farmer-marketplace-polished .farmer-modal { padding: 26px 19px; border-radius: 18px; }
          .farmer-marketplace-polished .farmer-modal form { grid-template-columns: 1fr; gap: 14px; }
          .farmer-marketplace-polished .farmer-form-field.full,
          .farmer-marketplace-polished .farmer-modal .farmer-submit-btn { grid-column: 1; }
        }
          /* Premium Razorpay Payment Highlight */
.farmer-marketplace-polished .payment-highlight {
  margin: 18px 0;
  padding: 18px;
  border: 1px solid #b8e8ca;
  border-radius: 18px;
  background: linear-gradient(135deg, #effff4, #dcf8e7);
  box-shadow: 0 8px 25px rgba(22, 163, 74, 0.10);
}

.farmer-marketplace-polished .payment-secure-label {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  padding: 6px 12px;
  border-radius: 30px;
  background: #d0f5dc;
  color: #087443;
  font-size: 12px;
  font-weight: 800;
  letter-spacing: .5px;
}

.farmer-marketplace-polished .payment-icon {
  display: inline-block;
  font-size: 23px;
  animation: paymentFloat 2s ease-in-out infinite;
}

.farmer-marketplace-polished .payment-action-btn {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 12px;
  width: 100%;
  margin-top: 14px;
  padding: 16px 20px;
  border: none;
  border-radius: 13px;
  background: linear-gradient(120deg, #087443, #16a765);
  color: white;
  font-size: 16px;
  font-weight: 800;
  cursor: pointer;
  box-shadow: 0 7px 20px rgba(8, 116, 67, .25);
  transition: .25s ease;
}

.farmer-marketplace-polished .payment-action-btn:hover:not(:disabled) {
  transform: translateY(-3px);
  box-shadow: 0 12px 28px rgba(8, 116, 67, .35);
}

.farmer-marketplace-polished .payment-action-btn:disabled {
  opacity: .65;
  cursor: wait;
}

.farmer-marketplace-polished .payment-help-text {
  margin: 10px 0 0;
  color: #527461;
  font-size: 12px;
  text-align: center;
}

@keyframes paymentFloat {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-5px); }
}

        /* Structured content panels for all four marketplace tabs */
        .farmer-marketplace-polished .farmer-market-tabs {
          display: grid !important;
          grid-template-columns: repeat(4, minmax(0, 1fr));
          gap: 12px !important;
          margin: 24px 0 28px !important;
        }
        .farmer-marketplace-polished .farmer-market-tabs button {
          min-height: 52px;
          padding: 12px 14px;
          border: 1px solid #d6e8dc;
          border-radius: 14px;
          background: linear-gradient(145deg, #fff, #f3faf5);
          color: #24563b;
          font-weight: 800;
          cursor: pointer;
          box-shadow: 0 5px 14px rgba(18, 75, 45, .06);
          transition: transform .2s ease, box-shadow .2s ease, background .2s ease;
        }
        .farmer-marketplace-polished .farmer-market-tabs button:hover {
          transform: translateY(-2px);
          box-shadow: 0 9px 20px rgba(18, 75, 45, .12);
        }
        .farmer-marketplace-polished .farmer-market-tabs button.active {
          background: linear-gradient(120deg, #145d3b, #258b55);
          color: #fff;
          border-color: #176b43;
        }
        .farmer-marketplace-polished .market-section {
          margin: 24px 0;
          padding: 22px;
          border: 1px solid #deebe2;
          border-radius: 20px;
          background: rgba(255,255,255,.78);
          box-shadow: 0 8px 24px rgba(19, 72, 43, .055);
        }
        .farmer-marketplace-polished .market-section-heading {
          display: flex;
          align-items: center;
          justify-content: space-between;
          gap: 12px;
          margin: 0 0 18px;
          padding-bottom: 13px;
          border-bottom: 1px solid #e4eee7;
          text-align: left;
        }
        .farmer-marketplace-polished .market-section-heading h3 {
          margin: 0;
          color: #174d34;
          font-size: 20px;
        }
        .farmer-marketplace-polished .market-section-heading p {
          margin: 5px 0 0;
          color: #718477;
          font-size: 13px;
        }
        .farmer-marketplace-polished .market-card-grid {
          display: grid;
          grid-template-columns: repeat(auto-fit, minmax(min(100%, 330px), 1fr));
          gap: 16px;
          align-items: stretch;
        }
        .farmer-marketplace-polished .market-spotlight {
          width: 100%;
          min-width: 0;
          min-height: 100%;
          box-sizing: border-box;
          padding: 0;
          border-radius: 17px;
          background-color: rgba(255,255,255,.88);
          box-shadow: 0 6px 20px rgba(20, 70, 43, .07);
        }
        .farmer-marketplace-polished .market-data-card {
          display: flex;
          flex-direction: column;
          gap: 8px;
          height: 100%;
          min-width: 0;
          box-sizing: border-box;
          padding: 19px;
          border: 1px solid #e0ece4;
          border-radius: 15px;
          background: linear-gradient(150deg, #fff, #f8fcf9);
          color: #294a38;
          text-align: left;
        }
        .farmer-marketplace-polished .market-card-top {
          display: flex;
          align-items: flex-start;
          justify-content: space-between;
          gap: 12px;
          margin-bottom: 4px;
        }
        .farmer-marketplace-polished .market-card-top strong {
          color: #174d34;
          font-size: 17px;
        }
        .farmer-marketplace-polished .market-card-top span {
          flex: 0 0 auto;
          padding: 5px 10px;
          border-radius: 20px;
          background: #e9f6ed;
          color: #176b43;
          font-size: 11px;
          font-weight: 800;
        }
        .farmer-marketplace-polished .market-data-card p {
          margin: 0;
          overflow-wrap: anywhere;
          color: #536b5c;
          font-size: 14px;
          line-height: 1.5;
        }
        .farmer-marketplace-polished .market-data-card .market-card-value {
          margin-top: 4px;
          color: #174d34;
          font-size: 18px;
          font-weight: 850;
        }
        .farmer-marketplace-polished .market-card-actions {
          display: flex;
          flex-wrap: wrap;
          gap: 9px;
          margin-top: auto;
          padding-top: 13px;
        }
        .farmer-marketplace-polished .market-action-btn {
          display: inline-flex;
          align-items: center;
          justify-content: center;
          gap: 7px;
          min-height: 39px;
          padding: 9px 14px;
          border: 1px solid #cfe4d6;
          border-radius: 10px;
          background: #eff8f2;
          color: #176b43;
          font-size: 13px;
          font-weight: 800;
          cursor: pointer;
          transition: transform .18s ease, box-shadow .18s ease, background .18s ease;
        }
        .farmer-marketplace-polished .market-action-btn:hover:not(:disabled) {
          transform: translateY(-2px);
          box-shadow: 0 6px 14px rgba(20, 90, 52, .12);
        }
        .farmer-marketplace-polished .market-action-btn.accept {
          border-color: #b8e3c6;
          background: #e6f8ec;
          color: #11713e;
        }
        .farmer-marketplace-polished .market-action-btn.reject,
        .farmer-marketplace-polished .market-action-btn.cancel {
          border-color: #f0cccc;
          background: #fff2f2;
          color: #a33333;
        }
        .farmer-marketplace-polished .market-action-btn.complete {
          border-color: #c9dafa;
          background: #eef4ff;
          color: #285a9d;
        }
        .farmer-marketplace-polished .market-action-btn:disabled {
          opacity: .55;
          cursor: wait;
        }
        .farmer-marketplace-polished .market-order-layout {
          display: grid;
          grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
          gap: 20px;
          align-items: start;
        }
        .farmer-marketplace-polished .market-order-column {
          min-width: 0;
          padding: 18px;
          border: 1px solid #dfebe3;
          border-radius: 18px;
          background: rgba(248,252,249,.88);
        }
        .farmer-marketplace-polished .market-order-column > h3 {
          margin: 0 0 15px;
          padding-bottom: 12px;
          border-bottom: 1px solid #e0ebe4;
          color: #174d34;
          font-size: 18px;
          text-align: left;
        }
        .farmer-marketplace-polished .market-payment-box {
          margin-top: 14px;
          padding: 15px;
          border: 1px solid #c9e4f5;
          border-radius: 14px;
          background: linear-gradient(145deg, #f1f8ff, #e8f4ff);
        }
        .farmer-marketplace-polished .market-payment-box h4 {
          margin: 0 0 5px;
          color: #174b75;
          font-size: 14px;
        }
        .farmer-marketplace-polished .market-payment-box p {
          margin: 0 0 10px;
          color: #5a7186;
          font-size: 12px;
        }
        .farmer-marketplace-polished .market-pay-btn {
          display: flex;
          width: 100%;
          min-height: 50px;
          align-items: center;
          justify-content: center;
          gap: 10px;
          padding: 12px 16px;
          border: 1px solid #0b3155;
          border-radius: 11px;
          background: linear-gradient(110deg, #071d35, #105b91);
          color: #fff !important;
          font-size: 15px;
          font-weight: 850;
          cursor: pointer;
          box-shadow: 0 7px 17px rgba(4, 28, 53, .2);
          transition: transform .2s ease, box-shadow .2s ease;
        }
        .farmer-marketplace-polished .market-pay-btn:hover:not(:disabled) {
          transform: translateY(-2px);
          box-shadow: 0 11px 23px rgba(4, 28, 53, .3);
        }
        .farmer-marketplace-polished .market-pay-btn:disabled {
          opacity: .55;
          cursor: wait;
        }
        .farmer-marketplace-polished .market-empty-state {
          padding: 25px 16px;
          border: 1px dashed #cddfd2;
          border-radius: 14px;
          background: #fbfefc;
          color: #718477;
          text-align: center;
        }
        @media (max-width: 850px) {
          .farmer-marketplace-polished .market-order-layout { grid-template-columns: 1fr; }
        }
        @media (max-width: 650px) {
          .farmer-marketplace-polished .farmer-market-tabs { grid-template-columns: repeat(2, minmax(0,1fr)); }
          .farmer-marketplace-polished .market-section { padding: 14px; }
          .farmer-marketplace-polished .market-section-heading { align-items: flex-start; flex-direction: column; }
        }

      `}</style>
      <div className="farmer-market-heading">
        <div>
          <span className="market-tag">DIRECT FARMER TO BUYER</span>
          <h2>🛒 Agricultural Marketplace</h2>
          <p>Sell your harvest directly to buyers and discover fresh agricultural products.</p>
        </div>
        <span className="market-heading-icon">🌾</span>
      </div>

      <div className="farmer-market-banner">
        <div>
          <h3>Your Harvest. Your Price. Your Buyer.</h3>
          <p>Connect directly with buyers, reduce unnecessary intermediaries and negotiate your selling price.</p>
          <button onClick={() => { setError(""); setShowListingForm(true); }}>+ List Your Crops</button>
        </div>
        <span>👨‍🌾</span>
      </div>

      <div className="farmer-market-stats">
        <div className="farmer-market-stat">
          <span>📦</span><h3>{listings.length}</h3><p>Available Crop Listings</p>
        </div>
        <div className="farmer-market-stat">
          <span>🌱</span><h3>{new Set(listings.map((item) => item.crop)).size}</h3><p>Crop Categories</p>
        </div>
        <div className="farmer-market-stat">
          <span>📨</span><h3>{receivedEnquiries.filter((item) => item.status === "Pending").length}</h3><p>Pending Enquiries</p>
        </div>
      </div>

      <div className="farmer-market-search">
        <h3>🔍 Find Agricultural Products</h3>
        <div className="farmer-market-search-grid">
          <input
            type="text"
            placeholder="Search crop or farmer..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
          <input
            type="text"
            placeholder="Enter location..."
            value={location}
            onChange={(e) => setLocation(e.target.value)}
          />
          <select value={sort} onChange={(e) => setSort(e.target.value)}>
            <option value="default">Sort By</option>
            <option value="low">Price: Low to High</option>
            <option value="high">Price: High to Low</option>
            <option value="quantity">Highest Quantity</option>
          </select>
        </div>
      </div>

      <div className="farmer-market-tabs">
        <button type="button" className={activeView === "browse" ? "active" : ""} aria-pressed={activeView === "browse"} onClick={() => setActiveView("browse")}>🌿 Browse Crops <span>({listings.length})</span></button>
        <button type="button" className={activeView === "mine" ? "active" : ""} aria-pressed={activeView === "mine"} onClick={() => setActiveView("mine")}>📦 My Listings <span>({myListings.length})</span></button>
        <button type="button" className={activeView === "enquiries" ? "active" : ""} aria-pressed={activeView === "enquiries"} onClick={() => setActiveView("enquiries")}>💬 Enquiries <span>({sentEnquiries.length + receivedEnquiries.length})</span></button>
        <button type="button" className={activeView === "orders" ? "active" : ""} aria-pressed={activeView === "orders"} onClick={() => setActiveView("orders")}>🛍️ Orders <span>({buyerOrders.length + farmerOrders.length})</span></button>
      </div>

      {notice && <div className="farmer-market-notice" role="status">{notice}</div>}
      {error && <div className="farmer-market-error" role="alert">{error}</div>}

      {loading ? (
        <div className="market-empty-state"><h3>Loading marketplace…</h3></div>
      ) : activeView === "browse" || activeView === "mine" ? (
        <section className="market-section">
          <div className="market-section-heading">
            <div>
              <h3>{activeView === "browse" ? "🌱 Fresh Crops Available" : "📦 My Crop Listings"}</h3>
              <p>{(activeView === "browse" ? filteredListings : myListings).length} listings found</p>
            </div>
            <button className="market-action-btn accept" onClick={() => { setError(""); setShowListingForm(true); }}>+ Add Listing</button>
          </div>
          <div className="crop-listing-grid">
            {(activeView === "browse" ? filteredListings : myListings).map((item) => (
              <GlowCard key={item.id} customSize className="market-spotlight" glowColor="green">
                <article className="crop-listing-card market-data-card">
                  <div className="crop-listing-top">
                    <span className="crop-listing-icon">{item.icon}</span>
                    <span className="crop-quality">{item.quality}</span>
                  </div>
                  <h3>{item.crop}</h3>
                  <p className="crop-listing-description">{item.description || "Fresh agricultural produce."}</p>
                  <div className="crop-listing-details">
                    <span>👨‍🌾 {item.farmer}</span>
                    <span>📍 {item.location}</span>
                    <span>📦 {item.quantity.toLocaleString("en-IN")} kg</span>
                    <span>📅 {item.harvestDate}</span>
                  </div>
                  <div className="crop-listing-price">₹{item.price.toLocaleString("en-IN")}<span> / quintal</span></div>
                  {activeView === "browse" && item.farmer_id !== user.id ? (
                    <button className="market-action-btn accept" onClick={() => { setSelectedListing(item); setError(""); }}>Contact Farmer →</button>
                  ) : (
                    <span className="crop-quality">Your listing · {item.status}</span>
                  )}
                </article>
              </GlowCard>
            ))}
          </div>
          {(activeView === "browse" ? filteredListings : myListings).length === 0 && (
            <div className="market-empty-state">
              <h3>🔍 No crops found</h3>
              <p>{activeView === "mine" ? "You have not published any crop listings yet." : "Try another crop name or location."}</p>
            </div>
          )}
        </section>
      ) : activeView === "enquiries" ? (
        <div className="market-order-layout">
          <section className="market-section">
            <div className="market-section-heading">
              <div><h3>📨 Enquiries I Sent</h3><p>Offers and messages sent to farmers</p></div>
              <span>{sentEnquiries.length} sent</span>
            </div>
            {sentEnquiries.length === 0 ? (
              <div className="market-empty-state">You have not sent any enquiries yet.</div>
            ) : (
              <div className="market-card-grid">
                {sentEnquiries.map((item) => (
                  <GlowCard key={`sent-${item.id}`} customSize className="market-spotlight" glowColor="blue">
                    <article className="market-data-card">
                      <div className="market-card-top"><strong>#{item.id} · {item.crop}</strong><span>{item.status}</span></div>
                      <p><b>To:</b> {item.farmer}</p>
                      <p><b>Message:</b> {item.message}</p>
                      {item.offer_price != null && <p className="market-card-value">Offer: ₹{item.offer_price.toLocaleString("en-IN")} / quintal</p>}
                      {item.created_at && <p>Sent: {new Date(item.created_at).toLocaleString("en-IN")}</p>}
                    </article>
                  </GlowCard>
                ))}
              </div>
            )}
          </section>

          <section className="market-section">
            <div className="market-section-heading">
              <div><h3>📥 Enquiries for My Crops</h3><p>Review buyer offers and respond</p></div>
              <span>{receivedEnquiries.filter((item) => item.status === "Pending").length} pending</span>
            </div>
            {receivedEnquiries.length === 0 ? (
              <div className="market-empty-state">No one has enquired about your crops yet.</div>
            ) : (
              <div className="market-card-grid">
                {receivedEnquiries.map((item) => (
                  <GlowCard key={`received-${item.id}`} customSize className="market-spotlight" glowColor="green">
                    <article className="market-data-card">
                      <div className="market-card-top"><strong>#{item.id} · {item.crop}</strong><span>{item.status}</span></div>
                      <p><b>From:</b> {item.buyer}</p>
                      <p><b>Message:</b> {item.message}</p>
                      {item.offer_price != null && <p className="market-card-value">Offer: ₹{item.offer_price.toLocaleString("en-IN")} / quintal</p>}
                      {item.created_at && <p>Received: {new Date(item.created_at).toLocaleString("en-IN")}</p>}
                      <div className="market-card-actions">
                        {item.status === "Pending" && <>
                          <button className="market-action-btn accept" disabled={submitting} onClick={() => void updateEnquiry(item.id, "Accepted")}>✓ Accept</button>
                          <button className="market-action-btn reject" disabled={submitting} onClick={() => void updateEnquiry(item.id, "Rejected")}>✕ Reject</button>
                        </>}
                        {item.status === "Accepted" && (
                          <button className="market-action-btn complete" disabled={submitting} onClick={() => void updateEnquiry(item.id, "Completed")}>✓ Mark Completed</button>
                        )}
                      </div>
                    </article>
                  </GlowCard>
                ))}
              </div>
            )}
          </section>
        </div>
      ) : (
        <section className="market-section">
          <div className="market-section-heading">
            <div><h3>🛍️ Order Management</h3><p>Track purchases, incoming orders and payments separately</p></div>
            <span>{buyerOrders.length + farmerOrders.length} orders</span>
          </div>
          <div className="market-order-layout">
            <section className="market-order-column">
              <h3>🛒 Orders I Placed <small>({buyerOrders.length})</small></h3>
              {buyerOrders.length === 0 ? (
                <div className="market-empty-state">You have not placed any orders yet. Orders appear here after a farmer accepts your enquiry.</div>
              ) : (
                <div className="market-card-grid">
                  {buyerOrders.map((order) => (
                    <GlowCard key={`buyer-order-${order.id}`} customSize className="market-spotlight" glowColor="blue">
                      <article className="market-data-card">
                        <div className="market-card-top"><strong>Order #{order.id} · {order.crop}</strong><span>{order.status}</span></div>
                        <p><b>Seller:</b> {order.farmer}</p>
                        <p><b>Quantity:</b> {order.quantity_kg.toLocaleString("en-IN")} kg</p>
                        <p><b>Agreed price:</b> ₹{order.price_per_quintal.toLocaleString("en-IN")} / quintal</p>
                        <p className="market-card-value">Total value: ₹{order.total_amount.toLocaleString("en-IN")}</p>
                        <p><b>Order status:</b> {order.status}</p>
                        <p><b>Payment status:</b> {paymentStatuses[order.id] || "Loading…"}</p>
                        {paymentStatuses[order.id] !== "Paid" && order.status !== "Cancelled" && order.status !== "Delivered" && (
                          <div className="market-payment-box">
                            <h4>💳 Payment</h4>
                            <p>Complete your payment securely through Razorpay.</p>
                            <button className="market-pay-btn" disabled={submitting} onClick={() => void startPayment(order)}>
                              <span aria-hidden="true">▣</span>
                              {submitting ? "Connecting to Razorpay…" : `Pay ₹${order.total_amount.toLocaleString("en-IN")}`}
                              <span aria-hidden="true">→</span>
                            </button>
                          </div>
                        )}
                        {paymentStatuses[order.id] === "Paid" && (
                          <div className="market-payment-box"><h4>✓ Payment completed</h4><p>Your payment has been verified.</p></div>
                        )}
                        {order.created_at && <small>Placed: {new Date(order.created_at).toLocaleString("en-IN")}</small>}
                      </article>
                    </GlowCard>
                  ))}
                </div>
              )}
            </section>

            <section className="market-order-column">
              <h3>📦 Orders for My Crops <small>({farmerOrders.length})</small></h3>
              {farmerOrders.length === 0 ? (
                <div className="market-empty-state">You have no incoming orders yet.</div>
              ) : (
                <div className="market-card-grid">
                  {farmerOrders.map((order) => (
                    <GlowCard key={`farmer-order-${order.id}`} customSize className="market-spotlight" glowColor="green">
                      <article className="market-data-card">
                        <div className="market-card-top"><strong>Order #{order.id} · {order.crop}</strong><span>{order.status}</span></div>
                        <p><b>Buyer:</b> {order.buyer}</p>
                        <p><b>Quantity:</b> {order.quantity_kg.toLocaleString("en-IN")} kg</p>
                        <p><b>Agreed price:</b> ₹{order.price_per_quintal.toLocaleString("en-IN")} / quintal</p>
                        <p className="market-card-value">Total value: ₹{order.total_amount.toLocaleString("en-IN")}</p>
                        <p><b>Order status:</b> {order.status}</p>
                        <p><b>Payment status:</b> {paymentStatuses[order.id] || "Loading…"}</p>
                        <div className="market-card-actions">
                          {order.status === "Confirmed" && (
                            <button className="market-action-btn accept" disabled={submitting} onClick={() => void updateOrderStatus(order.id, "Processing")}>Start Processing</button>
                          )}
                          {order.status === "Processing" && (
                            <button className="market-action-btn complete" disabled={submitting} onClick={() => void updateOrderStatus(order.id, "Ready for Delivery")}>Ready for Delivery</button>
                          )}
                          {order.status === "Ready for Delivery" && (
                            <button className="market-action-btn complete" disabled={submitting} onClick={() => void updateOrderStatus(order.id, "Delivered")}>Mark Delivered</button>
                          )}
                        </div>
                        {order.created_at && <small>Placed: {new Date(order.created_at).toLocaleString("en-IN")}</small>}
                      </article>
                    </GlowCard>
                  ))}
                </div>
              )}
            </section>
          </div>
        </section>
      )}

      <p className="farmer-market-disclaimer">
        Listings, enquiries and order statuses are saved to your account. Payments are processed through Razorpay. Live delivery tracking is not included.
      </p>

      {showListingForm && (
        <div className="farmer-modal-overlay">
          <div className="farmer-modal">
            <button className="farmer-modal-close" onClick={() => setShowListingForm(false)}>×</button>
            <h2>🌱 List Your Crops</h2>
            <p className="farmer-modal-intro">Share the details of your harvest so buyers can discover and contact you.</p>
            <form onSubmit={handleAddListing}>
              <div className="farmer-form-field">
                <label htmlFor="new-crop">Crop name</label>
                <select id="new-crop" required value={newCrop} onChange={(e) => setNewCrop(e.target.value)}>
                  <option value="">Choose a crop</option>
                  {cropOptions.map((item) => <option key={item}>{item}</option>)}
                </select>
              </div>

              <div className="farmer-form-field">
                <label htmlFor="new-location">Farm / pickup location</label>
                <input id="new-location" required placeholder="e.g. Bengaluru, Karnataka" value={newLocation} onChange={(e) => setNewLocation(e.target.value)} />
              </div>

              <div className="farmer-form-field">
                <label htmlFor="new-quantity">Available quantity (kg)</label>
                <input id="new-quantity" type="number" min="1" step="0.1" required placeholder="e.g. 500" value={newQuantity} onChange={(e) => setNewQuantity(e.target.value)} />
              </div>

              <div className="farmer-form-field">
                <label htmlFor="new-price">Expected price (₹ / quintal)</label>
                <input id="new-price" type="number" min="1" required placeholder="e.g. 2500" value={newPrice} onChange={(e) => setNewPrice(e.target.value)} />
              </div>

              <div className="farmer-form-field">
                <label htmlFor="new-quality">Crop quality</label>
                <select id="new-quality" value={newQuality} onChange={(e) => setNewQuality(e.target.value)}>
                  <option>Premium</option><option>Grade A</option><option>Standard</option>
                </select>
              </div>

              <div className="farmer-form-field">
                <label htmlFor="new-harvest-date">Harvest date</label>
                <input id="new-harvest-date" type="date" min={localDate()} required value={newHarvestDate} onChange={(e) => setNewHarvestDate(e.target.value)} />
              </div>

              <div className="farmer-form-field full">
                <label htmlFor="new-description">Description (optional)</label>
                <textarea id="new-description" placeholder="Tell buyers about freshness, variety, packing, or other crop details..." value={newDescription} onChange={(e) => setNewDescription(e.target.value)} />
              </div>

              <button type="submit" className="farmer-submit-btn" disabled={submitting}>
                {submitting ? "Publishing…" : "Publish crop listing →"}
              </button>
            </form>
            <p className="farmer-modal-note">Your listing is saved to your farmer account.</p>
          </div>
        </div>
      )}

      {selectedListing && (
        <div className="farmer-modal-overlay">
          <div className="farmer-modal">
            <button className="farmer-modal-close" onClick={closeEnquiry}>×</button>
            <h2>🤝 Contact Farmer</h2>
            <div className="farmer-selected-crop">
              <span>{selectedListing.icon}</span>
              <div>
                <h3>{selectedListing.crop}</h3>
                <p>Farmer: {selectedListing.farmer}</p>
                <p>Asking price: ₹{selectedListing.price.toLocaleString("en-IN")}/quintal</p>
                <p>Available quantity: {selectedListing.quantity.toLocaleString("en-IN")} kg</p>
              </div>
            </div>
            <p className="farmer-modal-intro">Send the farmer a clear offer and message to start the conversation.</p>
            <form onSubmit={handleEnquiry}>
              <div className="farmer-form-field full">
                <label htmlFor="offer-price">Your offer price (₹ / quintal) · optional</label>
                <input id="offer-price" type="number" min="1" placeholder="Enter your offer" value={offerPrice} onChange={(e) => setOfferPrice(e.target.value)} />
              </div>
              <div className="farmer-form-field full">
                <label htmlFor="enquiry-message">Message to farmer</label>
                <textarea id="enquiry-message" required placeholder="Hi, I am interested in this crop. Please share availability and pickup details..." value={enquiryMessage} onChange={(e) => setEnquiryMessage(e.target.value)} />
              </div>
              <button type="submit" className="farmer-submit-btn" disabled={submitting}>
                {submitting ? "Sending…" : "Send enquiry →"}
              </button>
            </form>
            <p className="farmer-modal-note">The farmer will see your enquiry in their account.</p>
          </div>
        </div>
      )}
    </section>
  );
}
