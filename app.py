from pathlib import Path
import base64
import pandas as pd
import streamlit as st
import plotly.express as px
import folium
from folium.plugins import MarkerCluster, HeatMap, Fullscreen, MiniMap, MeasureControl
from streamlit_folium import st_folium

BASE_DIR = Path(__file__).parent
DATA_FILE = BASE_DIR / "data" / "priat_baseline_phase1_complete_clean.csv"
LOGO_FILE = BASE_DIR / "assets" / "mmp_logo.jpg"
ORIGINAL_FILE = BASE_DIR / "data" / "AgriLAnd_25_Sep_25.xlsx"
PRIMARY = "#182049"; GREEN="#198754"; BLUE="#2563eb"
st.set_page_config(page_title="PRIAT Baseline Survey Dashboard", page_icon="🌾", layout="wide")

def b64(path):
    return base64.b64encode(path.read_bytes()).decode() if path.exists() else ""
logo=b64(LOGO_FILE)
st.markdown(f"""
<style>
.block-container {{padding-top:1rem}} .hero{{background:linear-gradient(135deg,#101730,#182049 60%,#535b7e);color:white;padding:22px;border-radius:20px;display:flex;gap:20px;align-items:center;box-shadow:0 10px 30px rgba(24,32,73,.24)}}
.logo{{background:white;border-radius:14px;padding:8px;width:120px;min-width:120px}} .logo img{{width:100%;border-radius:8px}} .hero h1{{margin:0;font-size:34px}} .hero p{{margin:8px 0 0;color:#e5e7eb}} div[data-testid="stMetric"]{{background:#fff;border:1px solid #e5e7eb;padding:14px;border-radius:16px;box-shadow:0 4px 18px rgba(0,0,0,.04)}}
</style><div class='hero'><div class='logo'><img src='data:image/jpeg;base64,{logo}'></div><div><h1>PRIAT Baseline Survey Dashboard — Phase 1</h1><p>Complete dashboard using all Excel information: HEIS, Water Course, field teams, districts, tehsils, WC-ID, chakbandi, remarks, scan availability and one-point mapping.</p><p><b>Coordinate rule:</b> HEIS = Coordinates Centre only; Water Course = Coordinates.</p></div></div>
""", unsafe_allow_html=True)

@st.cache_data
def load():
    df=pd.read_csv(DATA_FILE)
    for c in df.select_dtypes('object').columns: df[c]=df[c].fillna('').astype(str)
    return df

df=load()
with st.sidebar:
    st.image(str(LOGO_FILE), use_container_width=True)
    st.header("Filters")
    ftype=st.multiselect("Survey Type", sorted(df.Survey_Type_Clean.unique()), default=sorted(df.Survey_Type_Clean.unique()))
    team=st.multiselect("Field Team", sorted(df.Field_Team_Clean.unique()), default=sorted(df.Field_Team_Clean.unique()))
    dist=st.multiselect("District", sorted(df.District_Clean.unique()), default=sorted(df.District_Clean.unique()))
    wc=st.multiselect("Water Course Category", sorted(df.Water_Course_Category.unique()), default=sorted(df.Water_Course_Category.unique()))
    chak=st.multiselect("Chakbandi", sorted(df.Chakbandi_Status.unique()), default=sorted(df.Chakbandi_Status.unique()))
    search=st.text_input("Search", "")
    st.download_button("Download Clean CSV", df.to_csv(index=False).encode('utf-8-sig'), "priat_baseline_phase1_complete_clean.csv", "text/csv")
    if ORIGINAL_FILE.exists(): st.download_button("Download Original Excel", ORIGINAL_FILE.read_bytes(), "AgriLAnd_25_Sep_25.xlsx")

f=df[df.Survey_Type_Clean.isin(ftype)&df.Field_Team_Clean.isin(team)&df.District_Clean.isin(dist)&df.Water_Course_Category.isin(wc)&df.Chakbandi_Status.isin(chak)].copy()
if search.strip():
    s=search.lower(); cols=['Site_Name','District_Clean','Tehsil_Clean','WC_ID_Clean','HEIS_Name_Clean','Remarks_Clean','Field_Team_Clean']
    m=pd.Series(False,index=f.index)
    for c in cols: m |= f[c].str.lower().str.contains(s, na=False)
    f=f[m]
map_df=f.dropna(subset=['Latitude','Longitude'])
cols=st.columns(6)
vals=[('Total Sites',len(f)),('HEIS',(f.Survey_Type_Clean=='HEIS').sum()),('Water Course',(f.Survey_Type_Clean=='Water Course').sum()),('Districts',f.District_Clean.nunique()),('Tehsils',f.Tehsil_Clean.nunique()),('Mapped Points',len(map_df))]
for c,(lab,val) in zip(cols,vals): c.metric(lab, f"{val:,}")

t1,t2,t3,t4=st.tabs(['🗺️ Map','📊 Analytics','📋 Records','✅ Data Quality'])
with t1:
    if map_df.empty: st.warning('No mapped records match filters.')
    else:
        m=folium.Map(location=[map_df.Latitude.mean(),map_df.Longitude.mean()],zoom_start=7,tiles='OpenStreetMap',control_scale=True)
        Fullscreen().add_to(m); MiniMap(toggle_display=True, minimized=True).add_to(m); MeasureControl().add_to(m)
        cl=MarkerCluster().add_to(m)
        for _,r in map_df.iterrows():
            color='green' if r.Survey_Type_Clean=='HEIS' else 'blue'
            html=f"<b>{r.Survey_Type_Clean}</b><br><b>Site:</b> {r.Site_Name}<br><b>District:</b> {r.District_Clean}<br><b>Tehsil:</b> {r.Tehsil_Clean}<br><b>Team:</b> {r.Field_Team_Clean}<br><b>WC-ID:</b> {r.WC_ID_Clean}<br><b>HEIS:</b> {r.HEIS_Name_Clean}<br><b>Chakbandi:</b> {r.Chakbandi_Status}<br><b>Location:</b> {r.Location_Lat_Long}<br><b>Source:</b> {r.Map_Coordinate_Source}<br><b>Remarks:</b> {r.Remarks_Clean[:250]}"
            folium.Marker([r.Latitude,r.Longitude], popup=folium.Popup(html,max_width=330), icon=folium.Icon(color=color)).add_to(cl)
        if len(map_df)>2: HeatMap(map_df[['Latitude','Longitude']].values.tolist(),radius=16,blur=22).add_to(m)
        m.fit_bounds([[map_df.Latitude.min(),map_df.Longitude.min()],[map_df.Latitude.max(),map_df.Longitude.max()]])
        st_folium(m,height=700,use_container_width=True)
with t2:
    a,b=st.columns(2)
    with a: st.plotly_chart(px.pie(f, names='Survey_Type_Clean', hole=.45, title='HEIS vs Water Course'), use_container_width=True)
    with b: st.plotly_chart(px.histogram(f, x='Field_Team_Clean', color='Survey_Type_Clean', barmode='group', title='Field Team Progress'), use_container_width=True)
    a,b=st.columns(2)
    with a: st.plotly_chart(px.bar(f.District_Clean.value_counts().head(30).sort_values(), orientation='h', title='Top Districts'), use_container_width=True)
    with b: st.plotly_chart(px.bar(f.Tehsil_Clean.value_counts().head(30).sort_values(), orientation='h', title='Top Tehsils'), use_container_width=True)
    a,b=st.columns(2)
    with a: st.plotly_chart(px.bar(f.Water_Course_Category.value_counts(), title='Water Course Category'), use_container_width=True)
    with b: st.plotly_chart(px.pie(f, names='Remark_Category', hole=.45, title='Remarks / Condition Category'), use_container_width=True)
with t3:
    st.dataframe(f, hide_index=True, use_container_width=True, height=620)
    st.download_button('Download Filtered Records', f.to_csv(index=False).encode('utf-8-sig'), 'PRIAT_Phase1_Filtered_Records.csv', 'text/csv')
with t4:
    st.info('HEIS sites are mapped only from Coordinates Centre. Upper-left/lower-right coordinates are not used in dashboard maps/tables.')
    st.dataframe(df.groupby(['Survey_Type_Clean','Map_Coordinate_Source']).size().reset_index(name='Records'), hide_index=True, use_container_width=True)
    st.dataframe(pd.DataFrame({'Metric':['Total records','Mapped records','Clean districts','Raw district spellings','Scan available'], 'Value':[len(df), df.dropna(subset=['Latitude','Longitude']).shape[0], df.District_Clean.nunique(), df.District_Raw.nunique(), (df.Scan_Available=='Yes').sum()]}), hide_index=True)
