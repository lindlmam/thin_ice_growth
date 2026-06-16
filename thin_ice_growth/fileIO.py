import os
import pandas as pd

def find_excel_file(directory):
    for root, dirs, files in os.walk(directory):
        for file in files:
            if file.endswith(".xlsx") or file.endswith(".xls"):
                excel_file_path = os.path.join(root, file)
                filename = os.path.basename(excel_file_path)
                print("Excel file found:", filename)
            else:
                print("No Excel file found in the current directory.")
    return excel_file_path


def read_excel_to_dataframe(excel_file, sheet_names):
    dfs = {}

    for sheet_name in sheet_names:

        # Read the sheet into a DataFrame
        df = pd.read_excel(excel_file, sheet_name=sheet_name)

        # Extract the first six columns
        df = df.iloc[:, :6]

        # Rename columns to match the specified format
        df.columns = ['Date', 'UTC', 'Temp', 'H_ice', 'Salinity', 'Observer']

        df['DateTime'] = pd.to_datetime(df['Date'].astype(str) + ' ' + df['UTC'].astype(str), format='%d.%m.%Y %H:%M:%S')

        # Store the DataFrame in the dictionary with the desired name
        dfs[f'df_{sheet_name}'] = df

    return dfs







def read_txt_to_dataframe(txt_directory):
    dfs = {}
    for file in os.listdir(txt_directory):
        if file.endswith(".txt"):
            file_path = os.path.join(txt_directory, file)

            separator_pattern = r'\s+|\t+'


            df = pd.read_csv(file_path, header=None, skiprows=5, names=['drop','Date','Month','Year','Time','Temp','Unit'], sep=separator_pattern, engine='python')
            df.drop(columns=['drop'], inplace=True)

            df['DateTime'] = pd.to_datetime(df['Date'].astype(str) +'.4.'+df['Year'].astype(str) + ' ' + df['Time'].astype(str), format='%d.%m.%Y %H:%M:%S')

            dfs[f'df_{file.split("_")[0]}'] = df

    return dfs




def read_radiometer_to_dataframe(filename_radiometer):

    column_names = ["TIMESTAMP", "RECORD", "BattV", "Panel_temperature", "SW_up_Avg", "SW_down_Avg", "LW_up_Avg",
                    "LW_down_Avg", "CNR1_T_degC_Avg"]

    df = pd.read_csv(filename_radiometer, skiprows=4, names=column_names)

    df.rename(columns={'TIMESTAMP': 'DateTime'}, inplace=True)

    df['DateTime'] = pd.to_datetime(df['DateTime'])

    df['DateTime'] = df['DateTime'].dt.strftime('%m.%d.%Y %H:%M:%S')

    return df



def read_sonic_excel_to_dataframe(filename_sonic):

    columns_of_interest = ['TIMESTAMP', 'H', 'H_L_sonic', 'air_temperature', 'wind_speed']
    df = pd.read_csv(filename_sonic, usecols=columns_of_interest)
    df = df.rename(columns={'TIMESTAMP': 'DateTime'})

    df['DateTime'] = pd.to_datetime(df['DateTime'])
    df['DateTime'] = df['DateTime'].dt.strftime('%m.%d.%Y %H:%M:%S')

    df['air_temperature'] = df['air_temperature']  - 273.15

    return df



def read_met_excel_to_dataframe(filename_met):

    columns_of_interest = ['TIMESTAMP', 'H', 'H_L_sonic', 'air_temperature', 'wind_speed']
    df = pd.read_csv(filename_met, usecols=columns_of_interest)
    df = df.rename(columns={'TIMESTAMP': 'DateTime'})

    df['DateTime'] = pd.to_datetime(df['DateTime'])

    df['DateTime'] = df['DateTime'].dt.strftime('%m.%d.%Y %H:%M:%S')

    return df
