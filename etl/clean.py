import pandas as pd
import numpy as np



# REMOVE DUPLICATES
def remove_duplicates(df):



    return df.drop_duplicates()

# CLEAN COUNTRY NAMES
def clean_country_names(df):


    if 'country' in df.columns:

        df['country'] = (
            df['country']
            .astype(str)
            .str.strip()
        )

    return df


# CONVERT NUMERIC COLUMNS

def convert_numeric_columns(df, numeric_columns):

    

    for col in numeric_columns:

        if col in df.columns:

            df[col] = pd.to_numeric(
                df[col],
                errors='coerce'
            )

    return df


def handle_missing_values(df, numeric_columns):

    
    for col in numeric_columns:

        if col in df.columns:

            median_value = df[col].median()

            df[col] = df[col].fillna(
                median_value
            )

    return df


# REMOVE NEGATIVE VALUES

def remove_negative_values(df, numeric_columns):

   

    for col in numeric_columns:

        if col in df.columns:

            df = df[df[col] >= 0]

    return df

# REMOVE OUTLIERS

def remove_outliers(df, numeric_columns):


    for col in numeric_columns:

        if col in df.columns:

            q1 = df[col].quantile(0.25)
            q3 = df[col].quantile(0.75)

            iqr = q3 - q1

            lower_bound = q1 - (1.5 * iqr)
            upper_bound = q3 + (1.5 * iqr)

            df = df[
                (df[col] >= lower_bound) &
                (df[col] <= upper_bound)
            ]

    return df


# MAIN CLEANING FUNCTION

def clean_data(df, numeric_columns):


    df = remove_duplicates(df)

    df = clean_country_names(df)

    df = convert_numeric_columns(
        df,
        numeric_columns
    )

    df = handle_missing_values(
        df,
        numeric_columns
    )

    df = remove_negative_values(
        df,
        numeric_columns
    )

    df = remove_outliers(
        df,
        numeric_columns
    )

    return df