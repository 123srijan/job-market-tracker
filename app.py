from pathlib import Path
import sys
import pandas as pd
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from src.pipeline import load_jobs, read_jobs, read_skills

st.set_page_config(page_title="Job Market Tracker", page_icon="📊", layout="wide")
st.markdown("""<style>
.stApp {background: #f6f8fb} [data-testid="stMetric"] {background:white;padding:18px;border:1px solid #e7ebf0;border-radius:12px}
.hero {padding:26px 30px;border-radius:16px;background:linear-gradient(110deg,#10283f,#1e6170);color:white;margin-bottom:18px}
.hero h1 {margin:0;color:white}.hero p {margin:7px 0 0;color:#c7e4e8}
</style>""", unsafe_allow_html=True)

db = ROOT / "data" / "jobs.sqlite"
load_jobs(ROOT / "data" / "jobs.csv", db)
jobs = read_jobs(db)
skills = read_skills(db)
jobs["posted_date"] = pd.to_datetime(jobs.posted_date, errors="coerce")
jobs["salary_mid"] = jobs[["salary_min", "salary_max"]].mean(axis=1)

st.markdown('<div class="hero"><h1>Job Market Tracker</h1><p>Explore skills, roles, and salary ranges across data careers.</p></div>', unsafe_allow_html=True)
st.info("Portfolio demo: listings and salary ranges are synthetic sample data, not current vacancies.", icon="ℹ️")

with st.sidebar:
    st.header("Explore listings")
    role_opts = sorted(jobs.title.unique())
    selected_roles = st.multiselect("Role", role_opts, default=role_opts)
    mode_opts = sorted(jobs.work_mode.unique())
    selected_modes = st.multiselect("Work mode", mode_opts, default=mode_opts)
    locations = sorted(jobs.location.unique())
    selected_locations = st.multiselect("Location", locations, default=locations)
    st.caption("All compensation values are USD in the synthetic sample.")

view = jobs[jobs.title.isin(selected_roles) & jobs.work_mode.isin(selected_modes) & jobs.location.isin(selected_locations)].copy()
ids = set(view.job_id)
skill_view = skills[skills.job_id.isin(ids)]
salary = view.salary_mid.dropna()
c1,c2,c3,c4 = st.columns(4)
c1.metric("Listings", f"{len(view):,}")
c2.metric("Roles", f"{view.title.nunique():,}")
c3.metric("Median salary midpoint", f"${salary.median():,.0f}" if len(salary) else "—")
c4.metric("Companies", f"{view.company.nunique():,}")

left,right = st.columns([1.2,1])
with left:
    st.subheader("Salary range by role")
    comp = view.dropna(subset=["salary_min", "salary_max"]).sort_values("salary_mid")
    fig = px.scatter(comp, x="salary_mid", y="title", color="work_mode", hover_name="company", hover_data={"salary_min":":$,.0f","salary_max":":$,.0f","salary_mid":False}, labels={"salary_mid":"Salary midpoint (USD)","title":"Role","work_mode":"Work mode"})
    fig.update_layout(height=390, plot_bgcolor="white", paper_bgcolor="rgba(0,0,0,0)", margin=dict(l=10,r=10,t=20,b=10))
    st.plotly_chart(fig, use_container_width=True)
with right:
    st.subheader("Most requested skills")
    counts = skill_view.skill.value_counts().head(10).sort_values()
    fig2 = px.bar(x=counts.values,y=counts.index,orientation="h",labels={"x":"Listings","y":"Skill"},color=counts.values,color_continuous_scale="Teal")
    fig2.update_layout(height=390,showlegend=False,coloraxis_showscale=False,plot_bgcolor="white",paper_bgcolor="rgba(0,0,0,0)",margin=dict(l=10,r=10,t=20,b=10))
    st.plotly_chart(fig2,use_container_width=True)

st.subheader("Hiring mix")
a,b = st.columns(2)
with a:
    modes = view.work_mode.value_counts().rename_axis("Work mode").reset_index(name="Listings")
    st.plotly_chart(px.pie(modes,names="Work mode",values="Listings",hole=.58,color_discrete_sequence=px.colors.sequential.Teal),use_container_width=True)
with b:
    trends = (
        view.dropna(subset=["posted_date"])
        .assign(Week=lambda frame: frame.posted_date.dt.to_period("W").astype(str))
        .groupby("Week")
        .size()
        .reset_index(name="Listings")
    )
    st.plotly_chart(px.line(trends,x="Week",y="Listings",markers=True),use_container_width=True)

st.subheader("Listings")
display = view[["title","company","location","work_mode","employment_type","salary_min","salary_max","posted_date","source_url"]].copy()
display["posted_date"] = display.posted_date.dt.strftime("%b %d, %Y")
st.dataframe(display.rename(columns={"title":"Role","company":"Company","location":"Location","work_mode":"Work mode","employment_type":"Type","salary_min":"Salary min (USD)","salary_max":"Salary max (USD)","posted_date":"Posted","source_url":"Source"}),hide_index=True,use_container_width=True,column_config={"Source":st.column_config.LinkColumn("Source"),"Salary min (USD)":st.column_config.NumberColumn(format="$%d"),"Salary max (USD)":st.column_config.NumberColumn(format="$%d")})
st.download_button("Download filtered listings",view.to_csv(index=False).encode("utf-8"),"filtered_job_listings.csv","text/csv")
