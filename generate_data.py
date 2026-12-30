
import os
import numpy as np
import pandas as pd

np.random.seed(42)

os.makedirs("data", exist_ok=True)

n = 20000

carriers = ["BlueDart", "Delhivery", "DTDC", "Ecom Express", "XpressBees", "Gati"]
carrier_risk = {
    "BlueDart": 0.12,
    "Delhivery": 0.19,
    "DTDC": 0.17,
    "Ecom Express": 0.22,
    "XpressBees": 0.20,
    "Gati": 0.14
}

routes = {
    "North": ["Delhi", "Chandigarh", "Jaipur", "Lucknow"],
    "South": ["Bengaluru", "Chennai", "Hyderabad", "Kochi"],
    "West": ["Mumbai", "Pune", "Ahmedabad", "Surat"],
    "East": ["Kolkata", "Patna", "Bhubaneswar", "Ranchi"],
    "Central": ["Bhopal", "Indore", "Nagpur", "Raipur"]
}

regions = list(routes)
region = np.random.choice(regions, n)
origin, destination = [], []

for r in region:
    cities = routes[r]
    pair = np.random.choice(cities, 2, replace=False)
    origin.append(pair[0])
    destination.append(pair[1])

carrier = np.random.choice(carriers, n)
shipment_date = pd.to_datetime("2026-08-20") + pd.to_timedelta(
    np.random.randint(0, 90, n), unit="D"
)

distance = np.random.randint(100, 1801, n)
transit_days = np.maximum(1, np.ceil(distance / 450).astype(int))

# Generate delays using carrier, route and operational risks
cause_names = [
    "Traffic Congestion",
    "Weather Conditions",
    "Carrier Capacity",
    "Operational Delay",
    "Route Disruption"
]

cause_weights = [0.27, 0.20, 0.21, 0.19, 0.13]
cause_delay = {
    "Traffic Congestion": (1, 3),
    "Weather Conditions": (2, 5),
    "Carrier Capacity": (2, 6),
    "Operational Delay": (1, 4),
    "Route Disruption": (3, 8)
}

carrier_probability = pd.Series(carrier).map(carrier_risk).to_numpy()
regional_risk = pd.Series(region).map({
    "North": 0.035,
    "South": 0.015,
    "West": 0.020,
    "East": 0.030,
    "Central": 0.025
}).to_numpy()

late_probability = carrier_probability + regional_risk
late_probability = np.clip(late_probability, 0, 0.40)

# Calibrate the overall delay rate to approximately 18%
late_probability *= 0.18 / late_probability.mean()
late_probability = np.clip(late_probability, 0, 0.95)

is_late = np.random.random(n) < late_probability

delay_cause = []
delay_days = []

for late in is_late:
    if late:
        cause = np.random.choice(cause_names, p=cause_weights)
        days = np.random.randint(
            cause_delay[cause][0],
            cause_delay[cause][1] + 1
        )
    else:
        cause = "On Time"
        days = 0

    delay_cause.append(cause)
    delay_days.append(days)

delay_days = np.array(delay_days)
expected_date = shipment_date + pd.to_timedelta(transit_days, unit="D")
actual_date = expected_date + pd.to_timedelta(delay_days, unit="D")

severity = np.select(
    [
        delay_days == 0,
        (delay_days >= 1) & (delay_days <= 2),
        (delay_days >= 3) & (delay_days <= 5),
        delay_days > 5
    ],
    ["On Time", "Minor", "Moderate", "Severe"],
    default="On Time"
)

freight_cost = np.round(
    150 + distance * np.random.uniform(2.5, 5.5, n), 2
)

delay_cost = np.where(
    delay_days > 0,
    delay_days * np.random.uniform(250, 600, n),
    0
).round(2)

df = pd.DataFrame({
    "shipment_id": [f"CN{i:05d}" for i in range(1, n + 1)],
    "carrier": carrier,
    "origin": origin,
    "destination": destination,
    "region": region,
    "route": [f"{o} - {d}" for o, d in zip(origin, destination)],
    "shipment_date": shipment_date,
    "expected_delivery_date": expected_date,
    "actual_delivery_date": actual_date,
    "distance_km": distance,
    "delivery_status": np.where(is_late, "Late", "On Time"),
    "delay_days": delay_days,
    "delay_severity": severity,
    "delay_cause": delay_cause,
    "freight_cost": freight_cost,
    "delay_cost": delay_cost
})

df.to_csv("data/consignments.csv", index=False)

print("Synthetic shipment dataset generated successfully!")
print("Dataset shape:", df.shape)
print("Total shipments:", len(df))
print("On-time deliveries:", (df["delivery_status"] == "On Time").sum())
print("Late deliveries:", (df["delivery_status"] == "Late").sum())
print("Late delivery percentage:",
      round((df["delivery_status"] == "Late").mean() * 100, 2), "%")
print("Date range:",
      df["shipment_date"].min().date(), "to",
      df["shipment_date"].max().date())
print("Saved to: data/consignments.csv")
