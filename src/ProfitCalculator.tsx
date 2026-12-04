import { useMemo, useState } from "react";
import jsPDF from "jspdf";
import autoTable from "jspdf-autotable";

type CostKey =
  | "seeds"
  | "fertilizer"
  | "pesticides"
  | "labour"
  | "irrigation"
  | "machinery"
  | "other";

const initialCosts: Record<CostKey, number> = {
  seeds: 1500,
  fertilizer: 3000,
  pesticides: 1200,
  labour: 5000,
  irrigation: 1500,
  machinery: 2000,
  other: 500,
};

const costLabels: { key: CostKey; label: string }[] = [
  { key: "seeds", label: "Seeds" },
  { key: "fertilizer", label: "Fertilizers" },
  { key: "pesticides", label: "Pesticides" },
  { key: "labour", label: "Labour" },
  { key: "irrigation", label: "Irrigation" },
  { key: "machinery", label: "Machinery / Equipment" },
  { key: "other", label: "Other expenses" },
];

const money = (value: number) =>
  new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    maximumFractionDigits: 2,
  }).format(value);

export default function ProfitCalculator() {
  const [crop, setCrop] = useState("Tomato");
  const [area, setArea] = useState(1);
  const [yieldPerAcre, setYieldPerAcre] = useState(8000);
  const [pricePerQuintal, setPricePerQuintal] = useState(2500);
  const [costs, setCosts] = useState<Record<CostKey, number>>(initialCosts);

  const totals = useMemo(() => {
    const totalYieldKg = Math.max(0, area) * Math.max(0, yieldPerAcre);

    const revenue =
      (totalYieldKg / 100) * Math.max(0, pricePerQuintal);

    const totalCost = Object.values(costs).reduce(
      (sum, amount) => sum + Math.max(0, Number(amount) || 0),
      0
    );

    return {
      totalYieldKg,
      revenue,
      totalCost,
      profit: revenue - totalCost,
      margin:
        revenue > 0
          ? ((revenue - totalCost) / revenue) * 100
          : 0,
    };
  }, [area, yieldPerAcre, pricePerQuintal, costs]);

  const updateCost = (key: CostKey, value: number) => {
    setCosts((current) => ({
      ...current,
      [key]: Math.max(0, value),
    }));
  };

  // PDF REPORT GENERATION
  const downloadPDF = () => {
    const doc = new jsPDF();

    const pageWidth = doc.internal.pageSize.getWidth();

    // Header
    doc.setFillColor(20, 92, 57);
    doc.rect(0, 0, pageWidth, 42, "F");

    doc.setTextColor(255, 255, 255);
    doc.setFontSize(21);
    doc.setFont("helvetica", "bold");
    doc.text("SMARTFARM AI", 15, 18);

    doc.setFontSize(13);
    doc.setFont("helvetica", "normal");
    doc.text("Farm Profit & Cultivation Report", 15, 29);

    doc.setFontSize(9);
    doc.text(
      `Generated: ${new Date().toLocaleString("en-IN")}`,
      15,
      36
    );

    // Crop details
    doc.setTextColor(30, 70, 48);
    doc.setFontSize(14);
    doc.setFont("helvetica", "bold");
    doc.text("1. Crop & Production Details", 15, 55);

    autoTable(doc, {
      startY: 61,
      head: [["Parameter", "Value"]],
      body: [
        ["Crop", crop],
        ["Cultivated area", `${area} acres`],
        ["Expected yield per acre", `${yieldPerAcre} kg`],
        ["Expected selling price", `${money(pricePerQuintal)} / quintal`],
        ["Estimated total harvest", `${totals.totalYieldKg.toLocaleString("en-IN")} kg`],
      ],
      theme: "grid",
      headStyles: {
        fillColor: [20, 92, 57],
      },
      styles: {
        fontSize: 10,
        cellPadding: 4,
      },
    });

    // Expense details
    doc.setFontSize(14);
    doc.setFont("helvetica", "bold");
    doc.setTextColor(30, 70, 48);

    doc.text(
      "2. Cultivation Expenses",
      15,
      (doc as any).lastAutoTable.finalY + 14
    );

    autoTable(doc, {
      startY: (doc as any).lastAutoTable.finalY + 20,
      head: [["Expense Category", "Amount"]],
      body: [
        ...costLabels.map(({ key, label }) => [
          label,
          money(costs[key]),
        ]),
        ["Total Cultivation Cost", money(totals.totalCost)],
      ],
      theme: "grid",
      headStyles: {
        fillColor: [20, 92, 57],
      },
      styles: {
        fontSize: 10,
        cellPadding: 4,
      },
      didParseCell: (data: Parameters<NonNullable<Parameters<typeof autoTable>[1]["didParseCell"]>>[0]) => {
        if (
          data.section === "body" &&
          data.row.index === costLabels.length
        ) {
          data.cell.styles.fontStyle = "bold";
          data.cell.styles.fillColor = [225, 245, 231];
        }
      },
    });

    // Financial summary
    const summaryStart =
      (doc as any).lastAutoTable.finalY + 15;

    doc.setFontSize(14);
    doc.setFont("helvetica", "bold");
    doc.setTextColor(30, 70, 48);
    doc.text("3. Financial Summary", 15, summaryStart);

    autoTable(doc, {
      startY: summaryStart + 6,
      head: [["Financial Metric", "Estimated Amount"]],
      body: [
        ["Expected Revenue", money(totals.revenue)],
        ["Total Cultivation Cost", money(totals.totalCost)],
        [
          totals.profit >= 0 ? "Estimated Profit" : "Estimated Loss",
          money(Math.abs(totals.profit)),
        ],
        ["Revenue Margin", `${totals.margin.toFixed(2)}%`],
      ],
      theme: "grid",
      headStyles: {
        fillColor: [20, 92, 57],
      },
      styles: {
        fontSize: 10,
        cellPadding: 4,
      },
      didParseCell: (data: Parameters<NonNullable<Parameters<typeof autoTable>[1]["didParseCell"]>>[0]) => {
        if (data.section === "body" && data.row.index === 2) {
          data.cell.styles.fontStyle = "bold";
          data.cell.styles.textColor =
            totals.profit >= 0 ? [19, 116, 67] : [192, 57, 43];
        }
      },
    });

    // Footer
    const finalY = (doc as any).lastAutoTable.finalY + 15;

    if (finalY > 265) {
      doc.addPage();
    }

    const footerY = finalY > 265 ? 25 : finalY;

    doc.setFontSize(9);
    doc.setFont("helvetica", "italic");
    doc.setTextColor(110, 120, 110);

    doc.text(
      "This report contains estimates based on the values entered by the user.",
      15,
      footerY
    );

    doc.text(
      "Actual farming results may vary depending on weather, market prices and other costs.",
      15,
      footerY + 6
    );

    doc.save(`SmartFarm_${crop}_Profit_Report.pdf`);
  };

  const fieldStyle: React.CSSProperties = {
    width: "100%",
    boxSizing: "border-box",
    padding: "12px 14px",
    border: "1px solid #d6e8dc",
    borderRadius: 10,
    background: "#fbfefc",
    color: "#174b32",
    fontSize: 15,
    outlineColor: "#218653",
  };

  const labelStyle: React.CSSProperties = {
    display: "block",
    marginBottom: 7,
    color: "#426653",
    fontWeight: 650,
    fontSize: 13,
  };

  const panelStyle: React.CSSProperties = {
    background: "#fff",
    border: "1px solid #e0eee5",
    borderRadius: 16,
    padding: 20,
    boxShadow: "0 8px 24px rgba(23,75,50,.05)",
  };

  return (
    <section
      id="profit"
      className="dashboard-section"
      style={{ scrollMarginTop: 28 }}
    >
      <div style={{ marginBottom: 18 }}>
        <span
          style={{
            display: "inline-block",
            padding: "6px 11px",
            borderRadius: 20,
            background: "#e4f6e9",
            color: "#187345",
            fontSize: 12,
            fontWeight: 800,
            letterSpacing: ".04em",
          }}
        >
          🌾 FARM FINANCIAL TOOL
        </span>

        <h2 style={{ margin: "12px 0 6px" }}>
          💰 Farm Profit Calculator
        </h2>

        <p style={{ margin: 0, color: "#71877a" }}>
          Estimate your crop revenue, cultivation expenses and expected profit.
        </p>
      </div>

      <div
        style={{
          display: "grid",
          gridTemplateColumns: "repeat(auto-fit, minmax(280px, 1fr))",
          gap: 18,
          alignItems: "start",
        }}
      >
        {/* CROP DETAILS */}
        <div style={panelStyle}>
          <h3 style={{ marginTop: 0, color: "#174b32" }}>
            Crop & production
          </h3>

          <div style={{ marginBottom: 15 }}>
            <label htmlFor="profit-crop" style={labelStyle}>
              Crop
            </label>

            <select
              id="profit-crop"
              value={crop}
              onChange={(event) => setCrop(event.target.value)}
              style={fieldStyle}
            >
              {[
                "Tomato",
                "Rice",
                "Wheat",
                "Maize",
                "Potato",
                "Onion",
                "Groundnut",
                "Cotton",
                "Other",
              ].map((name) => (
                <option key={name}>{name}</option>
              ))}
            </select>
          </div>

          <div style={{ marginBottom: 15 }}>
            <label htmlFor="profit-area" style={labelStyle}>
              Cultivated area (acres)
            </label>

            <input
              id="profit-area"
              type="number"
              min="0"
              step="0.1"
              value={area}
              onChange={(event) =>
                setArea(Math.max(0, Number(event.target.value) || 0))
              }
              style={fieldStyle}
            />
          </div>

          <div style={{ marginBottom: 15 }}>
            <label htmlFor="profit-yield" style={labelStyle}>
              Expected yield per acre (kg)
            </label>

            <input
              id="profit-yield"
              type="number"
              min="0"
              value={yieldPerAcre}
              onChange={(event) =>
                setYieldPerAcre(Math.max(0, Number(event.target.value) || 0))
              }
              style={fieldStyle}
            />
          </div>

          <div>
            <label htmlFor="profit-price" style={labelStyle}>
              Expected selling price (₹ / quintal)
            </label>

            <input
              id="profit-price"
              type="number"
              min="0"
              value={pricePerQuintal}
              onChange={(event) =>
                setPricePerQuintal(
                  Math.max(0, Number(event.target.value) || 0)
                )
              }
              style={fieldStyle}
            />
          </div>

          <p style={{ marginBottom: 0, color: "#71877a", fontSize: 12 }}>
            1 quintal = 100 kg. Enter your local expected yield and selling price.
          </p>
        </div>

        {/* EXPENSES */}
        <div style={panelStyle}>
          <h3 style={{ marginTop: 0, color: "#174b32" }}>
            Cultivation expenses
          </h3>

          <div
            style={{
              display: "grid",
              gridTemplateColumns: "repeat(auto-fit, minmax(130px, 1fr))",
              gap: 13,
            }}
          >
            {costLabels.map(({ key, label }) => (
              <div key={key}>
                <label htmlFor={`cost-${key}`} style={labelStyle}>
                  {label} (₹)
                </label>

                <input
                  id={`cost-${key}`}
                  type="number"
                  min="0"
                  value={costs[key]}
                  onChange={(event) =>
                    updateCost(key, Number(event.target.value))
                  }
                  style={fieldStyle}
                />
              </div>
            ))}
          </div>
        </div>

        {/* RESULTS */}
        <div
          style={{
            ...panelStyle,
            background: "linear-gradient(145deg, #e8f8ed, #f8fcf8)",
            borderColor: "#cce8d5",
          }}
        >
          <h3 style={{ marginTop: 0, color: "#174b32" }}>
            Estimated results
          </h3>

          <p style={{ color: "#648071", margin: "0 0 5px" }}>
            {crop} · {area} acre(s)
          </p>

          <div style={{ padding: "13px 0", borderBottom: "1px solid #d7eade" }}>
            <small style={{ color: "#648071" }}>Estimated harvest</small>
            <div style={{ fontSize: 22, fontWeight: 800, color: "#174b32" }}>
              {totals.totalYieldKg.toLocaleString("en-IN")} kg
            </div>
          </div>

          <div style={{ padding: "13px 0", borderBottom: "1px solid #d7eade" }}>
            <small style={{ color: "#648071" }}>Expected revenue</small>
            <div style={{ fontSize: 22, fontWeight: 800, color: "#187345" }}>
              {money(totals.revenue)}
            </div>
          </div>

          <div style={{ padding: "13px 0", borderBottom: "1px solid #d7eade" }}>
            <small style={{ color: "#648071" }}>Total cultivation cost</small>
            <div style={{ fontSize: 20, fontWeight: 750, color: "#174b32" }}>
              {money(totals.totalCost)}
            </div>
          </div>

          <div style={{ paddingTop: 16 }}>
            <small style={{ color: "#648071" }}>
              Estimated {totals.profit >= 0 ? "profit" : "loss"}
            </small>

            <div
              style={{
                fontSize: 29,
                lineHeight: 1.2,
                fontWeight: 900,
                color: totals.profit >= 0 ? "#137443" : "#c0392b",
                overflowWrap: "anywhere",
              }}
            >
              {money(Math.abs(totals.profit))}
            </div>

            <strong style={{ color: totals.profit >= 0 ? "#137443" : "#c0392b" }}>
              {totals.profit >= 0 ? "▲ Estimated profit" : "▼ Estimated loss"}
            </strong>

            <p style={{ marginBottom: 0, color: "#648071", fontSize: 13 }}>
              Revenue margin: {totals.margin.toFixed(1)}%
            </p>
          </div>

          {/* PDF DOWNLOAD BUTTON */}
          <button
            type="button"
            onClick={downloadPDF}
            style={{
              width: "100%",
              marginTop: 22,
              padding: "14px 18px",
              border: "none",
              borderRadius: 12,
              background: "linear-gradient(110deg, #103b2a, #087b4b)",
              color: "#fff",
              fontSize: 14,
              fontWeight: 800,
              cursor: "pointer",
              boxShadow: "0 6px 16px rgba(16,59,42,.22)",
              transition: "transform .2s ease, box-shadow .2s ease",
            }}
            onMouseEnter={(event) => {
              event.currentTarget.style.transform = "translateY(-3px)";
              event.currentTarget.style.boxShadow =
                "0 10px 22px rgba(16,59,42,.3)";
            }}
            onMouseLeave={(event) => {
              event.currentTarget.style.transform = "translateY(0)";
              event.currentTarget.style.boxShadow =
                "0 6px 16px rgba(16,59,42,.22)";
            }}
          >
            📄 Download Profit Report (PDF) ↓
          </button>
        </div>
      </div>

      <p style={{ marginTop: 14, color: "#7a8c80", fontSize: 12 }}>
        Estimate only: actual results depend on yield, market prices, transport,
        storage, taxes and other local costs. Replace the sample expense values
        with your own figures before making financial decisions.
      </p>
    </section>
  );
}