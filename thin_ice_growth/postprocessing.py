from scipy.interpolate import UnivariateSpline
from datetime import datetime, timedelta
import pandas as pd
import numpy as np


def get_times(dfs):
    # Initialize start_time and end_time with None
    start_time = None
    end_time = None

    # Iterate over each dataframe to find the earliest and latest DateTime values
    for df_name, df in dfs.items():
        if not df.empty:
            if start_time is None or df['DateTime'].min() < start_time:
                start_time = df['DateTime'].min()
            if end_time is None or df['DateTime'].max() > end_time:
                end_time = df['DateTime'].max()

    print("Earliest DateTime:", start_time)
    print("Latest DateTime:", end_time)

    start_time_full = start_time.replace(minute=0, second=0, microsecond=0)
    end_time_full = end_time.replace(minute=0, second=0, microsecond=0) + timedelta(hours=1)

    print(start_time_full)
    print(end_time_full)

    time_vector = []
    current_time = start_time_full
    while current_time <= end_time_full:
        time_vector.append(current_time)
        current_time += timedelta(hours=1)

    return start_time, end_time, start_time_full, end_time_full, time_vector


# Define a function to interpolate dataframe columns
# Define a function to interpolate dataframe columns
def interpolate_dataframes(dfs):
    # Define a new dictionary to store interpolated dataframes
    dfs_interpolated = {}

    # Interpolate each dataframe in the original dictionary
    for key, df in dfs.items():
        # Convert 'DateTime' column to datetime if it's not already
        if 'DateTime' in df.columns and isinstance(df['DateTime'].iloc[0], str):
            df['DateTime'] = pd.to_datetime(df['DateTime'])

        # Set 'DateTime' column as index
        df.set_index('DateTime', inplace=True)

        df_interpolated = df.resample('10T').interpolate(method='linear')

        # Store the interpolated dataframe in the new dictionary
        dfs_interpolated[key] = df_interpolated
        dfs_interpolated[key] = dfs_interpolated[key].reset_index()
    return dfs_interpolated


def calculate_hourly_moving_average(dfs_TT):
    dfs_TT_avg = dfs_TT.copy()

    # Function to calculate hourly moving average
    def hourly_moving_average(df):
        # Convert 'DateTime' column to datetime if it's not already
        df['DateTime'] = pd.to_datetime(df['DateTime'])
        # Calculate hourly moving average
        hourly_avg = df.set_index('DateTime').resample('1H')['Temp'].mean().rolling(window=1).mean()
        return hourly_avg

    # Dictionary to store hourly moving averages
    hourly_moving_avg_dict = {}

    # Calculate hourly moving average for each DataFrame
    for key, df in dfs_TT_avg.items():
        hourly_moving_avg_dict[key] = hourly_moving_average(df)

    return hourly_moving_avg_dict


def filter_dataframe(dfs, start_time_full, end_time_full):
    for key, df in dfs.items():
        # Filter DataFrame based on start and end times
        dfs[key] = df.loc[(df.index >= start_time_full) & (df.index <= end_time_full)]
    return dfs


def calc_albedo_and_net_radiation(df):
    df['albedo'] = df['SW_up_Avg'] / df['SW_down_Avg']
    df['N'] = -df['SW_up_Avg'] - df['LW_up_Avg'] + df['LW_down_Avg'] + df['SW_down_Avg']
    return df


def calc_stefan_temp(df):
    sigma = 5.67e-8  # W/m²/K^4
    kelvin_to_celsius = 273.15
    eps = 0.98

    df['T_stefan'] = np.sqrt(np.sqrt(df['LW_up_Avg'] / (sigma * eps))) - kelvin_to_celsius
    return df


def clean_albedo(df):
    df['albedo'] = df['albedo'].where(df['SW_down_Avg'] >= 70, other=pd.NA)
    df['albedo'] = df['albedo'].where(df['albedo'] < 0.4, other=pd.NA)
    return df


def smooth_df(df_radiometer):

    df_radiometer['DateTime'] = pd.to_datetime(df_radiometer['DateTime'])
    df_radiometer = df_radiometer.set_index('DateTime')
    df_radiometer_avg = df_radiometer.resample('1H').mean()
    df_radiometer_avg = df_radiometer_avg.rolling(window=1).mean()
    return df_radiometer_avg




def calculate_12h_mean_averages(dfs_TT):
    dfs_TT_avg_12h = dfs_TT.copy()

    # Function to calculate 12-hour averages
    def calculate_12h_average(df):
        # Convert 'DateTime' column to datetime if it's not already
        df['DateTime'] = pd.to_datetime(df['DateTime'])
        # Resample data to 12-hour intervals and calculate mean
        hourly_avg = df.set_index('DateTime').resample('12H')['Temp'].mean()
        return hourly_avg

    # Dictionary to store 12-hour averages
    twelve_hour_avg_dict = {}

    # Calculate 12-hour averages for each DataFrame
    for key, df in dfs_TT_avg_12h.items():
        twelve_hour_avg_dict[key] = calculate_12h_average(df)

    return twelve_hour_avg_dict


def shift_12h_mean_averages(dfs_TT_12h_avg, start_time_full):

    start_time_full = pd.to_datetime(start_time_full)

    # Loop through each DataFrame in the dictionary and shift its DateTime index
    for key, df in dfs_TT_12h_avg.items():
        # Calculate the time difference between the current DateTime index and start_time_full
        time_difference = start_time_full - df.index[0]

        # Shift the DateTime index by adding the time difference to each DateTime value
        df.index = df.index + time_difference

        # Update the DataFrame in the dictionary
        dfs_TT_12h_avg[key] = df

    return dfs_TT_12h_avg



def get_freezing_temp(dfs, time_vector):
    import pandas as pd

    df_ref = dfs['df_ref']

    df_ref['DateTime'] = pd.to_datetime(df_ref['DateTime'])
    df_ref.set_index('DateTime', inplace=True)
    resampled_salinity = df_ref['Salinity'].resample('H').interpolate(method='linear')
    merged_df = pd.DataFrame({'Salinity': resampled_salinity}, index=time_vector)

    df_ref.index = df_ref.index.round('H')

    merged_df.reset_index(inplace=True)
    merged_df.rename(columns={'index': 'DateTime'}, inplace=True)

    df_ref.reset_index(inplace=True)
    df_ref.rename(columns={'index': 'DateTime'}, inplace=True)

    for index, row in merged_df.iterrows():
        if row['DateTime'] in df_ref['DateTime'].values:
            merged_df.loc[index, 'Salinity'] = df_ref.loc[df_ref['DateTime'] == row['DateTime'], 'Salinity'].iloc[0]

    merged_df.loc[0, 'Salinity'] = merged_df.loc[1, 'Salinity']

    merged_df['DateTime'] = pd.to_datetime(merged_df['DateTime'])
    merged_df['Salinity'] = merged_df['Salinity'].interpolate()

    #kf = 1.853  # The Kf for water is 1.853 K kg mol−1:  Aylward, Gordon; Findlay, Tristan (2002), SI Chemical Data (5 ed.), Sweden: John Wiley & Sons, p. 202, ISBN 0-470-80044-5
    #molmass = 74.5513 #MOlar mass of KCl (Porassium Chloride) The composition of Standard Seawater and the definition of the Reference-Composition Salinity Scale
    #m = df_ref['Salinity'] / molmass

    S = merged_df['Salinity']
    T_freez = -0.0137 -0.051990 * S - 0.00007725 * S**2 #https://elischolar.library.yale.edu/journal_of_marine_research/1290/
    return T_freez
