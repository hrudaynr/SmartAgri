"""
Prototype soil assessment engine for Smart Agriculture AI.

IMPORTANT:
- NPK thresholds and the composite score below preserve the existing
  frontend's illustrative rules. They are not laboratory-grade ratings.
- NPK interpretation depends on the extraction method, soil type and
  laboratory calibration. Do not use this output as a fertilizer prescription.
"""

from typing import Any


def analyze_soil(
    *,
    ph: float,
    nitrogen: float,
    phosphorus: float,
    potassium: float,
    organic_carbon: float,
) -> dict[str, Any]:
    values = [ph, nitrogen, phosphorus, potassium, organic_carbon]
    if not all(isinstance(value, (int, float)) for value in values):
        raise ValueError("All soil measurements must be numeric.")

    if not all(__import__("math").isfinite(value) for value in values):
        raise ValueError("Soil measurements must be finite numbers.")

    if not 0 <= ph <= 14:
        raise ValueError("Soil pH must be between 0 and 14.")
    if not 0 <= nitrogen <= 10000:
        raise ValueError("Nitrogen must be between 0 and 10000 mg/kg.")
    if not 0 <= phosphorus <= 10000:
        raise ValueError("Phosphorus must be between 0 and 10000 mg/kg.")
    if not 0 <= potassium <= 10000:
        raise ValueError("Potassium must be between 0 and 10000 mg/kg.")
    if not 0 <= organic_carbon <= 100:
        raise ValueError("Organic carbon must be between 0 and 100 percent.")

    findings: list[dict[str, str]] = []
    alerts: list[str] = []

    if ph < 5.5:
        ph_status = "acidic"
        alerts.append("Soil pH is acidic under the prototype's broad screening band.")
        findings.append({
            "parameter": "pH",
            "status": ph_status,
            "message": "Consider a laboratory-based lime requirement test before making amendments.",
        })
    elif ph > 7.5:
        ph_status = "alkaline"
        alerts.append("Soil pH is alkaline under the prototype's broad screening band.")
        findings.append({
            "parameter": "pH",
            "status": ph_status,
            "message": "Check soil and irrigation-water conditions with a soil laboratory before selecting amendments.",
        })
    else:
        ph_status = "within_screening_band"
        findings.append({
            "parameter": "pH",
            "status": ph_status,
            "message": "pH is within the prototype's broad screening band (5.5–7.5). Crop-specific targets may differ.",
        })

    nutrient_specs = [
        ("nitrogen", nitrogen, 40),
        ("phosphorus", phosphorus, 30),
        ("potassium", potassium, 30),
    ]
    nutrient_status: dict[str, str] = {}
    for name, value, prototype_low_cutoff in nutrient_specs:
        status = "below_prototype_cutoff" if value < prototype_low_cutoff else "at_or_above_prototype_cutoff"
        nutrient_status[name] = status
        if value < prototype_low_cutoff:
            alerts.append(
                f"{name.title()} is below the existing prototype screening cutoff; confirm using the laboratory method and local recommendation."
            )
        findings.append({
            "parameter": name,
            "status": status,
            "message": (
                f"Measured value: {value} mg/kg. This prototype cutoff is not a validated soil-test rating."
            ),
        })

    organic_status = "below_prototype_cutoff" if organic_carbon < 0.5 else "at_or_above_prototype_cutoff"
    if organic_carbon < 0.5:
        alerts.append(
            "Organic carbon is below the existing prototype screening cutoff; confirm the lab method and local rating scale."
        )
    findings.append({
        "parameter": "organic_carbon",
        "status": organic_status,
        "message": f"Measured value: {organic_carbon}%. The 0.5% cutoff is retained from the prototype and requires regional validation.",
    })

    # Keep the previous UI's demo score formula for continuity, but label it clearly.
    score = round(max(0, min(
        100,
        100
        - abs(ph - 6.5) * 8
        - max(0, 40 - nitrogen) * 0.4
        - max(0, 30 - phosphorus) * 0.5
        - max(0, 30 - potassium) * 0.5
        - max(0, 0.5 - organic_carbon) * 20,
    )))

    recommendations = []
    if ph < 5.5:
        recommendations.append("Obtain a soil-laboratory lime requirement before applying lime.")
    elif ph > 7.5:
        recommendations.append("Ask the soil laboratory or local agricultural extension office to identify the cause of alkalinity before choosing an amendment.")
    if any(nutrient_status[name] == "below_prototype_cutoff" for name in ("nitrogen", "phosphorus", "potassium")):
        recommendations.append("Use a crop-specific fertilizer recommendation based on a recognized soil test; do not infer fertilizer dose from this screening result.")
    if organic_carbon < 0.5:
        recommendations.append("Discuss locally suitable organic-matter practices, such as residue management or compost, with an agricultural extension officer.")
    if not recommendations:
        recommendations.append("No alert was triggered by the prototype screening rules. Continue using crop-specific soil-test recommendations.")

    return {
        "success": True,
        "assessment_type": "prototype_rule_based_screening",
        "soil_health_score": score,
        "score_label": "Illustrative prototype score (not a validated soil health index)",
        "measurements": {
            "ph": ph,
            "nitrogen_mg_kg": nitrogen,
            "phosphorus_mg_kg": phosphorus,
            "potassium_mg_kg": potassium,
            "organic_carbon_percent": organic_carbon,
        },
        "summary": {
            "ph_status": ph_status,
            "nutrient_status": nutrient_status,
            "organic_carbon_status": organic_status,
        },
        "findings": findings,
        "alerts": alerts,
        "recommendations": recommendations,
        "limitations": [
            "NPK ratings depend on the laboratory extraction method, soil type and regional calibration.",
            "The screening cutoffs are inherited from the existing UI prototype and are not validated fertilizer thresholds.",
            "This result is not a fertilizer dose or amendment prescription. Use a recognized soil test and local agricultural advice.",
        ],
    }
