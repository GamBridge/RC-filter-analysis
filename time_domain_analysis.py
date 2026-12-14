import matplotlib.pyplot as plt
import numpy as np

RESISTOR = 1000            # Ohms
CAPACITOR = 2.2 * 10**(-9)  # Farad

def return_lists(file_name, x, y, z):
    """
    Returns lists of the x-values, y-values, z_values and names of data
    """
    # Opens the data file 
    data_doc = open(file_name)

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
            print(axis_names)

        # if line starts with a number or '-' - add values to lists
        elif line_stripped[0].isnumeric() or line_stripped[0] == '-':
            values = line_stripped.split(',')
            x_values.append(float(values[x]))
            y_values.append(float(values[y]))
            z_values.append(float(values[z]))

    return x_values, y_values, z_values, axis_names

# New array of the data in interval where something is happening
def array_midder_part(array):
    """
    Creates new array for the data from 2/5 of data to 9/10 of data
    """
    new_array = array[2 * len(array) // 5 : (len(array) * 9 // 10)]
    return new_array


def data_plot(file_name, x, y, z, r, c):
    """
    Creates arrays of the list returned by return_lists and plots them
    """
    x_list, y_list, z_list, names_list = return_lists(file_name, x, y, z)

    # y and z plus 1 - this is done to get "only" positive data
    y_list = [y + 1 for y in y_list]
    z_list = [z + 1 for z in z_list]

    # Create arrays
    x_array = np.array(x_list)
    y_array = np.array(y_list)
    z_array = np.array(z_list)

    x_array = array_midder_part(x_array)
    y_array = array_midder_part(y_array)
    z_array = array_midder_part(z_array)

    # Begin 1. plot
    plt.subplot(2, 1, 1)
    plt.plot(x_array, y_array)

    plt.xlabel(names_list[x])
    plt.ylabel(names_list[y])
    plt.title('Terminal Voltage')

    plt.tight_layout()

    plt.legend()
    plt.grid()


    # Phase plot - 2. plot
    plt.subplot(2, 1, 2)
    plt.plot(x_array, z_array)
    plt.grid()

    ##########################################

    tau1x = r*c

        # Finding y-coordinate for tau1
        # (AI is used to plot lines and point)
    tau1y = np.interp(tau1x, x_array,z_array) 

    plt.vlines(tau1x,
        ymin=min(z_array),
        ymax=tau1y,
        colors='red',
        linestyles='--')

    plt.hlines(tau1y,
           xmin=min(x_array),
           xmax=tau1x,
           colors='red',
           linestyles='--')

    # Draw point
    plt.plot(tau1x,
        tau1y,
        'ro',
        label=rf'$\tau$ = {tau1x:.2e} s, $V_C$={tau1y:.2f} V')


    #################################################

    tau5x = r*c*5

        # Finding y-coordinate for tau1
        # # (AI is used to plot lines and point)
    tau5y = np.interp(tau5x, x_array,z_array) 

    plt.vlines(tau5x,
        ymin=min(z_array),
        ymax=tau5y,
        colors='red',
        linestyles='--')

    plt.hlines(tau5y,
           xmin=min(x_array),
           xmax=tau5x,
           colors='red',
           linestyles='--')

    # Draw point
    plt.plot(tau5x,
        tau5y,
        'ro',
        label=rf'$5\tau$ = {tau5x:.2e} s, $V_C$={tau5y:.4f} V')


    #################################################


    plt.xlabel(names_list[x])
    plt.ylabel(names_list[z])

    
    plt.title('Capacitor Voltage')
    plt.legend()


    plt.tight_layout()

    plt.show()

if __name__ == '__main__':
    data_plot('data/time_analysis_1000ohm_hz500.csv', 0, 1, 2, RESISTOR, CAPACITOR)
