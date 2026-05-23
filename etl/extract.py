import pandas as pd
import os


def extract_data(data_path="data/raw/"):
    
    files = [
        "2015.csv",
        "2016.csv",
        "2017.csv",
        "2018.csv",
        "2019.csv"
    ]

    datasets = {}

    for file in files:
        year = file.split(".")[0]

        df = pd.read_csv(os.path.join(data_path, file))

        datasets[year] = df

        print(f"{file} loaded successfully")

    return datasets