import streamlit as st
from datetime import datetime

from getdata import get_data, get_update_date
import app_func as af

import plotly.graph_objects as go
import pandas as pd
pd.options.plotting.backend = "plotly"
import plotly.express as px



st.set_page_config(
    page_title="DC Government Salaries",
    page_icon="🏛️",
    layout="wide",
)


# import data
df_all = get_data()
last_updated = get_update_date()
df = df_all[df_all['lastupdated'] == last_updated]


with st.sidebar.container(key="sidebar_top_container"):
    st.sidebar.header("DC Government Salaries")
    url = "https://dchr.dc.gov/publicbodyinfo#gsc.tab=0"
    st.sidebar.write("This dashboard provides transparency into DC Government employee compensation data, including names, salaries, and job titles. "
                     "Data is scraped from the DC Department of Human Resources ([DCHR](%s)) public records through periodic snapshots. "
                     "As historic data is unavailable, this dashboard begins in April 2025 and updates quarterly. "
                     "Analysis shows compensation and workforce trends over time. "
                     "This is an independent project and is not affiliated with DC Government. " % url)
    
    
# Select Agency
agency_option = st.sidebar.selectbox(
    "Select Agency:",
    sorted(list(set(df['agency']))),
    placeholder=None,
    index=None
)

with st.sidebar.container(key="sidebar_bottom_container"):
    st.markdown("#")
    st.markdown("#")
    st.markdown("#")
    st.markdown("#")
    st.markdown("#")
    st.markdown("#")
    st.write("Created by Shelley Taher")
    st.markdown(
    "[LinkedIn](https://www.linkedin.com/in/ShelleyTaher) | "
    "[GitHub](https://github.com/shelleygherman)"
    )
    st.write("---")
    st.write("Data last updated: ", last_updated)




# update DataFrame
df = af.add_years_employed(df)
df = af.compensation_to_usd(df)


with st.container(key="quick-facts-container"):    
        
    col1, col2, col3, col4, col5= st.columns([1, 1, 1, 1, 1])

    with col1:

        df_change = af.get_percent_change(df_all)

        # Number of Employees
        if agency_option == None:
            num_employees = len(df)
            pc = f"{df_change[df_change['agency']=='Overall']['workforce_pc'].values[0]:.0%}"
        else:
            num_employees = len(df[df['agency'] == agency_option])
            pc = f"{df_change[df_change['agency'] == agency_option]['workforce_pc'].values[0]:.0%}"

        formatted_number = f"{num_employees:,}"

        col1.metric(label ='Employees',value = formatted_number, delta = pc+' Compared to April 2025')

    with col3:

        # Mean Salary
        if agency_option == None:
            mean_comp_ds = df['compensation'].mean()
            mean_comp_ds_usd = af.to_usd(mean_comp_ds)
            pc = f"{df_change[df_change['agency']=='Overall']['compensation_pc'].values[0]:.0%}"
        else:
            mean_comp_ds = df[df['agency'] == agency_option]['compensation'].mean()
            mean_comp_ds_usd = af.to_usd(mean_comp_ds)
            pc = f"{df_change[df_change['agency'] == agency_option]['compensation_pc'].values[0]:.0%}"

        col3.metric(label ='Average Compensation',value = mean_comp_ds_usd, delta = pc+' Compared to April 2025')

    with col5:

        # Jaccard Similarity
        if agency_option == None:
            js = af.jaccard_similarity_of_full_df(df_all)
        else:
            df_js = af.jaccard_similarity_of_agencies(df_all, agency_option)
            js = float(df_js[df_js['agency'] == agency_option]['jaccard_similarity'].values[0])

        js_percentage = f"{js:.0%}"
        jaccard_similarity = f'<p style="color:#f7e788; font-size: 40px;"><b>{js_percentage}<b></p>'
        st.markdown(f"""
            <div style='text-align: center;'>
                <h3 style='margin-bottom: 0px; font-size:15px;'>Employee Retention Rate</h3>
                <h3 style='margin-top: -30px;'>{jaccard_similarity}</h3>
            </div>
        """, unsafe_allow_html=True, help='Jaccard index comparing current data to April 2025')


st.write("##") #whitespace

with st.container(key="top_earners_container"):    
        
    col1, col2, col3 = st.columns([1, 2, 1])

    with col1:
        top_earners_radio = st.radio("View:",["10", "50", "100", "All"], horizontal=True)
    with col3:
        sort_radio = st.radio("Sort:",["Descending", "Ascending"], horizontal=True)

    # top earners table
    if agency_option == None:
        if sort_radio == "Descending":
            if top_earners_radio != "All":
                top_earners = df.sort_values(by='compensation', ascending=False).head(int(top_earners_radio))[['firstname', 'lastname', 'postitle', 'agency', 'compensation_usd', 'years_employed']].reset_index()
            else:
                top_earners = df.sort_values(by='compensation', ascending=False)[['firstname', 'lastname', 'postitle', 'agency', 'compensation_usd', 'years_employed']].reset_index()
        else:
            if top_earners_radio != "All":
                top_earners = df.sort_values(by='compensation', ascending=True).head(int(top_earners_radio))[['firstname', 'lastname', 'postitle', 'agency', 'compensation_usd', 'years_employed']].reset_index()
            else:
                top_earners = df.sort_values(by='compensation', ascending=True)[['firstname', 'lastname', 'postitle', 'agency', 'compensation_usd', 'years_employed']].reset_index()

    else:
        if sort_radio == "Descending":
            if top_earners_radio != "All":
                top_earners = df[df['agency'] == agency_option].sort_values(by='compensation', ascending=False).head(int(top_earners_radio))[['firstname', 'lastname', 'postitle', 'agency', 'compensation_usd', 'years_employed']].reset_index()
            else:
                top_earners = df[df['agency'] == agency_option].sort_values(by='compensation', ascending=False)[['firstname', 'lastname', 'postitle', 'agency', 'compensation_usd', 'years_employed']].reset_index()
        else:
            if top_earners_radio != "All":
                top_earners = df[df['agency'] == agency_option].sort_values(by='compensation', ascending=True).head(int(top_earners_radio))[['firstname', 'lastname', 'postitle', 'agency', 'compensation_usd', 'years_employed']].reset_index()
            else:
                top_earners = df[df['agency'] == agency_option].sort_values(by='compensation', ascending=True)[['firstname', 'lastname', 'postitle', 'agency', 'compensation_usd', 'years_employed']].reset_index()
        



    rowOddColor = "#515361"
    rowEvenColor = "#595b6e"

    fig = go.Figure(data=[go.Table(
    header=dict(values=['First Name', 'Last Name', 'Position/Title', 'Agency', 'Compensation', 'Years Employed'],
                fill_color="#262730", 
                font_color='whitesmoke',
                font_size=18,
                align='center',
                height=50),
    cells=dict(values=[top_earners.firstname, top_earners.lastname, top_earners.postitle, top_earners.agency, top_earners.compensation_usd, top_earners.years_employed],
                fill_color = [[rowOddColor,rowEvenColor]*5],
                font_size = 14,
                font_color='whitesmoke',
                align='center', 
                height=40))
    ])
    fig.update_layout(title_text='Top Earners', title_x=0.5, title_xanchor="center", title_font=dict(size=22, color="whitesmoke"), height=600)

    st.plotly_chart(fig, use_container_width=True)


#with st.container(key="percent-change-chart"):
# 
#
#        df_change = af.get_percent_change(df_all)
#
#        fig=px.scatter(df_change, 
#           x='workforce_pc', 
#           y='compensation_pc',
#           color='agency',
#           labels={'compensation_pc':'Mean Compensation (% Change)', 'workforce_pc':'Employee Count (% Change)'},
#           height=500,
#           width=500)
#        fig.update_traces(marker=dict(size=12))
#        fig.update_layout(showlegend=False)
#        fig.update_layout(
#            title={
#                'text': "Workforce vs Compensation Growth",
#                'x': 0.5,
#                'xanchor': 'center'
#                    }
#        )
#        fig.update_layout(
#            #paper_bgcolor='rgba(0,0,0,0)',  # Transparent background for the entire figure
#            plot_bgcolor='rgba(0,0,0,0)'   # Transparent background for the plot area
#        )
#        fig.add_vline(x=0, line_color="lightgray", line_dash='dash')
#        fig.add_hline(y=0, line_color="lightgray", line_dash='dash')
#
#        st.plotly_chart(fig)
