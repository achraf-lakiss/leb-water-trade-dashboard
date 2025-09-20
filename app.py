import streamlit as st
import pandas as pd
import plotly.express as px
from urllib.parse import unquote

# Set wide page layout
st.set_page_config(page_title="Lebanon Water Resources and Trade Dashboard", layout="wide")

# Title and description
st.title("Lebanon Water Resources and Commercial Institutions Dashboard")
st.markdown(
    "Explore the distribution of water resources and commercial institutions across Lebanon. "
    "Use the filters below to select a specific governorate or district for a focused view. "
    "The charts update interactively to reflect your selection."
)

# Load datasets
water_df = pd.read_csv("water_resources.csv")
trade_df = pd.read_csv("trade.csv")

# Extract Governorate and District from refArea
def extract_admin_name(ref):
    if pd.isna(ref):
        return None
    name = ref.split('/')[-1]
    name = unquote(name)
    try:
        name = name.encode('latin1').decode('utf-8')
    except:
        pass
    name = name.replace('_', ' ').replace(', Lebanon', '')
    return name

water_df["AdminName"] = water_df["refArea"].apply(extract_admin_name)
trade_df["AdminName"] = trade_df["refArea"].apply(extract_admin_name)

# Map district names to governorates
district_to_gov = {
    "Aley District": "Mount Lebanon Governorate",
    "Baabda District": "Mount Lebanon Governorate",
    "Byblos District": "Mount Lebanon Governorate",
    "Keserwan District": "Mount Lebanon Governorate",
    "Matn District": "Mount Lebanon Governorate",
    "Batroun District": "North Governorate",
    "Bsharri District": "North Governorate",
    "Tripoli District": "North Governorate",
    "Zgharta District": "North Governorate",
    "Miniyeh–Danniyeh District": "North Governorate",
    "Sidon District": "South Governorate",
    "Tyre District": "South Governorate",
    "Bint Jbeil District": "Nabatieh Governorate",
    "Hasbaya District": "Nabatieh Governorate",
    "Marjeyoun District": "Nabatieh Governorate",
    "Western Beqaa District": "Beqaa Governorate",
    "Zahlé District": "Beqaa Governorate",
    "Hermel District": "Baalbek-Hermel Governorate"
}

gov_list = []
dist_list = []
for name in trade_df["AdminName"]:
    if name is None:
        gov_list.append(None)
        dist_list.append(None)
    elif name.endswith("Governorate"):
        gov_list.append(name)
        dist_list.append(None)
    elif name.endswith("District"):
        gov_list.append(district_to_gov.get(name, None))
        dist_list.append(name)
    else:
        if "District" in name:
            district_part = name.split("District")[0] + "District"
            gov_list.append(district_to_gov.get(district_part, None))
            dist_list.append(district_part)
        else:
            gov_list.append(None)
            dist_list.append(None)

trade_df["Governorate"] = gov_list
trade_df["District"] = dist_list
water_df["Governorate"] = gov_list
water_df["District"] = dist_list

# Calculate total commercial institutions
trade_df["Total Commercial Institutions"] = (
    trade_df["Total number of commercial institutions by size - number of small institutions"] +
    trade_df["Total number of commercial institutions by size - number of medium-sized institutions"] +
    trade_df["Total number of commercial institutions by size - number of large-sized institutions"]
)

# Filters
st.subheader("Filters")
all_govs = ["All"] + sorted([g for g in trade_df["Governorate"].dropna().unique()])
selected_gov = st.selectbox("Select Governorate", all_govs, index=0)

if selected_gov == "All":
    available_districts = sorted([d for d in trade_df["District"].dropna().unique()])
else:
    available_districts = sorted([d for d in trade_df[trade_df["Governorate"] == selected_gov]["District"].dropna().unique()])

district_options = ["All"] + available_districts
selected_dist = st.selectbox("Select District", district_options, index=0)

if selected_gov != "All":
    water_filtered = water_df[water_df["Governorate"] == selected_gov]
    trade_filtered = trade_df[trade_df["Governorate"] == selected_gov]
else:
    water_filtered = water_df.copy()
    trade_filtered = trade_df.copy()

if selected_dist != "All":
    water_filtered = water_filtered[water_filtered["District"] == selected_dist]
    trade_filtered = trade_filtered[trade_filtered["District"] == selected_dist]

# Sunburst for water springs
fig_sunburst = px.sunburst(
    water_filtered,
    path=["Governorate", "Town"],
    values="Total number of permanent water springs",
    color="Governorate",
    color_discrete_sequence=px.colors.qualitative.Set2,
    title="Water Springs Distribution by Region (Sunburst)"
)
fig_sunburst.update_traces(hovertemplate='<b>%{label}</b><br>Permanent Springs: %{value}<br>%{percentParent:.2%} of %{parent}')
fig_sunburst.update_layout(margin=dict(t=50, l=0, r=0, b=0))

st.plotly_chart(fig_sunburst, use_container_width=True)

# Expanded Insight under sunburst
st.markdown(
    "**Insight: Water Resources Distribution**\n"
    "- **Mount Lebanon Governorate** has the largest share of permanent water springs, highlighting it as the most resource-rich region.\n"
    "- **North Lebanon** contributes significantly, especially through districts such as Tripoli and Bsharri.\n"
    "- **Beqaa Governorate** shows a steady share, important for agriculture, with towns like Zahlé contributing strongly.\n"
    "- **South Lebanon** and **Nabatieh** have noticeably fewer water springs, making them more reliant on other water sources.\n"
    "- Overall, central and northern regions are water-abundant, while southern areas face more challenges in resource availability."
)

# Treemap for commercial institutions
fig_treemap = px.treemap(
    trade_filtered,
    path=["Governorate", "Town"],
    values="Total Commercial Institutions",
    color="Total Commercial Institutions",
    color_continuous_scale="Blues",
    title="Commercial Institutions Distribution by Region (Treemap)"
)
fig_treemap.update_traces(hovertemplate='<b>%{label}</b><br>Total Institutions: %{value}<br>%{percentParent:.2%} of %{parent}')
fig_treemap.update_layout(margin=dict(t=50, l=0, r=0, b=0))

st.plotly_chart(fig_treemap, use_container_width=True)

# Expanded Insight under treemap
st.markdown(
    "**Insight: Commercial Institutions Distribution**\n"
    "- **Zahlé (Beqaa)** stands out as one of the largest commercial hubs with a very high concentration of businesses.\n"
    "- **Baalbek-Hermel** also shows strong activity, suggesting a regional cluster of commerce.\n"
    "- In **Mount Lebanon**, towns within Matn and Keserwan districts add considerable weight, reflecting its role as an economic center.\n"
    "- **North Lebanon** has Tripoli as a commercial center, but overall fewer large towns dominate.\n"
    "- In the **South**, Sidon emerges with a notable share, while Tyre lags behind.\n"
    "- **Nabatieh** shows smaller treemap areas, suggesting fewer businesses compared to Beqaa or Mount Lebanon."
)

# Summary insights section at the bottom
st.markdown("---")
st.markdown(
    "**Key Comparative Insights**\n"
    "- **Mount Lebanon** is strong in both water resources and commerce, making it a dual hub.\n"
    "- **Beqaa** balances agriculture and commerce, with Zahlé as a key city for both.\n"
    "- **North Lebanon** is resource-rich in water but has fewer major commercial hubs.\n"
    "- **South Lebanon** and **Nabatieh** lag behind in both water and commerce, facing more development challenges.\n"
    "- **Baalbek-Hermel** is notable in commerce but less so in water resources, showing a regional imbalance."
)
