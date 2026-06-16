import matplotlib.pyplot as plt

from fileIO import *
from plot import *
from postprocessing import *
from model import *


# Read data
data_file_path = os.getcwd() + '/' + 'data'
excel_file = find_excel_file(data_file_path)
sheet_names = ['ref', 'fresh', 'snow', 'foil', 'daily_re_open']

filename_radiometer='data/over_openwater.dat'

filename_sonic = "data/casi/Sonic_data_with_fluxes.csv"
filename_met = 'data/casi/Met_data_RH&T_calib_with_fluxes.csv'

dfs = read_excel_to_dataframe(excel_file, sheet_names)
dfs_TT = read_txt_to_dataframe(data_file_path)
df_radiometer = read_radiometer_to_dataframe(filename_radiometer)
df_sonic = read_sonic_excel_to_dataframe(filename_sonic)

# Postprocessing
start_time, end_time, start_time_full, end_time_full, time_vector = get_times(dfs)

T_freeze = get_freezing_temp(dfs, time_vector)
dfs_TT_avg = calculate_hourly_moving_average(dfs_TT)
dfs_TT_avg = filter_dataframe(dfs_TT_avg, start_time_full, end_time_full)

dfs_TT_12h_avg = calculate_12h_mean_averages(dfs_TT)
dfs_TT_12h_avg = filter_dataframe(dfs_TT_12h_avg, start_time_full, end_time_full)
dfs_TT_12h_avg = shift_12h_mean_averages(dfs_TT_12h_avg, start_time_full)
#print(dfs_TT_12h_avg['df_CEB2'].values.tolist())

df_radiometer = calc_albedo_and_net_radiation(df_radiometer)
df_radiometer = clean_albedo(df_radiometer)
df_radiometer = calc_stefan_temp(df_radiometer)
df_radiometer_avg = smooth_df(df_radiometer)
df_radiometer_avg = filter_dataframe(df_radiometer_avg, start_time_full, end_time_full)
total_mean_temp = df_radiometer_avg['T_stefan'].dropna().mean()


df_sonic.loc[0, 'H_L_sonic'] = 0
df_sonic = df_sonic.interpolate()
df_sonic_avg = smooth_df(df_sonic)
df_sonic_avg = df_sonic_avg[start_time_full:end_time_full]


# Some output
print(total_mean_temp)
a = dfs_TT_avg['df_CEB2']
b = df_radiometer_avg['T_stefan'].dropna()
c =  a - b
print(c.mean() )


# Run Model
Q_ocean_real = np.mean([1.688183743, 1.28489666]).round(2)
print(Q_ocean_real)
Q_ocean = 1.49   # Oceanic heat flux [W/m2]
h_snow_initial = 0.075     # Snow thickness in meter
start_snow_time = pd.Timestamp('2024-04-05 17:00:00')

df_mod_FDD = mod_FDD(dfs_TT_12h_avg)
df_mod_stefan = mod_stefan(time_vector, h_snow_initial, Q_ocean, total_mean_temp, show_model=False)
df_mod_temp = mod_temp(dfs_TT_avg, time_vector, h_snow_initial,start_snow_time, Q_ocean, show_model=False)
df_mod_temp_radiometer = mod_temp(df_radiometer_avg, time_vector, h_snow_initial,start_snow_time, Q_ocean, show_model=False)

df_mod_temp_frazil = mod_temp_frazil(df_radiometer_avg, df_sonic_avg, time_vector, h_snow_initial, start_snow_time, Q_ocean, T_freeze, show_model=False)



#df_mod_radiation_fluxes = mod_radiation_fluxes(df_radiometer_avg, time_vector, h_snow_initial, Q_ocean, show_model=False)


# Plot stuff
temp_max_value = 0
temp_min_value = -30


show_plot = False
if show_plot:

    thickness_plot(dfs, df_mod_stefan, h_snow_initial, Q_ocean, 'T1_stefan')
    thickness_plot(dfs, df_mod_temp, h_snow_initial, Q_ocean, 'T2_tt')
    thickness_plot(dfs, df_mod_temp_radiometer, h_snow_initial, Q_ocean, 'T3_LW')
    thickness_plot(dfs, df_mod_temp_frazil, h_snow_initial, Q_ocean, 'T3_LW_frazil')


temp_plot_two(dfs, dfs_TT, dfs_TT_avg, df_radiometer, df_radiometer_avg, start_time, end_time, temp_max_value, temp_min_value)
#temp_plot_one(dfs, dfs_TT, dfs_TT_avg, df_radiometer, df_radiometer_avg, start_time, end_time, temp_max_value, temp_min_value)
#temp_plot(dfs, dfs_TT, dfs_TT_avg, df_radiometer, df_radiometer_avg, start_time, end_time, temp_max_value, temp_min_value)
model_plot1(dfs, 'snow', df_mod_FDD, df_mod_stefan, df_mod_temp_radiometer, df_mod_temp_frazil, df_radiometer_avg)
model_plot2(dfs, 'snow', df_mod_FDD, df_mod_stefan, df_mod_temp_radiometer, df_mod_temp_frazil, df_radiometer_avg)

#not working - fix later
#dfs_interpolated = interpolate_dataframes(dfs)
#thickness_plot(dfs_interpolated)

