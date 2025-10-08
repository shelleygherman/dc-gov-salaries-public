import os
import pandas as pd

global DIR 
DIR = "./data/"


def get_data():
    """Read in all csv data and concatenate to single dataframe"""

    df = pd.DataFrame()

    for file in os.listdir(DIR):
        if file.endswith('.csv'):

            file_path = os.path.join(DIR, file)
            data = pd.read_csv(file_path)
            
            df = pd.concat([df, data], ignore_index=True)

        else:
            None

    return df

def get_update_date():
    "Read in lastupdated.txt to get update date."

    file_path = os.path.join(DIR, 'lastupdated.txt')
    with open(file_path, 'r') as file:
        for line in file:
            last_updated = line

    return last_updated
