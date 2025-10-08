import pandas as pd
from datetime import datetime
from getdata import get_update_date_from_s3

import locale
locale.setlocale( locale.LC_ALL, '' )

def add_years_employed(df):
    """Add years employed column by finding difference between today and start date."""

    today = datetime.today().date()
    df['startdate'] = pd.to_datetime(df['startdate'])
    df['years_employed'] = df['startdate'].apply( lambda x : round((today - x.date()).days/365, 2) )
    
    return df

def to_usd(num):
    """Return number as formatted USD"""
    
    return locale.currency(num, grouping=True)

def compensation_to_usd(df):
    """Use to_usd func to format DataFrame column"""

    df['compensation_usd'] = df['compensation'].apply( lambda x : to_usd(x) )

    return df

def get_sets(df, agency_list=None):

    lastupdated = get_update_date_from_s3(key='lastupdated.txt')

    df['fullname'] = df['firstname'] + df['lastname']

    if agency_list == None:
        fullnames_latest   = set(df[df['lastupdated']==lastupdated]['fullname'])
        fullnames_previous = set(df[df['lastupdated']=='4/01/2025']['fullname']) # first data pull
    else:
        fullnames_latest   = set(df[(df['lastupdated']==lastupdated) & (df['agency'] == agency_list)]['fullname'])
        fullnames_previous = set(df[(df['lastupdated']=='4/01/2025') & (df['agency'] == agency_list)]['fullname']) # first data pull

    return fullnames_latest, fullnames_previous

def jaccard_similarity_of_sets(set1, set2):
    """Calculates the Jaccard similarity between two sets."""
    intersection = len(set1.intersection(set2))
    union = len(set1.union(set2))
    if union == 0:  # Handle cases where both sets are empty
        return 1.0
    return intersection / union

def jaccard_similarity_of_full_df(df):

    fullnames_latest, fullnames_previous = get_sets(df)

    jaccard_similarity = round(jaccard_similarity_of_sets(fullnames_latest, fullnames_previous), 2)

    return jaccard_similarity

def jaccard_similarity_of_agencies(df, agency_list):
    """Calculates jaccard similarity of each agency in DataFrame. Returns a DataFrame."""

    jaccards_lst = []

    # list of agencies
    #agency_list = list(set(df.agency.values))

    fullnames_latest, fullnames_previous = get_sets(df, agency_list)
    js = round(jaccard_similarity_of_sets(fullnames_latest, fullnames_previous), 2)
    jaccards_lst.append([agency_list, js, len(fullnames_latest), len(fullnames_previous)])

    df_jaccards = pd.DataFrame(jaccards_lst, columns=['agency', 'jaccard_similarity', 'num_names_latest', 'num_names_previous'])

    return df_jaccards

def get_percent_change(df):
    """Get percent change of mean compensation and employee count per agency. Return as DataFrame"""

    lastupdated = get_update_date_from_s3(key='lastupdated.txt')

    df_compensation_change = df.groupby(['agency', 'lastupdated'])['compensation'].mean().reset_index().pivot(index='agency', columns='lastupdated', values='compensation').reset_index()
    df_compensation_change['compensation_pc'] = ((df_compensation_change[lastupdated] - df_compensation_change['4/01/2025']) / df_compensation_change['4/01/2025'])

    df_workforce_change = df.groupby(['agency', 'lastupdated'])['id'].count().reset_index().pivot(index='agency', columns='lastupdated', values='id').reset_index()
    df_workforce_change['workforce_pc'] = ((df_workforce_change[lastupdated] - df_workforce_change['4/01/2025']) / df_workforce_change['4/01/2025'])

    result = df_compensation_change[['agency', 'compensation_pc']].merge(df_workforce_change[['agency', 'workforce_pc']], on='agency', how='left')

    # overall
    df_overall_comp = df.groupby('lastupdated')['compensation'].mean()
    df_overall_comp_change = ((df_overall_comp[lastupdated] - df_overall_comp['4/01/2025']) / df_overall_comp['4/01/2025'])

    df_overall_workforce = df.groupby('lastupdated')['id'].count()
    df_overall_workforce_change = ((df_overall_workforce[lastupdated] - df_overall_workforce['4/01/2025']) / df_overall_workforce['4/01/2025'])

    overall_row = pd.DataFrame({
        'agency': ['Overall'],
        'compensation_pc': [df_overall_comp_change],
        'workforce_pc': [df_overall_workforce_change]
    })

    result = pd.concat([result, overall_row], ignore_index=True)

    return result
