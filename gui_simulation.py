import tkinter as tk
from PIL import Image, ImageTk, ImageDraw
import os
from simulation import Simulation

class GuiSimulation:
    def __init__(self, master, board_size, simulation: Simulation, current_simulation_number=1, total_simulations=1, on_simulation_end=None):
        """
       Initializes the GUI for the simulation.
       Parameters:
           master (Tk): The root window or parent widget.
           board_size (int): The size of the board on which the simulation takes place.
           simulation (Simulation): An instance of the Simulation class.
           on_simulation_end (function, optional): Callback function to execute when the simulation ends.
       """
        self.__master = master
        self.__raw_paths = simulation.get_cord_lists()  # Store the raw paths
        self.__board_size = board_size
        self.__simulation = simulation
        self.__step_after_id = None  # Track the scheduling ID for step counting
        self.__master.protocol("WM_DELETE_WINDOW", self.on_close)
        self.__on_simulation_end = on_simulation_end

        self.__current_simulation_number = current_simulation_number
        self.__total_simulations = total_simulations

        self.prepare_simulation()
        self.setup_buttons()
        self.count_steps()  # Initialize step counting
        self.animate_walkers()  # Start the animation
        self.run()



    def run(self) -> None:
        """
        Starts the main event loop of the tkinter interface.
        """
        self.__master.mainloop()

    def prepare_simulation(self) -> None:
        """
        Prepares the simulation by loading walker images, setting up the background, scaling paths for animation based
        on the maximum coordinates encountered, and initializing the canvas where the simulation is displayed.
        """
        # Preload walker images
        self.__walker_images = {}
        self.__base_image_path = os.path.join(os.path.dirname(__file__), 'images')
        for walker in self.__simulation.get_walkers():
            image_path = walker.get_path()
            try:
                walker_image = Image.open(os.path.join(self.__base_image_path, image_path))
                self.__walker_images[walker.get_name()] = ImageTk.PhotoImage(
                    walker_image.resize((60, 60), Image.LANCZOS))  # Resize images to fit your scale
            except IOError:
                print(f"Failed to load image for walker {walker.get_name()} at {image_path}")

        self.__top_frame = tk.Frame(self.__master)
        self.__top_frame.pack(side='top', fill='x')

        self.__simulation_counter_label = tk.Label(self.__top_frame,
                                                   text=f"Simulation {self.__current_simulation_number} / {self.__total_simulations}",
                                                   font=('Helvetica', 14), bg='white', fg='black')
        self.__simulation_counter_label.pack(side='left', padx=10)

        # Count label
        self.__count_label = tk.Label(self.__top_frame, text="", font=('Helvetica', 14), bg='white', fg='black')
        self.__count_label.pack(side='left', fill='x', expand=True)

        # Load the background image
        bg_path = self.__simulation.get_environment().get_background()
        self.__bg_image = Image.open(os.path.join(self.__base_image_path, bg_path))
        self.__bg_photo = ImageTk.PhotoImage(self.__bg_image.resize((self.__board_size, self.__board_size)))

        # Create the canvas with specified dimensions and set the background
        self.__canvas = tk.Canvas(self.__master, width=self.__board_size, height=self.__board_size)
        self.__canvas.pack(fill='both', expand=True)
        self.__canvas.create_image(0, 0, image=self.__bg_photo, anchor='nw', tags='background')

        # Calculate scaling based on the maximum distance in all paths
        self.__max_distance = max(max(abs(x), abs(y)) for path in self.__raw_paths for x, y in path) + 1
        self.__paths = [self.scale_path(path) for path in self.__raw_paths]  # Scale the paths after computing max_distance
        self.__colors = ["red", "green", "blue", "yellow", "orange", "black"]
        self.place_objects_on_canvas()
        self.__current_step = 0
        self.__total_steps = self.__simulation.get_step_num()  # Find the longest path


    def setup_buttons(self) -> None:
        """
        Sets up control buttons such as skip, freeze, and continue, which allow controlling the simulation flow.
        """
        # Skip button
        self.__skip_image = Image.open(os.path.join(self.__base_image_path, "skip.jpg"))
        self.__resized_image = self.__skip_image.resize((80, 25), Image.LANCZOS)  # Resize image
        self.__skip_photo = ImageTk.PhotoImage(self.__resized_image)

        # Create a button with the resized image
        self.__skip_button = tk.Button(self.__top_frame, image=self.__skip_photo, command=self.skip_animation)
        self.__skip_button.pack(side='right')

        # Freeze button
        self.__freeze_button = tk.Button(self.__top_frame, text="Freeze", command=self.freeze_simulation)
        self.__freeze_button.pack(side='left')


        # Continue button (hidden initially)
        self.continue_button = tk.Button(self.__top_frame, text="Continue", command=self.continue_simulation,
                                         state='disabled')
        self.continue_button.pack(side='left')
        self.continue_button.pack_forget()  # Ensure this is called only once after packing to hide it initially.

    def freeze_simulation(self) -> None:
        """Freezes the ongoing simulation by stopping any active animations and counters."""
        if self.__anim_id:
            self.__master.after_cancel(self.__anim_id)
            self.__anim_id = None
        if self.__step_after_id:
            self.__master.after_cancel(self.__step_after_id)  # Cancel the step counting
            self.__step_after_id = None
        self.__freeze_button.pack_forget()
        self.continue_button.pack(side='left')
        self.continue_button.config(state='normal')

    def continue_simulation(self) -> None:
        """"Continues a previously frozen simulation, resuming animations and step counting."""
        if not self.__anim_id:
            self.animate_walkers(self.__current_step)  # Continue animation from the last step
        if not self.__step_after_id:
            self.count_steps()  # Restart step counting
        self.continue_button.pack_forget()
        self.continue_button.config(state='disabled')
        self.__freeze_button.pack(side='left')


    def place_objects_on_canvas(self) -> None:
        """Places graphical representations of simulation objects onto the canvas, appropriately scaled and positioned."""
        center_x, center_y = self.__board_size // 2, self.__board_size // 2  # Center of the canvas

        # Initialize the list to store image references if not already present
        if not hasattr(self, 'object_images'):
            self.object_images = []

        # Scale factor to ensure objects are within canvas
        if self.__max_distance == 0:
            self.__max_distance = 1  # Prevent division by zero
        scale = (self.__board_size / 2) / self.__max_distance

        for obj in self.__simulation.get_environment().get_all_objects():
            image_path = obj.get_path()
            shape_type = obj.get_shape()
            size = obj.get_size()
            x, y = obj.get_position()

            # Adjust coordinates and size based on the scale factor
            scaled_x = (x * scale) + center_x
            scaled_y = center_y - (y * scale)
            scaled_size = size * scale

            # Open the image file and handle potential file-related errors
            try:
                shape_img = Image.open(os.path.join(self.__base_image_path, image_path))
            except IOError:
                print(f"Failed to load image at {image_path}")
                continue  # Skip this object if the image cannot be loaded

            if shape_type == 'circle':
                diameter = int(scaled_size * 2)
                shape_img_resized = shape_img.resize((diameter, diameter), Image.LANCZOS)
                mask = Image.new('L', (diameter, diameter), 0)
                draw = ImageDraw.Draw(mask)
                draw.ellipse((0, 0, diameter - 1, diameter - 1), fill=255)
                shape_img_resized.putalpha(mask)
                shape_photo = ImageTk.PhotoImage(shape_img_resized)
                # Offset by radius to center the circle
                self.__canvas.create_image(scaled_x, scaled_y, image=shape_photo, anchor='center')
            elif shape_type == 'square':
                side_length = int(scaled_size)
                shape_img_resized = shape_img.resize((side_length, side_length), Image.LANCZOS)
                shape_photo = ImageTk.PhotoImage(shape_img_resized)
                # Offset by half the side length to center the square
                self.__canvas.create_image(scaled_x, scaled_y, image=shape_photo, anchor='center')

            # Store the image reference to prevent garbage collection
            self.object_images.append(shape_photo)

    def scale_path(self, path) -> list[tuple]:
        """
       Scales a given path according to the maximum distance encountered in the simulation, for accurate graphical representation.
       Parameters:
           path (list of tuples): The original path coordinates to be scaled.
       Returns:
           list of tuples: Scaled path coordinates.
       """
        scale = (self.__board_size / 2) / self.__max_distance
        return [(self.__board_size / 2 + x * scale, self.__board_size / 2 - y * scale) for x, y in path]

    def animate_walkers(self, index=0) -> None:
        """
        Animates walkers on the canvas. Moves each walker along their path and draws lines to represent their trajectories.
        Parameters:
            index (int): The current step in the animation sequence.
        """
        if not self.__master.winfo_exists():
            return  # Check if the window still exists before proceeding

        walkers = self.__simulation.get_walkers()
        self.__current_step = index

        for i, (path, walker) in enumerate(zip(self.__paths, walkers)):
            if index < len(path):
                x, y = path[index]
                walker_name = walker.get_name()
                image = self.__walker_images.get(walker_name)
                tag = f"walker_{walker_name}_{i}"  # Unique tag based on walker name and index
                if index == 0:
                    self.__canvas.create_image(x, y, image=image, tags=tag, anchor='center')
                else:
                    self.__canvas.coords(tag, x, y)
                if index > 0:
                    prev_x, prev_y = path[index - 1]
                    self.__canvas.create_line(prev_x, prev_y, x, y, fill=self.__colors[i], width=2, tags=tag)

        if index < self.__total_steps - 1:
            self.__anim_id = self.__master.after(10, lambda: self.animate_walkers(index + 1))
        else:
            self.check_simulation_complete()

    def skip_animation(self) -> None:
        """"Skips the current animation to the end, displaying all walkers at their final positions and drawing their complete paths."""
        if self.__anim_id:
            self.__master.after_cancel(self.__anim_id)
            self.__anim_id = None

        # Clear the entire canvas except the background
        self.__canvas.delete("all")
        # Redraw the background
        self.__canvas.create_image(0, 0, image=self.__bg_photo, anchor='nw', tags='background')
        self.place_objects_on_canvas()

        # Redraw each walker at their final position with their path
        for i, (path, walker) in enumerate(zip(self.__paths, self.__simulation.get_walkers())):
            color = self.__colors[i]
            walker_name = walker.get_name()
            image = self.__walker_images.get(walker_name)

            # Draw the path for the walker
            for j in range(1, len(path)):
                x1, y1 = path[j - 1]
                x2, y2 = path[j]
                self.__canvas.create_line(x1, y1, x2, y2, fill=color, width=2)

            # Draw the walker at the final position
            final_x, final_y = path[-1]
            self.__canvas.create_image(final_x, final_y, image=image, anchor='center')

        self.__count_label.config(text="Simulation is overa")
        self.__current_step = self.__total_steps
        self.check_simulation_complete()

    def count_steps(self) -> None:
        """"Updates and displays the current step of the animation in the GUI."""
        if self.__current_step < self.__total_steps:
            self.__count_label.config(text=f"Steps {self.__current_step + 1}/{self.__total_steps}")
            self.__current_step += 1
            # Keep track of the scheduling ID
            self.__step_after_id = self.__master.after(10, self.count_steps)
        else:
            self.__count_label.config(text="Simulation is over")
            self.disable_buttons()
            self.on_close()


    def disable_buttons(self) -> None:
        """"Disables interaction buttons when the simulation is complete, hiding unnecessary UI elements."""
        # Called when simulation ends to disable and hide buttons
        self.__freeze_button.config(state='disabled')
        self.__freeze_button.pack_forget()

        self.continue_button.config(state='disabled')
        self.continue_button.pack_forget()


    def check_simulation_complete(self) -> bool:
        """
        Checks if the simulation has completed all its steps. Optionally calls a callback function if provided.
        Returns:
            bool: True if the simulation is complete, otherwise False.
        """
        if self.__current_step >= self.__total_steps:
            self.__count_label.config(text="Simulation is over")
            self.disable_buttons()
            if self.__on_simulation_end:
                self.__on_simulation_end() # Call the callback if set
            return True
        return False

    def on_close(self) -> None:
        """
        Handles the window close event to ensure that scheduled after() callbacks are cancelled.
        """
        if self.__anim_id:
            self.__master.after_cancel(self.__anim_id)
            self.__anim_id = None
        if self.__step_after_id:
            self.__master.after_cancel(self.__step_after_id)
            self.__step_after_id = None
        self.__master.after(1500, self.__master.destroy)