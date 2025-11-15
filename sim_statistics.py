import tkinter as tk
from tkinter import filedialog, messagebox, Label
from PIL import Image, ImageTk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.figure import Figure
import numpy as np
import os, math, json
from walker import Walker
from environment import Environment
from simulation import Simulation

class SimStatistics:
    def __init__(self, sim_list: list[Simulation]):
        """
        Initializes the SimStatistics object which manages the display and analysis of simulation data.
        Args:
            sim_list (list[Simulation]): A list of Simulation instances from which data will be analyzed and displayed.
        Attributes:
            __simulations (list[Simulation]): Stores the simulations.
            __current_plot (int): Index of the currently displayed walker or simulation plot.
            window (tk.Tk): Main window of the application.
            __canvas (FigureCanvasTkAgg): Canvas widget for Matplotlib plotting.
            __toolbar (NavigationToolbar2Tk): Toolbar for navigation on the plot canvas.
        """
        self.__simulations = sim_list
        self.__current_plot = 0
        self.window = tk.Tk()
        self.update_window_title()  # Set the title with the first walker's name
        self.__canvas = None
        self.__toolbar = None  # Toolbar for the canvas

        self.setup_buttons()
        self.window.protocol("WM_DELETE_WINDOW", self.close_window)
        self.plot_statistics()  # Create the initial plots

    def out_of_radius_10(self, coordinates: tuple[float, float]) -> bool:
        """
        Determines whether the given coordinates are outside a specified radius from the origin.
        Args:
            coordinates (tuple[float, float]): The x and y coordinates to check.
        Returns:
            bool: True if the coordinates are outside the radius of 10 units from the origin, False otherwise.
        """
        return 10 < math.sqrt(coordinates[0] ** 2 + coordinates[1] ** 2)

    def average_distance_from_origin(self) -> dict:
        """
        Calculates the average distance from the origin for each walker across all simulation runs.
        Returns:
            dict: A dictionary where each key is a walker's name and the value is a list of tuples containing
                  the average distance from the origin and the number of steps for each simulation.
        """
        data_dict = {}
        for walker in self.__simulations[0].get_walkers():
            data_dict[walker.get_name()] = []
        for sim in self.__simulations:
            num_steps = sim.get_step_num()
            for walker in sim.get_walkers():
                total_distance = 0
                coordinates = walker.get_cord_list()
                for (x, y) in coordinates[:num_steps]:
                    total_distance += math.sqrt(x ** 2 + y ** 2)
                average = total_distance / num_steps
                data_dict[walker.get_name()].append((average, num_steps))
        return data_dict

    def average_distance_from_x_axis(self) -> dict:
        """
        Calculates the average distance of each walker from the x-axis across all simulation runs.
        Returns:
            dict: A dictionary where each key is a walker's name and the value is a list of tuples containing
                  the average distance from the x-axis and the number of steps for each simulation.
        """
        data_dict = {}
        for walker in self.__simulations[0].get_walkers():
            data_dict[walker.get_name()] = []
        for sim in self.__simulations:
            num_steps = sim.get_step_num()
            for walker in sim.get_walkers():
                total_distance_x = 0
                coordinates = walker.get_cord_list()
                for (x, _) in coordinates[:num_steps]:
                    total_distance_x += abs(x)
                average = total_distance_x / num_steps
                data_dict[walker.get_name()].append((average, num_steps))
        return data_dict

    def average_distance_from_y_axis(self) -> dict:
        """
        Calculates the average distance of each walker from the y-axis across all simulation runs.
        Returns:
            dict: A dictionary where each key is a walker's name and the value is a list of tuples containing
                  the average distance from the y-axis and the number of steps for each simulation.
        """
        data_dict = {}
        for walker in self.__simulations[0].get_walkers():
            data_dict[walker.get_name()] = []
        for sim in self.__simulations:
            num_steps = sim.get_step_num()
            for walker in sim.get_walkers():
                total_distance_y = 0
                coordinates = walker.get_cord_list()
                for (_, y) in coordinates[:num_steps]:
                    total_distance_y += abs(y)
                average = total_distance_y / num_steps
                data_dict[walker.get_name()].append((average, num_steps))
        return data_dict

    def average_x_crossings(self) -> dict:
        """
        Calculates the average number of times each walker crosses the x-axis in each simulation.
        Returns:
            dict: A dictionary where each key is a walker's name and the value is a list of tuples containing
                  the average number of x-axis crossings and the number of steps for each simulation.
        """
        data_dict = {}
        for walker in self.__simulations[0].get_walkers():
            data_dict[walker.get_name()] = []
        for sim in self.__simulations:
            num_steps = sim.get_step_num()
            for walker in sim.get_walkers():
                crossings = 0
                filtered_cord_list = [cord for cord in walker.get_cord_list() if cord[1] != 0]
                for i in range(len(filtered_cord_list) - 1):
                    if filtered_cord_list[i][1] * filtered_cord_list[i + 1][1] < 0:
                        crossings += 1
                average = crossings / num_steps
                data_dict[walker.get_name()].append((average, num_steps))
        return data_dict

    def average_y_crossings(self) -> dict:
        """
        Calculates the average number of times each walker crosses the y-axis in each simulation.
        Returns:
            dict: A dictionary where each key is a walker's name and the value is a list of tuples containing
                  the average number of y-axis crossings and the number of steps for each simulation.
        """
        data_dict = {}
        for walker in self.__simulations[0].get_walkers():
            data_dict[walker.get_name()] = []
        for sim in self.__simulations:
            num_steps = sim.get_step_num()
            for walker in sim.get_walkers():
                crossings = 0
                filtered_cord_list = [cord for cord in walker.get_cord_list() if cord[0] != 0]
                for i in range(len(filtered_cord_list) - 1):
                    if filtered_cord_list[i][0] * filtered_cord_list[i + 1][0] < 0:
                        crossings += 1
                average = crossings / num_steps
                data_dict[walker.get_name()].append((average, num_steps))
        return data_dict

    def find_first_exit_time(self) -> dict:
        """
        Determines the first time each walker exits a defined radius of 10 units from the origin in each simulation.
        Returns:
            dict: A dictionary where each key is a walker's name and the value is a list of tuples containing
                  the step index at which the walker first exited the radius and the number of steps made
                  in each quadrant until the exit.
        """
        data_dict = {}
        for walker in self.__simulations[0].get_walkers():
            data_dict[walker.get_name()] = []
        for sim in self.__simulations:
            num_steps = sim.get_step_num()
            for walker in sim.get_walkers():
                quadrant_steps = {1: 0, 2: 0, 3: 0, 4: 0}
                coordinates = walker.get_cord_list()
                for index, (x, y) in enumerate(coordinates[:num_steps]):
                    current_quadrant = (
                        1 if x > 0 and y > 0 else
                        2 if x < 0 and y > 0 else
                        3 if x < 0 and y < 0 else
                        4 if x > 0 and y < 0 else
                        None # This should not happen, but it's here for completeness
                    )
                    if current_quadrant:
                        quadrant_steps[current_quadrant] += 1

                    if self.out_of_radius_10((x, y)):
                        data_dict[walker.get_name()].append((index, quadrant_steps))
                        break
                else:
                    # Handle the case where the walker does not exit within the steps given
                    data_dict[walker.get_name()].append("No exit")
        return data_dict


    def steps_within_and_exit_quadrant(self) -> dict:
        """
        Computes the total number of steps each walker takes within a defined radius and identifies the quadrant of exit.
        Returns:
            dict: A dictionary where each key is a walker's name and the value is a list of tuples containing
                  the total steps taken within the radius and the quadrant where the walker exited.
        """
        results_dict = {}
        for walker in self.__simulations[0].get_walkers():
            results_dict[walker.get_name()] = []

        for sim in self.__simulations:
            for walker in sim.get_walkers():
                quadrant_steps = {1: 0, 2: 0, 3: 0, 4: 0}
                total_inside_10_steps = 0
                found_exit = False
                coordinates = walker.get_cord_list()
                num_steps = sim.get_step_num()

                for step, (x, y) in enumerate(coordinates[:num_steps], 1):
                    # Determine the quadrant or special case (origin or axis)
                    if x == 0 and y == 0:
                        current_quadrant = None  # Treat the origin specially if necessary
                    elif x == 0:
                        current_quadrant = None  # y-axis special handling
                    elif y == 0:
                        current_quadrant = None  # x-axis special handling
                    else:
                        current_quadrant = (
                            1 if x > 0 and y > 0 else
                            2 if x < 0 and y > 0 else
                            3 if x < 0 and y < 0 else
                            4 if x > 0 and y < 0 else
                            None
                        )

                    if current_quadrant is not None:
                        quadrant_steps[current_quadrant] += 1

                    if self.out_of_radius_10((x, y)):
                        found_exit = True
                        exit_quadrant = current_quadrant if current_quadrant is not None else None
                        total_inside_10_steps = step - 1  # Adjusting the step count to exclude the exit step
                        break

                if found_exit:
                    results_dict[walker.get_name()].append(
                        (total_inside_10_steps, quadrant_steps.get(exit_quadrant, 0)))
                    # Exclude data when no exit occurs

        return results_dict

    def average_of_all_simulations(self, data_dict: dict) -> dict:
        """
        Calculates the average steps taken within the defined radius from the origin across multiple simulations.

        Args:
            data_dict (dict): A dictionary containing data about steps taken within the radius by each walker.

        Returns:
            dict: A dictionary where each key is a walker's name and the value is the average number of steps taken.
        """
        averages = {}
        for walker, results in data_dict.items():
            total_steps = 0
            exit_counts = 0
            for result in results:
                if isinstance(result, tuple):  # Check if the result is a tuple containing steps and quadrant data
                    steps, quadrant_data = result
                    total_steps += steps
                    exit_counts += 1
                # If the result is "No exit", it's ignored in the count
            if exit_counts > 0:
                averages[walker] = total_steps / exit_counts  # Only average the counts where an exit occurred
            else:
                averages[walker] = None  # If no exits at all, return None
        return averages

    def export_results(self, filename="all_data_summary.json", directory=""):
        """
        Exports collected simulation data to a JSON file.
        Args:
            filename (str): The name of the file to save the results.
            directory (str): The directory path where the file will be saved.
        """
        all_data = {}
        data_functions = [
            (self.average_distance_from_origin, 'average_distance_from_origin'),
            (self.average_distance_from_x_axis, 'average_distance_from_x_axis'),
            (self.average_distance_from_y_axis, 'average_distance_from_y_axis'),
            (self.average_x_crossings, 'average_x_crossings'),
            (self.average_y_crossings, 'average_y_crossings'),
            (self.find_first_exit_time, 'find_first_exit_time')
            # Pass the function without calling it
        ]

        # Collect and verify all data
        for func, name in data_functions:
            func_data = func()  # Call the function here
            print(f"Data from {name}: {func_data}")  # Debugging print
            all_data[name] = self.average_of_all_simulations(func_data)

        # Save all data into a single file
        self.save_data_to_json(all_data, filename, directory)


    def save_data_to_json(self, data, filename, directory) -> None:
        """
    Saves the provided data to a JSON file at the specified location. If the directory does not exist,
    it will be created.
    Args:
        data (dict): The data to be saved in JSON format.
        filename (str): The name of the file to save the data.
        directory (str): The directory path where the file will be saved.
    """
        if directory and not os.path.exists(directory):
            os.makedirs(directory)
        file_path = os.path.join(directory, filename) if directory else filename
        with open(file_path, 'w') as file:
            json.dump(data, file, indent=4)
        print(f"Data saved to {file_path}")

    def plot_statistics(self) -> None:
        """
        Generates and updates the statistical plots for the current walker in the simulation list.
        This method prepares the graphical plots for displaying various walker statistics such as distance from origin,
        axis crossings, and other metrics. It uses matplotlib to create the plots and embeds them into the Tkinter
        interface using a FigureCanvas.
        """
        if self.__canvas:
            self.__canvas.get_tk_widget().destroy()  # Remove the existing canvas
        if self.__toolbar:
            self.__toolbar.destroy()  # Remove the existing toolbar

        # Update the window title to the current walker's name
        walker_name = self.__simulations[0].get_walkers()[self.__current_plot].get_name()
        self.window.title(f"Simulation Plots - {walker_name}")
        self.graphs_images(self.__simulations[0].get_walkers()[self.__current_plot].get_path())

        fig = Figure(figsize=(12, 6), constrained_layout=True)
        axs = fig.subplots(1, 6, gridspec_kw={'wspace': 0.1, 'hspace': 0.1})  # Adjust spacing between plots

        data_functions = [
            self.average_distance_from_origin,
            self.average_distance_from_x_axis,
            self.average_distance_from_y_axis,
            self.average_x_crossings,
            self.average_y_crossings,
            self.steps_within_and_exit_quadrant
        ]
        labels = ['Avg Distance from Origin', 'Avg Distance from X-Axis', 'Avg Distance from Y-Axis',
                  'X-Axis Crossings', 'Y-Axis Crossings', 'Out of Radius 10']

        x_labels = ['Steps', 'Steps', 'Steps', 'Steps', 'Steps', 'Exit Quadrant Steps']
        y_labels = ['Distance', 'Distance from X', 'Distance from Y', 'X Crossings', 'Y Crossings',
                    'Inside Circle Steps']

        # Generate and plot data for each graph
        for ax, func, title, x_label, y_label in zip(axs, data_functions, labels, x_labels, y_labels):
            data = func()
            steps = [num_steps for _, num_steps in data[walker_name]]
            values = [value for value, _ in data[walker_name]]
            ax.plot(steps, values, linewidth=2)
            ax.set_title(title, fontsize=8)
            ax.set_xlabel(x_label, labelpad=5, fontsize=8)
            ax.set_ylabel(y_label, labelpad=5, fontsize=8)



        self.__canvas = FigureCanvasTkAgg(fig, master=self.window)
        self.__canvas.draw()
        self.__toolbar = NavigationToolbar2Tk(self.__canvas, self.window)
        self.__toolbar.update()
        self.__canvas.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)

    def update_window_title(self) -> None:
        """"Updates the main window title to reflect the current walker's name."""
        walker_name = self.__simulations[0].get_walkers()[self.__current_plot].get_name()
        self.window.title(f"Simulation Plots - {walker_name}")

    def graphs_images(self, path: str) -> None:
        """
        Loads and displays an image related to the current walker in the Tkinter window.
        Args:
            path (str): Path to the walker's image.
        """
        image_path = path  # Example path generation
        base_image_path = os.path.join(os.path.dirname(__file__), 'images')
        pil_image = Image.open(os.path.join(base_image_path, image_path))
        pil_image = pil_image.resize((100, 100), Image.LANCZOS)  # Resize image
        tk_image = ImageTk.PhotoImage(pil_image)
        if hasattr(self, 'footer_image_label'):
            self.footer_image_label.config(image=tk_image)
            self.footer_image_label.image = tk_image  # Update the reference
        else:
            self.footer_image_label = Label(self.control_frame, image=tk_image)
            self.footer_image_label.image = tk_image  # Keep a reference!
            self.footer_image_label.pack(side=tk.LEFT, expand=True, fill=tk.X)  # Place image at the bottom left

    def setup_buttons(self) -> None:
        """"Sets up navigation and control buttons within the Tkinter window."""
        nav_frame = tk.Frame(self.window)
        nav_frame.pack(side=tk.TOP, fill=tk.X)
        tk.Button(nav_frame, text="Previous", command=self.prev_walker).pack(side=tk.LEFT)
        tk.Button(nav_frame, text="Next", command=self.next_walker).pack(side=tk.RIGHT)

        # Frame for control buttons
        self.control_frame = tk.Frame(self.window)
        self.control_frame.pack(side=tk.BOTTOM, fill=tk.X)
        tk.Button(self.control_frame, text="Save Plot", command=self.save_plot).pack(side=tk.LEFT)
        tk.Button(self.control_frame, text="Close", command=self.close_window).pack(side=tk.LEFT)

        # Load initial image for the first walker
        initial_path = self.__simulations[0].get_walkers()[self.__current_plot].get_path()
        self.graphs_images(initial_path)

    def save_plot(self) -> None:
        """
        Opens a file dialog allowing the user to save the current plot as an image file.

        The method allows saving the image in various formats including PNG and JPEG. It confirms the save
        operation with a message box.
        """
        file_path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG files", "*.png"), ("JPEG files", "*.jpg"), ("All files", "*.*")],
            title="Save Plot As"
        )
        if file_path:
            self.__canvas.figure.savefig(file_path)
            messagebox.showinfo("Save Plot", f"Plot saved successfully at {file_path}")

    def next_walker(self) -> None:
        """
        Navigates to the next walker's data in the list, updating the plots accordingly. If the current walker
        is the last one in the list, it displays a message indicating there are no more walkers to display.
        """
        if self.__current_plot < len(self.__simulations[0].get_walkers()) - 1:
            self.__current_plot += 1
        else:
            messagebox.showinfo("End of Line", "No more walkers to display.")
        self.plot_statistics()

    def prev_walker(self) -> None:
        """
        Navigates to the previous walker's data in the list, updating the plots accordingly. If the current walker
        is the first one in the list, it displays a message indicating there are no previous walkers to display.
        """
        if self.__current_plot > 0:
            self.__current_plot -= 1
        else:
            messagebox.showinfo("Start of Line", "This is the first walker.")
        self.plot_statistics()

    def close_window(self) -> None:
        """"Closes the graphical user interface window, ensuring a clean closure of the application."""
        self.window.destroy()  # Ensure clean closure