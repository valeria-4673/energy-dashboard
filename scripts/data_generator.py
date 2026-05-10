import pandas as pd
import numpy as np

np.random.seed(42)

n_rows = 1200

years = np.random.randint(2020, 2026, n_rows)

regions = np.random.choice(
    ["London", "Paris", "Madrid", "Berlin", "Rome"],
    n_rows
)

energy_sources = np.random.choice(
    [
        "Solar",
        "Wind",
        "Hydro",
        "Geothermal",
        "Biomass",
        "Nuclear"
    ],
    n_rows
)

# Energy production in MWh
energy_output = np.random.randint(500, 25000, n_rows)

# Cost per MWh
cost_per_mwh = np.random.randint(20, 180, n_rows)

# Government funding
government_funding = energy_output * np.random.uniform(1.5, 3.5, n_rows)

# Maintenance / infrastructure costs
maintenance_cost = government_funding * np.random.uniform(0.4, 0.8, n_rows)

# Net gain
net_gain = government_funding - maintenance_cost

df = pd.DataFrame({
    "Year": years,
    "Region": regions,
    "Energy Source": energy_sources,
    "Energy Output (MWh)": energy_output,
    "Government Funding (£)": government_funding.round(2),
    "Maintenance Cost (£)": maintenance_cost.round(2),
    "Net Gain (£)": net_gain.round(2),
    "Cost per MWh (£)": cost_per_mwh
})

print(df.shape)

print(df.head())

df.to_excel("renewable_energy_dashboard.xlsx", index=False)

print("Excel file created successfully.")

local_route = r"F:\energy\renewable_energy_dashboard.xlsx"
df = pd.read_excel(local_route)
# Check the dimensionality of the dataset
print(f"The shape of the df is:\n{df.shape}\n")
df.head()
