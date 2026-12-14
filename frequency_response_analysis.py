import matplotlib.pyplot as plt
import numpy as np

RESISTOR = 1000 # Ohm
DEVIATION_RES = 0.01 #
CAPACITANCE = 2.2 * 10**(-9)  # Farad
DEVIATION_CAP = 0.05 #

# True for lowpass - False for highpass
LOW_STATUS = False

def return_lists(file_name, x, y, z):
    """
    Returns lists of the x-values, y-values, z_values and names of data
    """
    # Opens the data file 
    with open(file_name) as data_doc:

        # value lists
        x_values = list()
        y_values = list()
        z_values = list()

        # go through the lines of data
        for line in data_doc:
            line_stripped = line.strip()

            # If line is a comment or is blank - skip it
            if line_stripped.startswith('#') or line_stripped == '':
                continue

            # If line starts with a letter - it must be the names 
            if line_stripped[0].isalpha():
                axis_names = line_stripped.split(',')

            # if line starts with a number or '-' - add values to lists
            elif line_stripped[0].isnumeric() or line_stripped[0] == '-':
                values = line_stripped.split(',')
                x_values.append(float(values[x]))
                y_values.append(float(values[y]))
                z_values.append(float(values[z]))

    return x_values, y_values, z_values, axis_names

def theoretical_inteval(x_val_array, r, c, deviation_res, deviation_cap, low_status):
    omega = 2 * np.pi * x_val_array
    r_low = r * (1 - deviation_res)
    r_high = r * (1 + deviation_res)
    c_low = c * (1 - deviation_cap)
    c_high = c * (1 + deviation_cap)


    if low_status:
        low_lin = 1 / np.sqrt(1 + (omega * r_low * c_low) **2 )
        high_lin = 1 / np.sqrt(1 + (omega * r_high * c_high) **2 )

    else:
        low_lin = (omega * r_low * c_low) / np.sqrt(1 + (omega * r_low * c_low) **2 )
        high_lin = (omega * r_high * c_high) / np.sqrt(1 + (omega * r_high * c_high) **2 )


    low_theo_db = 20 * np.log10(low_lin)
    high_theo_db = 20 * np.log10(high_lin)
    return low_theo_db, high_theo_db

def data_plot(file_name, x, y, z):
    """
    Creates arrays of the list returned by return_lists and plots them
    and the cutoff point
    """
    x_list, y_list, z_list, names_list = return_lists(file_name, x, y, z)
    # Create arrays
    x_array = np.array(x_list)
    y_array = np.array(y_list)
    z_array = np.array(z_list)

    # Begin 1. plot
    plt.subplot(2, 1, 1)

    # Therotical interval
    low_array, high_array = theoretical_inteval(x_array, RESISTOR, CAPACITANCE, DEVIATION_RES, DEVIATION_CAP, LOW_STATUS)
    plt.fill_between(x_array, low_array, high_array, color='orange', alpha=0.35, label='Theoretical interval')

    # Experimental values
    plt.plot(x_array, y_array, 'b')

    plt.xscale('log') # makes scale log

    # if point in middle is above first point set increase to true
    increase = True if y_list[len(y_list) // 2] > y_list[0] else False
        
        # cutoff level
    y0 = 20 * np.log10( 1 / np.sqrt(2)) 

        # Finding coordinate for cutoff depending on increasing
    if increase:
        x0 = np.interp(y0, y_array, x_array) 

    else:
        x0 = np.interp(y0, y_array[::-1], x_array[::-1])


        # plots lines (Used AI to help with code for plot lines and point)
    plt.vlines(x0, ymin=min(y_array), ymax=y0,
        colors='red', linestyles='--')

    plt.hlines(y0, xmin=min(x_array), xmax=x0,
        colors='red', linestyles='--')

        # plots the point
    plt.plot(x0, y0, 'ro', label=f'({x0:.2f},{y0:.2f})')

    plt.yticks([0, y0, -10, -20, -30]) # Custom y-ticks

    # Names
    plt.xlabel(names_list[x])
    plt.ylabel(names_list[y])
    if LOW_STATUS: 
        plt.title('Low pass')
    else:
        plt.title('High pass')

    plt.tight_layout()
    
    plt.legend()
    plt.grid()


    # Phase plot - 2. plot
    plt.subplot(2, 1, 2)
    plt.plot(x_array, z_array)
    plt.grid()

    plt.xlabel(names_list[x])
    plt.ylabel(names_list[z])
    
    plt.xscale('log') # makes scale log
    plt.title('Phase')

    if increase:
        z0 = np.interp(x0, x_array, y_array) 

    else:
        z0 = np.interp(x0, x_array[::-1], y_array[::-1])

    if increase:
        plt.yticks(range(0, 91, 15))  # Steps of 15
    else:
        plt.yticks(range(-90, 1, 15))  # Steps of 15


    # phase value at cutoff frequency - (AI is used again to plot lines and point)
    z0 = np.interp(x0, x_array, z_array)

    plt.vlines(
        x0,
        ymin=min(z_array),
        ymax=z0,
        colors='red',
        linestyles='--'
    )

    plt.hlines(z0, xmin=min(x_array), xmax=x0,
            colors='red', linestyles='--')

    plt.plot(x0, z0, 'ro', label=f'({x0:.2f},{z0:.2f})')


    plt.legend()

    plt.tight_layout()

    plt.show()

if __name__ == '__main__':
    if LOW_STATUS:
        data_plot('data/low_pass_phase.csv', 0, 2, 3)
    else:
        data_plot('data/high_pass_phase.csv', 0, 2, 3)