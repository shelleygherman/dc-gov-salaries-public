import os
import pandas as pd

import boto3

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

def get_all_objects_with_specific_prefix(file_extension='.csv'):
    """Gets all objects in a bucket with a specific prefix and file extension.
    
    Args:
        file_extension (str): Files to filter for.

    Returns:
        All files in a bucket with a prefix and extension.
    """
    session = boto3.session.Session()
    s3 = session.resource('s3')
    bucket = s3.Bucket(name='dc-gov-salaries')
    objs = bucket.objects.all()
    keys = [obj.key for obj in objs if obj.key.endswith(file_extension)]
    return keys

def read_data_from_s3(keys):
    """Reads csv files from s3.
    
    Args:
        key (str): Path to object on AWS S3.
    Returns:
        DataFrame with concatenated data.
    """
    session = boto3.session.Session()
    s3 = session.client('s3')
    

    df = pd.DataFrame()

    for key in keys:
        obj = s3.get_object(Bucket='dc-gov-salaries', Key=key)

        if key.endswith('.csv'):
            data =  pd.read_csv(obj['Body'])
            df = pd.concat([df, data], ignore_index=True)
        else:
            None

    return df

def get_update_date_from_s3(key):
    """Reads txt files from s3.
    
    Args:
        key (str): Path to object on AWS S3.
    Returns:
        String lastupdated date.
    """
    session = boto3.session.Session()
    s3 = session.client('s3')
    obj = s3.get_object(Bucket='dc-gov-salaries', Key=key)
    
    if key.endswith('.txt'):
        byte =  obj['Body'].read()
        lastupdated_string = byte.decode('utf-8')
    else:
        None

    return lastupdated_string



    
