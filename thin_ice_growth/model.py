import matplotlib.pyplot as plt
import pandas as pd
import numpy as np

def mod_stefan(time_vector,  h_snow, Q_ocean, total_mean_temp, show_model):
    hours = len(time_vector)
    #hours = 30*24  # Length of the simulation
    Tbot = -1.8  # Bottom temperature
    Tsurf = total_mean_temp  # Surface temperature
    h_initial = 0.01  # initial ice thickness

    ###
    # Second, set physical constants
    ###
    L = 334000  # Latent heat of freezing for water [J/kg]
    rho = 970  # density of ice [kg/m^3]
    k_ice = 2.2  # heat conductivity of ice [W/(m K)]
    k_snow = 0.3  # heat conductivity of ice [W/(m K)]
    sec_per_hour = 60 * 60  # seconds per day
    m_to_mm = 1000
    dt = sec_per_hour  # Time step

    h_ice = np.zeros(hours)
    h_ice[0] = h_initial

    for hour in range(1, hours):
        Q_ice = -(Tsurf - Tbot) / (h_ice[hour - 1] / k_ice + h_snow / k_snow)

        Q_net = Q_ice - Q_ocean

        dh_ice = Q_net / (rho * L) * dt

        h_ice[hour] = h_ice[hour - 1] + dh_ice


    # calculate thickness on the final day using the analytical solution
    h_anal = np.sqrt(- 2 * k_ice / (rho * L) * (Tsurf - Tbot)
                       * (np.arange(0, hours + 1)) * sec_per_hour)


    print("Final thickness Numerical model: " + str(round(h_ice[hours - 1], 2)) + " m")
    print("Final thickness Stefan's law:    " + str(round(h_anal[hours - 1], 2)) + " m")


    #print(len(time_vector))
    #print(len(h_ice))
    #print(len(h_anal))
    df_model = pd.DataFrame({'DateTime': time_vector, 'h_ice_num': (h_ice - h_initial) * m_to_mm , 'h_ice_anal': (h_anal[:-1] - h_initial) * m_to_mm}) # Here is some bullshit hidden - see length of h_anal

    if show_model:
        plt.plot(df_model['DateTime'], df_model['h_ice_num'], 'x')
        plt.plot(df_model['DateTime'], df_model['h_ice_anal'])

        plt.xlabel('hours')
        plt.ylabel('Ice thickness [m]')
        plt.legend(['Numerical', 'Analytical'])
        plt.xticks(rotation=45)
        plt.show()


    return df_model



def mod_temp(dfs_TT_avg, time_vector, h_snow_initial,start_snow_time, Q_ocean, show_model):

    hours = len(time_vector)
    Tbot = -1.8  # Bottom temperature
    #Tsurf = dfs_TT_avg['df_CEB2']  # Surface temperature

    if isinstance(dfs_TT_avg, dict):
        Tsurf = dfs_TT_avg['df_CEB2']  # Surface temperature from dictionary
    else:
        Tsurf = dfs_TT_avg['T_stefan'].dropna()


    h_initial = 0.01  # initial ice thickness in meter

    ###
    # Second, set physical constants
    ###
    L = 334000  # Latent heat of freezing for water [J/kg]
    rho = 970  # density of ice [kg/m^3]
    k_ice = 2.2  # heat conductivity of ice [W/(m K)]
    k_snow = 0.3   # heat conductivity of ice [W/(m K)]
    sec_per_hour = 60 * 60  # seconds per day
    m_to_mm = 1000
    dt = sec_per_hour  # Time step

    h_ice = np.zeros(hours)
    h_ice[0] = h_initial

    h_snow = np.zeros(hours)
    for idx, timestamp in enumerate(time_vector):
        if timestamp >= start_snow_time:
            h_snow[idx] = h_snow_initial

    for hour in range(1, hours):

        Q_ice = -(Tsurf[hour - 1] - Tbot) / (h_ice[hour - 1] / k_ice + h_snow[hour - 1] / k_snow)

        Q_net = Q_ice - Q_ocean

        dh_ice = Q_net / (rho * L) * dt

        h_ice[hour] = h_ice[hour - 1] + dh_ice


    print("Final thickness Numerical model: " + str(round(h_ice[hours - 1], 2)) + " m")

    df_model = pd.DataFrame({'DateTime': time_vector, 'h_ice_num': (h_ice - h_initial) * m_to_mm}) # Here is some bullshit hidden - see length of h_anal

    if show_model:
        plt.plot(df_model['DateTime'], df_model['h_ice_num'], 'x')

        plt.xlabel('hours')
        plt.ylabel('Ice thickness [m]')
        plt.legend(['Numerical', 'Analytical'])
        plt.xticks(rotation=45)
        plt.show()


    return df_model


def frazil_ice_growth(Q_net, dt):
    rho_frazil = 950
    L_seaice = 234100
    #L_seaice = 334000

    dh_ice = (Q_net * dt) / (rho_frazil * L_seaice)

    return dh_ice



def mod_temp_frazil(df_radiometer_avg, df_sonic_avg, time_vector, h_snow_initial, start_snow_time, Q_ocean, T_freez, show_model):
    hours = len(time_vector)
    time_vector_df = pd.DataFrame(time_vector, columns=['DateTime'])
    start_time = time_vector_df['DateTime'].iloc[0]
    end_time = time_vector_df['DateTime'].iloc[-1]

    df_radiometer_avg_filtered = df_radiometer_avg.loc[(df_radiometer_avg.index >= start_time) & (df_radiometer_avg.index <= end_time)]

    Tbot = T_freez  # Bottom temperature
    #Tsurf = dfs_TT_avg['df_CEB2']  # Surface temperature

    Tsurf = df_radiometer_avg_filtered['T_stefan']

    h_initial = 0.0  # initial ice thickness in meter

    ###
    # Second, set physical constants
    ###
    L = 334000  # Latent heat of freezing for water [J/kg]
    rho = 970  # density of ice [kg/m^3]
    k_ice = 2.2  # heat conductivity of ice [W/(m K)]
    k_snow = 0.3  # 0.3 heat conductivity of snow [W/(m K)]
    sec_per_hour = 60 * 60  # seconds per day
    m_to_mm = 1000
    dt = sec_per_hour  # Time step

    h_ice = np.zeros(hours)
    h_ice[0] = h_initial

    h_snow = np.zeros(hours)
    for idx, timestamp in enumerate(time_vector):
        if timestamp >= start_snow_time:
            h_snow[idx] = h_snow_initial

    h_ice_limit = 0.01

    T = -(df_sonic_avg['air_temperature'] - Tsurf) * 1.3 * 2e-3 * 1004* df_sonic_avg['wind_speed']


    nofoil = -T + df_radiometer_avg_filtered['N']
    if show_model:
        #plt.plot(-df_radiometer_avg_filtered['N'], label='N')
        #plt.plot(-df_radiometer_avg_filtered['SW_down_Avg'], label='SW_down_Avg')
        #plt.plot(df_radiometer_avg_filtered['SW_up_Avg'], label='SW_up_Avg')
        #plt.plot(-df_radiometer_avg_filtered['LW_down_Avg'], label='LW_down_Avg')
        #plt.plot(df_radiometer_avg_filtered['LW_up_Avg'], label='LW_up_Avg')
        #plt.plot(df_sonic_avg['H'], label = 'H')
        #plt.plot(df_sonic_avg['H_L_sonic'], label='H_L')
        #plt.plot(T, label='T')
        plt.plot(nofoil, label='nofoil')
        plt.legend()
        plt.show()


    for hour in range(1, hours):
        if h_ice[hour - 1] < h_ice_limit:
            sw_down = df_radiometer_avg_filtered['SW_down_Avg'][hour]
            sw_up = df_radiometer_avg_filtered['SW_up_Avg'][hour]
            lw_down = df_radiometer_avg_filtered['LW_down_Avg'][hour]
            lw_up = df_radiometer_avg_filtered['LW_up_Avg'][hour]

            slw_net = -df_radiometer_avg_filtered['N'][hour]
            #take neg since we want ocean to atmos flux

            Q_turb_sonic = df_sonic_avg['H'][hour] + df_sonic_avg['H_L_sonic'][hour]

            Q_net = lw_up + T[hour] - lw_down

            dh_ice = frazil_ice_growth(Q_net, dt)

        else:
            Q_ice = -(Tsurf[hour - 1] - Tbot[hour - 1]) / (h_ice[hour - 1] / k_ice + h_snow[hour -1] / k_snow)
            Q_net = Q_ice - Q_ocean
            dh_ice = Q_net / (rho * L) * dt

        h_ice[hour] = h_ice[hour - 1] + dh_ice


    print("Final thickness Numerical model: " + str(round(h_ice[hours - 1], 2)) + " m")

    df_model = pd.DataFrame({'DateTime': time_vector, 'h_ice_num': (h_ice - h_initial) * m_to_mm}) # Here is some bullshit hidden - see length of h_anal

    if show_model:
        plt.plot(df_model['DateTime'], df_model['h_ice_num'], 'x')

        plt.xlabel('hours')
        plt.ylabel('Ice thickness [m]')
        plt.legend(['Numerical', 'Analytical'])
        plt.xticks(rotation=45)
        plt.show()


    return df_model


def mod_FDD(dfs_TT_12h_avg):
    T_i_values = np.array(dfs_TT_12h_avg['df_CEB2'].values.tolist())

    T_freeze = -1.8  # Freezing temperature, assumed to be 0°C
    # FDD = sum(max(0, T_freeze - Ti) for Ti in T_i_values)
    FDD = np.cumsum(T_freeze - T_i_values)

    # Dictionary to store calculated ice thickness
    h_ice_dict = {}

    time_vector = dfs_TT_12h_avg['df_CEB2'].index.tolist()
    # Iterate over each DataFrame in dfs_TT_12h_avg
    for key, df in dfs_TT_12h_avg.items():
        # Calculate FDD for each DataFrame using daily air temperatures (Temp column)
        # FDD = calculate_FDD(df['Temp'].tolist())

        # Calculate ice thickness (h) using FDD
        h = 1.33 * 10 ** -2 * FDD ** 0.58

        # Store calculated ice thickness in the dictionary
        h_ice_dict[key] = h

    last_timestamp = time_vector[-1]
    next_timestamp = last_timestamp + pd.Timedelta(hours=12)
    time_vector.append(next_timestamp)

    # Insert a 0 before the first value in the values list
    values = h_ice_dict['df_CEB2']
    values = np.insert(values, 0, 0)
    h_ice_dict['df_CEB2'] = values * 1000

    # Create a DataFrame to store the results
    df_model = pd.DataFrame({'DateTime': time_vector, 'h_ice_num': h_ice_dict['df_CEB2']})
    # plt.plot(time_vector, h_ice_dict['df_CEB2']*1000)
    # plt.show()

    return df_model


#### Not working

def mod_radiation_fluxes(df_radiometer_avg, time_vector, h_snow, Q_ocean, show_model):

    hours = len(time_vector)

    time_vector_df = pd.DataFrame(time_vector, columns=['DateTime'])
    start_time = time_vector_df['DateTime'].iloc[0]
    end_time = time_vector_df['DateTime'].iloc[-1]

    df_radiometer_avg_filtered = df_radiometer_avg.loc[(df_radiometer_avg.index >= start_time) & (df_radiometer_avg.index <= end_time)]


    Kelvin = 273.15  # Difference between Kelvin and C
    Tbot = -1.8 + Kelvin  # Bottom temperature
    h_initial = 0.01  # initial ice thickness in meter

    ###
    # Second, set physical constants
    ###
    L = 334000  # Latent heat of freezing for water [J/kg]
    rho = 970  # density of ice [kg/m^3]
    k_ice = 2.2  # heat conductivity of ice [W/(m K)]
    k_snow = 0.3  # heat conductivity of ice [W/(m K)]
    eps_sigma = 0.95 * 5.67e-8 # Constant in Boltzman-law
    sec_per_hour = 60 * 60  # seconds per day
    m_to_mm = 1000
    dt = sec_per_hour  # Time step

    h_ice = np.zeros(hours)
    h_ice[0] = h_initial

    print(df_radiometer_avg_filtered.columns)
    for hour in range(1, hours):
        sw_down = df_radiometer_avg_filtered['SW_down_Avg'][hour]
        sw_up = df_radiometer_avg_filtered['SW_up_Avg'][hour]
        lw_down = df_radiometer_avg_filtered['LW_down_Avg'][hour]
        lw_up = df_radiometer_avg_filtered['LW_up_Avg'][hour]
