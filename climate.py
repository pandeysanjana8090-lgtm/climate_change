import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# Set page configuration
st.set_page_config(page_title="Climate Change Dashboard", layout="wide")

@st.cache_data
def load_data():
    df = pd.read_csv('climate_change_dataset.csv')
    return df

df = load_data()

# --- SIDEBAR LOGO & FILTERS ---
st.sidebar.header("Filter Dashboard")

year_list = sorted(df['Year'].unique())
selected_years = st.sidebar.slider("Select Year Range", 
                                   min_value=int(min(year_list)), 
                                   max_value=int(max(year_list)), 
                                   value=(int(min(year_list)), int(max(year_list))))

country_list = ["All"] + sorted(df['Country'].unique().tolist())
selected_country = st.sidebar.selectbox("Select Country", country_list)

# Data filtering logic
filtered_df = df[(df['Year'] >= selected_years[0]) & (df['Year'] <= selected_years[1])]
if selected_country != "All":
    filtered_df = filtered_df[filtered_df['Country'] == selected_country]

# --- MAIN DASHBOARD AREA ---
st.title("🌍 Climate Change Global Insights")
st.markdown(f"Currently showing data for: **{selected_country}** from **{selected_years[0]} to {selected_years[1]}**")

# KPI Metrics Row
m1, m2, m3, m4 = st.columns(4)
m1.metric("Avg Temp", f"{filtered_df['Avg Temperature (°C)'].mean():.2f} °C")
m2.metric("Total CO2 (Billion Tons)", f"{filtered_df['Total CO2 Emissions (Tons)'].sum() / 1e9:.2f}B")
m3.metric("Avg Forest Cover", f"{filtered_df['Forest Area %'].mean():.1f}%")
m4.metric("Extreme Events", int(filtered_df['Extreme Weather Events'].sum()))

st.divider()

# Row 1: Bar Chart & Donut Chart (Side by Side)
col1, col2 = st.columns(2)

with col1:
    st.subheader("Top 10 CO2 Emitting Countries")
    top_co2 = filtered_df.groupby('Country')['Total CO2 Emissions (Tons)'].sum().nlargest(10).reset_index()
    fig_bar = px.bar(top_co2, x='Total CO2 Emissions (Tons)', y='Country', 
                     orientation='h', color='Total CO2 Emissions (Tons)',
                     color_continuous_scale='Reds', template='plotly_dark')
    st.plotly_chart(fig_bar, use_container_width=True, key="bar_chart")
    st.write("💡 **Key Insight:** This bar chart displays the top 10 CO2-emitting countries, highlighting which nations contribute most to global pollution. It helps in identifying the major contributors to the global carbon footprint.")

with col2:
    st.subheader("Temperature Classification Distribution")
    temp_dist = filtered_df['Temperature Classification'].value_counts().reset_index()
    fig_donut = px.pie(temp_dist, values='count', names='Temperature Classification', 
                       hole=0.5, color_discrete_sequence=px.colors.qualitative.Pastel,
                       template='plotly_dark')
    st.plotly_chart(fig_donut, use_container_width=True, key="donut_chart")
    st.write("💡 **Key Insight:** This chart shows the percentage distribution of climate zones—Cold, Temperate, and Tropical—within the dataset. It provides a quick overview of the global climate diversity recorded.")

st.divider()

# Row 2: Line Chart (Full Width)
st.subheader("📈 Temperature Trends Over Time")
temp_trend = filtered_df.groupby('Year')['Avg Temperature (°C)'].mean().reset_index()
fig_line = px.line(temp_trend, x='Year', y='Avg Temperature (°C)', 
                   markers=True, line_shape='spline', render_mode='svg',
                   template='plotly_dark')
st.plotly_chart(fig_line, use_container_width=True, key="line_chart")
st.write("💡 **Key Insight:**This line chart tracks the change in average global temperatures over the years. It is a vital tool for visualizing long-term warming trends and climate shifts.")

st.divider()

# Row 3: Scatter Plot (Full Width - Unique key added to fix potential duplicate issue)
st.subheader("CO2 Emissions vs. Temperature")
fig_scatter = px.scatter(filtered_df, x='CO2 Emissions (Tons/Capita)', y='Avg Temperature (°C)',
                         color='Country', size='Population', hover_name='Country',
                         log_x=True, size_max=60, template='plotly_dark')
st.plotly_chart(fig_scatter, use_container_width=True, key="scatter_plot")
st.write("💡 **Key Insight:** This visual explores the correlation between CO2 emissions and temperature rise. The bubble size represents the population, showing how larger nations impact these environmental factors.")

st.divider()

# Row 4: Variable Correlation Heatmap & Temperature Box Plot (Side by Side)
c1, c2 = st.columns(2)

# --- Row 4: Variable Correlation Heatmap & Temperature Box Plot (Side by Side) ---
st.divider()

# Hum 2 equal columns bana rahe hain
c1, c2 = st.columns(2)

with c1:
    st.subheader("🔗 Variable Correlation")
   
    corr = filtered_df[['Avg Temperature (°C)', 'CO2 Emissions (Tons/Capita)', 
                        'Sea Level Rise (mm)', 'Rainfall (mm)', 'Forest Area %']].corr()
    fig_heatmap = px.imshow(corr, text_auto=True, aspect="auto", 
                             color_continuous_scale='RdBu_r', template='plotly_dark')
    
   
    st.plotly_chart(fig_heatmap, use_container_width=True, key="heatmap_chart")
    
   
    st.write("💡 **Key Insight:** This heatmap shows how variables like Forest Area, CO2, and Rainfall are interconnected. A higher score indicates a stronger statistical relationship between these environmental factors.")

with c2:
    st.subheader("📦 Temperature Distribution (Outliers)")
    
    fig_box = px.box(filtered_df, x="Country", y="Avg Temperature (°C)", 
                     color="Country", template='plotly_dark')
    
  
    st.plotly_chart(fig_box, use_container_width=True, key="box_plot")
    
   
    st.write("💡 **Key Insight:** This box plot highlights the distribution and variance of temperatures within each country. It is useful for identifying seasonal extremes and detecting data outliers.")
st.divider()

# Row 5: Comparison Graph (Full Width)
st.subheader("⚔️ Comparison: Renewable Energy vs. Forest Area")
top_5_df = filtered_df.nlargest(5, 'Population')
fig_comp = px.bar(top_5_df, x="Country", y=["Renewable Energy (%)", "Forest Area %"],
                  barmode='group', template='plotly_dark')
st.plotly_chart(fig_comp, use_container_width=True, key="comparison_chart")
st.write("💡 **Key Insight:** This comparison graph contrasts Renewable Energy usage against Forest Area percentage for the top countries. It helps visualize which nations are balancing green energy adoption with land conservation efforts.")

st.divider()

# Row 6: Animated Chart (Full Width)
st.subheader("⏳ CO2 vs Temperature Over Time (Animated)")
fig_anim = px.scatter(df, x="CO2 Emissions (Tons/Capita)", y="Avg Temperature (°C)", 
                      animation_frame="Year", animation_group="Country",
                      size="Population", color="Country", hover_name="Country",
                      log_x=True, size_max=55, range_x=[1, 50], range_y=[0, 45],
                      template='plotly_dark')
st.plotly_chart(fig_anim, use_container_width=True, key="animated_scatter")
st.write("💡 **Key Insight:**This animated scatter plot illustrates the progression of CO2 emissions and temperature changes over the years. By clicking the 'Play' button, you can observe the historical evolution of climate data.")

st.divider()

# Row 7: Raw Interactive Table View
st.subheader("📊 Detailed Data Overview")
st.dataframe(filtered_df, use_container_width=True)
st.write("💡 **Key Insight:** This interactive table provides a complete view of the raw dataset based on your filters. It allows you to inspect specific values for population, rainfall, and emissions for individual records.")