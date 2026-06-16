import matplotlib.pyplot as plt


def temp_plot(dfs, dfs_TT, dfs_TT_avg, df_radiometer, df_radiometer_avg, start_time, end_time, temp_max_value, temp_min_value):
    plt.plot(dfs['df_ref']['DateTime'], dfs['df_ref']['Temp'], label='HH_reference', linewidth=1, linestyle='--', marker='o', markersize=5, color='#ff7f0e')
    plt.plot(dfs['df_foil']['DateTime'], dfs['df_foil']['Temp'], label='HH_foil', linewidth=1, linestyle='--', marker='o', markersize=5, color='#1f77b4')

    plt.plot(dfs_TT['df_CEB1']['DateTime'], dfs_TT['df_CEB1']['Temp'], label='TT_foil', linewidth=1, linestyle = '-', color='#1f77b4')
    plt.plot(dfs_TT['df_CEB2']['DateTime'], dfs_TT['df_CEB2']['Temp'], label='TT_reference', linewidth=1, linestyle = '-', color='#ff7f0e')

    plt.plot(dfs_TT_avg['df_CEB1'], label='TT_foil_avg', linewidth=2, linestyle = '-', color='#1f77b4')
    plt.plot(dfs_TT_avg['df_CEB2'], label='TT_reference_avg', linewidth=2, linestyle = '-', color='#ff7f0e')

    plt.plot(df_radiometer['DateTime'], df_radiometer['T_stefan'], label='T_stefan', linewidth=1, linestyle='-.', color='#ff7f0e')
    plt.plot(df_radiometer_avg['T_stefan'], label='T_stefan_avg', linewidth=2.5, linestyle='-.', color='#ff7f0e')

    # Add labels and legend
    plt.xlabel('Time as mm-dd hh')
    plt.ylabel('Temperature in °C')
    plt.title('Temperature over Time')
    plt.legend()


    # Set x-axis limit to show only between start_time and end_time
    plt.xlim(start_time, end_time)
    plt.ylim(temp_max_value, temp_min_value)

    plt.gca().invert_yaxis()

    # Rotate x-axis labels for better readability
    #plt.xticks(rotation=45)
    plt.grid(True)
    #plt.tight_layout()
    plt.savefig('figures/temp.pdf')

    # Show plot
    plt.show()


def temp_plot_one(dfs, dfs_TT, dfs_TT_avg, df_radiometer, df_radiometer_avg, start_time, end_time, temp_max_value,
              temp_min_value):
    plt.plot(dfs['df_ref']['DateTime'], dfs['df_ref']['Temp'], label='HH', linewidth=1, linestyle='--',
             marker='o', markersize=5, color='#2ca02c')

    plt.plot(dfs_TT['df_CEB2']['DateTime'], dfs_TT['df_CEB2']['Temp'], label='TT', linewidth=1, linestyle='-',
             color='#1f77b4')

    plt.plot(dfs_TT_avg['df_CEB2'], label='TT_avg', linewidth=2, linestyle='-', color='#1f77b4')

    plt.plot(df_radiometer['DateTime'], df_radiometer['T_stefan'], label='T_stefan', linewidth=1, linestyle='-.',
             color='#d62728')
    plt.plot(df_radiometer_avg['T_stefan'], label='T_stefan_avg', linewidth=2.5, linestyle='-.', color='#d62728')


    foo = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd', '#8c564b', '#e377c2',
     '#7f7f7f', '#bcbd22', '#17becf']

    # Add labels and legend
    plt.xlabel('Time as mm-dd hh')
    plt.ylabel('Temperature in °C')
    plt.title('Temperature over Time')
    plt.legend()

    # Set x-axis limit to show only between start_time and end_time
    plt.xlim(start_time, end_time)
    plt.ylim(temp_max_value, temp_min_value)

    plt.gca().invert_yaxis()

    # Rotate x-axis labels for better readability
    # plt.xticks(rotation=45)
    plt.grid(True)
    #plt.tight_layout()
    plt.savefig('figures/temp_one.pdf')

    # Show plot
    plt.show()


def temp_plot_two(dfs, dfs_TT, dfs_TT_avg, df_radiometer, df_radiometer_avg, start_time, end_time, temp_max_value, temp_min_value):
    plt.figure(figsize=(8, 4))
    plt.plot(dfs['df_ref']['DateTime'], dfs['df_ref']['Temp'], label='HH_reference', linewidth=1, linestyle='--', marker='o', markersize=5, color='#ff7f0e')

    plt.plot(dfs_TT_avg['df_CEB2'], label='TT_reference', linewidth=2, linestyle='-', color='#ff7f0e')

    plt.plot(df_radiometer_avg['T_stefan'], label='T_stefan', linewidth=2.5, linestyle='--', color='#ff7f0e')

    plt.plot(dfs['df_foil']['DateTime'], dfs['df_foil']['Temp'], label='HH_foil', linewidth=1, linestyle='--', marker='o', markersize=5, color='#1f77b4')

    plt.plot(dfs_TT_avg['df_CEB1'], label='TT_foil', linewidth=2, linestyle = '-', color='#1f77b4')


    # Add labels and legend
    plt.xlabel('Time as mm-dd hh')
    plt.ylabel('Temperature in °C')
    plt.title('Temperature over Time')
    plt.legend()


    # Set x-axis limit to show only between start_time and end_time
    plt.xlim(start_time, end_time)
    plt.ylim(temp_max_value, temp_min_value)

    plt.gca().invert_yaxis()

    # Rotate x-axis labels for better readability
    #plt.xticks(rotation=45)
    plt.grid(True)
    #plt.tight_layout()
    plt.savefig('figures/temp_two.pdf')

    # Show plot
    plt.show()

def thickness_plot(dfs, df_model, h_snow, Q_ocean, name):
    for sheet_name, df in dfs.items():

        # Extracting data
        time_vector = df['DateTime']
        H_ice_values = df['H_ice']

        # Creating the Hovmöller plot
        plt.plot(time_vector, H_ice_values, label=sheet_name, linewidth=2, linestyle = '-', marker='o',markersize=5)

    plt.plot(df_model['DateTime'], df_model['h_ice_num'], 'x', color = 'black', label = 'numerical model')
    if 'h_ice_anal' in df_model.columns:
        plt.plot(df_model['DateTime'], df_model['h_ice_anal'], '--', color='black', label='analytical model')

    # Customize the plot
    plt.xlabel('Time')
    plt.ylabel('Ice Thickness')
    plt.title('Ice Thickness')
    plt.legend()
    plt.grid(True)
    plt.xticks(rotation=45)


    filename = f'figures/{h_snow:.2f}m_{Q_ocean}f_{name}_.pdf'
    plt.tight_layout()
    plt.savefig(filename)
    plt.show()




def model_plot1(dfs, hole_name, df_mod_FDD, df_mod_stefan, df_mod_temp_radiometer, df_mod_temp_frazil, df_radiometer_avg):
    fig, ax1 = plt.subplots(figsize=(10, 6))

    for sheet_name, df in dfs.items():
        if sheet_name == 'df_'+ hole_name:
            # Extracting data
            time_vector = df['DateTime']
            H_ice_values = df['H_ice']
            if hole_name == 'ref':
                hole_name_print = 'Reference Hole'
            if hole_name == 'snow':
                hole_name_print = 'Snow Hole'

            ax1.plot(time_vector, H_ice_values, label=hole_name_print, linewidth=2, linestyle = '-', marker='o',markersize=4, color='#ff7f0e')

    df_mod_stefan.loc[0, 'h_ice_anal'] = 0
    ax1.plot(df_mod_stefan['DateTime'],df_mod_stefan['h_ice_anal'], label='Analytical', linewidth=2, linestyle = '--', marker='None',markersize=2, color='black')
    ax1.plot(df_mod_FDD['DateTime'], df_mod_FDD['h_ice_num'], label='FDD', linewidth=2, linestyle='None', marker='D', markersize=5, color='#2ca02c')
    ax1.plot(df_mod_temp_radiometer['DateTime'], df_mod_temp_radiometer['h_ice_num'], label='Model A', linewidth=2, linestyle='None', marker='x', markersize=5, color='#17becf')
    ax1.plot(df_mod_temp_frazil['DateTime'], df_mod_temp_frazil['h_ice_num'], label='Model B', linewidth=2, linestyle='None', marker='+', markersize=5, color='#d62728')

    foo = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd', '#8c564b', '#e377c2',
     '#7f7f7f', '#bcbd22', '#17becf']
    # Customize the plot
    ax1.set_xlabel('Time as mm-dd hh', fontsize=14)
    ax1.set_ylabel('Ice Thickness in mm',fontsize=14)
    ax1.legend(loc='upper left')

    # Create a secondary y-axis for temperature

    ax2 = ax1.twinx()
    df_radiometer_avg = df_radiometer_avg['T_stefan'].dropna()
    ax2.plot(df_radiometer_avg, color='blue', label='Temperature', linewidth=1)
    ax2.set_ylabel('Temperature in °C', fontsize=14, color='blue')
    ax2.tick_params(axis='y', labelcolor='blue')


    # Combine legends from both axes
    lines, labels = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines + lines2, labels + labels2, loc='upper left', fontsize=12)

    ax1.grid(True)
    plt.xticks(rotation=45)

    filename = f'figures/model1.pdf'
    plt.tight_layout()
    plt.savefig(filename)
    plt.show()



def model_plot2(dfs, hole_name, df_mod_FDD, df_mod_stefan, df_mod_temp_radiometer, df_mod_temp_frazil, df_radiometer_avg):
    plt.figure(figsize=(12, 9))
    for sheet_name, df in dfs.items():
        if sheet_name == 'df_'+ hole_name:
            # Extracting data
            time_vector = df['DateTime']
            H_ice_values = df['H_ice']

            if hole_name == 'ref':
                hole_name_print = 'Reference Hole'
            if hole_name == 'snow':
                hole_name_print = 'Snow Hole'

            plt.plot(time_vector, H_ice_values, label=hole_name_print, linewidth=2, linestyle = '-', marker='o',markersize=4, color='#ff7f0e')
    plt.plot(df_mod_stefan['DateTime'], df_mod_stefan['h_ice_anal'], label='Analytical', linewidth=2, linestyle='--',
             marker='None', markersize=2, color='black')
    plt.plot(df_mod_FDD['DateTime'], df_mod_FDD['h_ice_num'], label='FDD', linewidth=2, linestyle='None', marker='D', markersize=5, color='#2ca02c')
    df_mod_stefan.loc[0, 'h_ice_anal'] = 0
    plt.plot(df_mod_temp_radiometer['DateTime'], df_mod_temp_radiometer['h_ice_num'], label='Model A', linewidth=2, linestyle='None', marker='x', markersize=5, color='#17becf')
    plt.plot(df_mod_temp_frazil['DateTime'], df_mod_temp_frazil['h_ice_num'], label='Model B', linewidth=2, linestyle='None', marker='+', markersize=5, color='#d62728')

    # Customize the plot
    plt.xlabel('Time as mm-dd hh', fontsize=12)
    plt.ylabel('Ice Thickness in mm',fontsize=12)
    #plt.title('Ice Thickness',fontsize=14)
    plt.legend()
    plt.grid(True)
    plt.xticks(rotation=45)


    filename = f'figures/model2.pdf'
    plt.tight_layout()
    plt.savefig(filename)
    plt.show()