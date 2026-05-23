import pandas as pd
from clean import clean_data

# COLUMN STANDARDIZATION

COLUMN_MAPPING = {

    # COUNTRY
    'Country': 'country',
    'Country or region': 'country',

    # TARGET
    'Happiness Score': 'happiness_score',
    'Score': 'happiness_score',

    # GDP
    'Economy (GDP per Capita)': 'gdp',
    'GDP per capita': 'gdp',

    # FAMILY
    'Family': 'family',
    'Social support': 'family',

    # HEALTH
    'Health (Life Expectancy)': 'health',
    'Healthy life expectancy': 'health',

    # FREEDOM
    'Freedom': 'freedom',
    'Freedom to make life choices': 'freedom',

    # CORRUPTION
    'Trust (Government Corruption)': 'corruption',
    'Perceptions of corruption': 'corruption',

    # GENEROSITY
    'Generosity': 'generosity'
}


# REQUIRED FEATURES


FEATURE_COLUMNS = [
    'country',
    'happiness_score',
    'gdp',
    'family',
    'health',
    'freedom',
    'generosity',
    'corruption'
]


NUMERIC_COLUMNS = [
    'happiness_score',
    'gdp',
    'family',
    'health',
    'freedom',
    'generosity',
    'corruption'
]

# STANDARDIZE COLUMNS


def standardize_columns(df):

    

    df = df.rename(columns=COLUMN_MAPPING)

    return df

# SELECT REQUIRED COLUMNS


def select_features(df):

    

    existing_columns = [
        col for col in FEATURE_COLUMNS
        if col in df.columns
    ]

    return df[existing_columns]



# TRANSFORM SINGLE DATAFRAME


def transform_dataframe(df, year):

    # standardize schema
    df = standardize_columns(df)

    # select features
    df = select_features(df)

    # clean dataset
    df = clean_data(
        df,
        NUMERIC_COLUMNS
    )

    # add year
    df['year'] = int(year)

    return df


# TRANSFORM ALL DATASETS


def transform_data(datasets):


    transformed_dfs = []

    for year, df in datasets.items():

        transformed_df = transform_dataframe(
            df,
            year
        )

        transformed_dfs.append(
            transformed_df
        )

        print(f"{year} transformed successfully")

    unified_df = pd.concat(
        transformed_dfs,
        ignore_index=True
    )



# =====================================
# FINAL NULL HANDLING
# =====================================

    numeric_columns = [
        'happiness_score',
        'gdp',
        'family',
        'health',
        'freedom',
        'generosity',
        'corruption'
    ]

    for col in numeric_columns:

        if col in unified_df.columns:

            median_value = unified_df[col].median()

            unified_df[col] = unified_df[col].fillna(
                median_value
            )

    unified_df = unified_df.dropna()
    
    
    return unified_df