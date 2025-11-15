from tkinter import ttk
from tkinter import *
import random
from spatial_object import SpatialObject, Obstacle, MagicGate, MuddyArea, EnergyBall
from gui_simulation import *
from sim_statistics import *

class DataPage:
    def __init__(self, master, world: str):
        """
        Initializes the DataPage class with a Tkinter master window and a specific world context.

        Args:
        master (Tk): The parent Tkinter window.
        world (str): A string representing the world theme ('Spongebob', 'Pokemon', 'Dragon Ball').

        The constructor sets up the main GUI elements, including background, frames, and interactive components.
        It loads the appropriate environment background and initializes the user interface components for simulation setup.
        """
        self.__master = master
        self.__master.title("Create World")
        self.__master.geometry("800x800")
        self.__master = master
        self.__world = world

        self.__is_window_open = True  # Flag to track if the window is open
        self.__master.protocol("WM_DELETE_WINDOW", self.on_close)  # Handle window close
        # self.setup_ui()  # Setup all UI elements here

        self.__environment = Environment([], [], [], [], self.__world)
        self.__simulations = []

        background_image_path = self.__environment.get_background()  # This should return the file path

        # Load background image using PIL and create a PhotoImage object
        base_image_path = os.path.join(os.path.dirname(__file__), 'images')
        self.__background_image = Image.open(os.path.join(base_image_path, background_image_path))
        self.__background_image = self.__background_image.resize((800, 600), Image.Resampling.LANCZOS)
        self.__background_photo = ImageTk.PhotoImage(self.__background_image)

        # Set the background label with PhotoImage
        self.__background_label = tk.Label(self.__master, image=self.__background_photo)
        self.__background_label.place(x=0, y=0, relwidth=1, relheight=1)

        # Initialize frames
        self.setup_frames()

        # Data structures
        self.initialize_data_structures()

        self.__sim_input = None
        self.__steps_input1 = None
        self.__steps_input2 = None

        # Initialize scripts for UI components
        self.choose_walkers(self.top_frame)
        self.setup_objects(self.bottom_frame)
        self.setup_finalize_button(self.bottom_frame)  # Ensure this is called last in the bottom frame

        self.run()

    def setup_ui(self):
        """
        Sets up additional user interface elements that are not initialized in the constructor.
        This method prepares entry widgets for simulation input and a button for finalizing the simulation setup.
        """
        # Setup UI elements
        self.__sim_input = tk.Entry(self.__master)
        self.__sim_input.pack(side="top", fill="x", padx=10, pady=5)

        # Ensure this button is only set up once
        if not hasattr(self, 'finalize_button'):
            self.finalize_button = tk.Button(self.__master, text="Finalize", command=self.finalize_simulation_data)
            self.finalize_button.pack(side="top", pady=10)

    def on_close(self) -> None:
        """
        Handles the close event of the Tkinter window, ensuring that any necessary cleanup is performed.
        This method updates the window open flag and destroys the master window, effectively closing the application.
        """
        self.__is_window_open = False  # Set flag to False when window is closing
        self.__master.destroy()

    def setup_frames(self) -> None:
        """
        Configures the frames within the master window, including a top frame and a bottom frame, both with transparent backgrounds.
        Background images are applied to these frames to enhance the GUI aesthetics.
        """
        # Top frame with transparent background
        self.top_frame = tk.Frame(self.__master, height=450)
        self.top_frame.pack(side="top", fill="x", expand=False)

        # Apply background to the top frame (this is crucial)
        top_background = tk.Label(self.top_frame, image=self.__background_photo)
        top_background.place(x=0, y=0, relwidth=1, relheight=1)

        # Bottom frame with transparent background
        self.bottom_frame = tk.Frame(self.__master, height=150)
        self.bottom_frame.pack(side="top", fill="x", expand=False)

        # Apply background to the bottom frame (this is crucial)
        bottom_background = tk.Label(self.bottom_frame, image=self.__background_photo)
        bottom_background.place(x=0, y=0, relwidth=1, relheight=1)

    def initialize_data_structures(self) -> None:
        """
        Initializes the data structures used for managing the simulation setup.
        This includes sets for selected characters and moves, dictionaries for buttons and entries, and lists for managing dynamic GUI elements.
        """
        # Initialize all data structures used for the application
        self.__selected_characters = set()
        self.__selected_moves = set()
        self.__checkmarks = {}
        self.__move_buttons = {}
        self.__move_checkmarks = {}
        self.__destination_frames = []
        self.__confirm_buttons = []
        self.__remove_buttons = []
        self.__objects = {i: SpatialObject((0.0, 0.0), 'circle', 1) for i in range(10)}
        self.__description = {i: {'type': '', 'position': (0.0, 0.0), 'shape': '', 'size': 0, 'destination': (0.0, 0.0)}
                              for i in range(10)}
        self.__object_type_comboboxes = {}
        self.__size_entries = {}
        self.__shape_comboboxes = {}
        self.__position_x_entries = {}
        self.__position_y_entries = {}
        self.__destination_entries_x = {}
        self.__destination_entries_y = {}
        self.__error_objects_types = 0
        self.__simulation_data = {}

    def run(self):
        """
       Starts the Tkinter main event loop, making the GUI responsive and ready for user interaction.
       This is typically the last method called in the setup process to display the window and start handling events.
       """
        self.__master.mainloop()

    def create_tooltip(self, widget, text) -> None:
        """
        Creates a tooltip that appears when the user hovers over a specified widget.

        Args:
        widget (tk.Widget): The widget to which the tooltip will be attached.
        text (str): The text displayed in the tooltip.

        This method sets up event bindings for 'Enter' and 'Leave' events to show and hide the tooltip, respectively.
        """
        tipwindow = None

        def showtip(event):
            nonlocal tipwindow
            x, y, cx, cy = widget.bbox("insert")
            x = x + widget.winfo_rootx() + 27
            y = y + cy + widget.winfo_rooty() + 27
            tipwindow = tw = tk.Toplevel(widget)
            tw.wm_overrideredirect(True)
            tw.wm_geometry("+%d+%d" % (x, y))
            tk.Label(tw, text=text, justify=tk.LEFT,
                     background="#ffffe0", relief=tk.SOLID, borderwidth=1,
                     font=("tahoma", "8", "normal")).pack(ipadx=1)

        def hidetip(event):
            nonlocal tipwindow
            tw = tipwindow
            tipwindow = None
            if tw:
                tw.destroy()

        widget.bind('<Enter>', showtip)
        widget.bind('<Leave>', hidetip)

    def handle_combobox_selection(self, event, index) -> None:
        """
        Handles selection changes in the object type comboboxes, updating related UI components accordingly.

        Args:
        event: The event object containing information about the selection change.
        index (int): The index of the combobox in the list, used to identify which set of UI components to update.

        This method adjusts available shapes and displays additional options based on the selected object type.
        """
        selected_type = event.widget.get()
        shape_combobox = self.__shape_comboboxes[index]

        # Update shape options based on selected object type
        if selected_type in ["Magic Gate", "Obstacle", "Mud"]:
            shape_combobox.config(values=['circle', 'square'])
        elif selected_type == "Energy Ball":
            shape_combobox.config(values=['circle'])
            shape_combobox.set('circle')

        if selected_type == "Magic Gate":
            self.__destination_entries_x[index].pack(side="left", padx=(0, 5), pady=5)
            self.__destination_entries_y[index].pack(side="left", padx=(0, 5), pady=5)
        else:
            self.__destination_entries_x[index].pack_forget()
            self.__destination_entries_y[index].pack_forget()

    def is_valid_object(self, index: int) -> bool:
        """
       Validates the object configuration before adding it to the environment.

       Args:
       index (int): The index of the object configuration to validate.

       Returns:
       bool: True if the object configuration is valid and has been successfully added to the environment, False otherwise.

       This method performs various checks including collision checks between the new object and existing objects in the environment.
       """
        object_dict = self.__description[index]
        if object_dict['type'] == 'Magic Gate':
            new_object = MagicGate(object_dict['position'], object_dict['shape'], object_dict['size'],
                                   object_dict['destination'])
        elif object_dict['type'] == 'Obstacle':
            new_object = Obstacle(object_dict['position'], object_dict['shape'], object_dict['size'])
        elif object_dict['type'] == 'Mud':
            new_object = MuddyArea(object_dict['position'], object_dict['shape'], object_dict['size'])
        else:
            new_object = EnergyBall(object_dict['position'], object_dict['shape'], object_dict['size'], self.__world)
        imaginary_object = Obstacle((0, 0), 'square', 2)
        if self.__environment.check_objects_collision(imaginary_object, new_object):
            self.__error_objects_types = 1
            return False
        elif isinstance(new_object, MagicGate) and new_object.intersects(new_object.get_destination()[0],
                                                                         new_object.get_destination()[1]):
            self.__error_objects_types = 2
            return False
        for obj in self.__objects.values():
            if self.__environment.check_objects_collision(new_object, obj):
                self.__error_objects_types = 3
                return False
            elif isinstance(new_object, MagicGate) and isinstance(obj, Obstacle):
                if obj.intersects(new_object.get_destination()[0], new_object.get_destination()[1]):
                    self.__error_objects_types = 4
                    return False
            elif isinstance(new_object, Obstacle) and isinstance(obj, MagicGate):
                if new_object.intersects(obj.get_destination()[0], obj.get_destination()[1]):
                    self.__error_objects_types = 4
                    return False
        self.__objects[index] = new_object
        self.__environment.add_object(new_object)
        return True

    def choose_walkers(self, parent) -> None:
        """
        Sets up the user interface for choosing walkers within the simulation.
        Args:
        parent (tk.Widget): The parent widget where the walker selection UI will be added.
        This method initializes the setup for simulation input and character selection on the provided parent widget.
        """
        # You can directly use the created widgets from the class attributes
        self.add_simulation_input(parent)
        self.character_moves_selection(parent)

    def add_simulation_input(self, parent) -> None:
        """
        Creates and packs widgets for inputting simulation parameters.

        Args:
        parent (tk.Widget): The parent widget where the simulation input widgets will be placed.

        This method sets up user interface elements for entering the number of simulations and the range of steps per simulation.
        """
        sim_frame = tk.Frame(parent)
        sim_frame.pack(side="top", fill="x", pady=(5, 0))

        simulation_frame = tk.Frame(sim_frame)
        simulation_frame.pack(side="top", fill="x", padx=(10, 0))

        sim_label = tk.Label(simulation_frame, text="Add number of simulations: (integer between 1 - 999)",
                             font=('Arial', 10))
        sim_label.pack(side="left")

        self.__sim_input = tk.Entry(simulation_frame, width=10)
        self.__sim_input.pack(side="left", padx=(10, 10))

        steps_frame = tk.Frame(sim_frame)
        steps_frame.pack(side="top", fill="x", padx=(10, 0))

        steps_label = tk.Label(steps_frame, text="Add range of steps per simulation: (integers between 1 - 9999)",
                               font=('Arial', 10))
        steps_label.pack(side="left")

        self.__steps_input1 = tk.Entry(steps_frame, width=10)
        self.__steps_input1.pack(side="left", padx=(10, 5))

        self.__steps_input2 = tk.Entry(steps_frame, width=10)
        self.__steps_input2.pack(side="left", padx=(5, 0))

        # Add a button to randomize inputs
        random_button = tk.Button(simulation_frame, text="Random",
                                  command=lambda: self.randomize_simulation(self.__sim_input, self.__steps_input1,
                                                                            self.__steps_input2))
        random_button.pack(side="right", padx=(5, 0))

    def randomize_simulation(self, sim_input, steps_input1, steps_input2) -> None:
        """
        Creates and arranges widgets for selecting characters within the simulation.
        Args:
        parent (tk.Widget): The parent widget where character selection widgets will be added.
        This method handles the creation of character selection buttons and associates tooltips with move descriptions.
        """
        sim_input.delete(0, tk.END)
        sim_input.insert(0, str(random.randint(1, 999)))
        steps_input1.delete(0, tk.END)
        steps_input1.insert(0, str(random.randint(1, 9999)))
        steps_input2.delete(0, tk.END)
        steps_input2.insert(0, str(random.randint(1, 9999)))

    def character_moves_selection(self, parent) -> None:
        """
        Creates and arranges widgets for selecting characters within the simulation.
        Args:
        parent (tk.Widget): The parent widget where character selection widgets will be added.
        This method handles the creation of character selection buttons and associates tooltips with move descriptions.
        """
        title_frame = tk.Frame(parent)
        title_frame.pack(side="top", fill="x")
        title_label = tk.Label(title_frame, text="Choose your walkers, moves and objects", font=('Arial', 10, 'bold'))
        title_label.pack(side="top")
        top_frame = tk.Frame(parent)
        top_frame.pack(side="top", fill="x", pady=(10, 10))
        move_frame = tk.Frame(parent)
        move_frame.pack(side="top", fill="x", pady=(0, 20))

        if self.__world == 'Spongebob':
            image_paths = {
                "Spongebob": "spongebob.png",
                "Patrick": "patrick.png",
                "Squidward": "squidward.png",
                "Sandy": "sandy.png",
                "Mr.Krabs": "mr_krabs.png",
                "Larry": "larry.png"
            }
        elif self.__world == 'Pokemon':
            image_paths = {"Pikachu": "pikachu.png",
                           "Charmander": "charmander.png",
                           "Bulbasaur": "bulbasaur.png",
                           "Squirtle": "squirtle.png",
                           "Meowth": "meowth.png",
                           "Clefairy": "clefairy.png"}
        else:
            image_paths = {"Songoku": "songoku.png",
                           "Vegeta": "vegeta.png",
                           "Gohan": "gohan.png",
                           "Frieza": "frieza.png",
                           "Piccolo": "piccolo.png",
                           "Majinbuu": "majin_buu.png"}

        base_image_path = os.path.join(os.path.dirname(__file__), 'images')
        for character, path in image_paths.items():
            frame = tk.Frame(top_frame, borderwidth=1)
            frame.pack(side="left", fill="both", expand=True)

            original_image = Image.open(os.path.join(base_image_path, path))
            resized_image = original_image.resize((80, 80), Image.LANCZOS)
            img = ImageTk.PhotoImage(resized_image)
            button = tk.Button(frame, image=img, command=lambda c=character: self.toggle_selection(c))
            button.image = img
            button.pack()

            name_frame = tk.Frame(frame, bg='white')
            name_frame.pack(fill="both", expand=False)

            name_label = tk.Label(name_frame, text=character, font=('Arial', 8, 'bold'), bg='white')
            name_label.pack(side="left", fill='x', padx=20, expand=False)

            checkmark = tk.Label(name_frame, text="V", font=('Arial', 8, 'bold'), fg='green', bg='white')
            self.__checkmarks[character] = checkmark

        move_descriptions = {
            1: "Move 1:\nStep size is 1\nAngel is a random real number between 0-360 degrees",
            2: "Move 2:\nStep size is a random real number between 0.5 to 1.5\nAngel is random real number between"
               " 0-360 degrees",
            3: "Move 3:\nStep size is 1\nAngel is a random natural number between the numbers: 90, 180, 270, 360",
            4: "Move 4:\nStep size is 1\nAngel is uneven probability random choose between the directions: up, down, "
               "right, left and origin (up defined to be 90 degrees)\nThe popular directions have the highest"
               " possibility to be chosen",
            5: "Move 5:\nChoose random walker in the simulation and do 1 step to his location - attraction move\n"
               "If there is only one walker in the simulation, you can't choose this move",
            6: "Move 6:\nChoose random walker in the simulation and do 1 step in the opposite direction to his location"
               " - rejection move\n"
               "If there is only one walker in the simulation, you can't choose this move"
        }
        for i in range(1, 7):
            move = f"Move {i}"
            btn_frame = tk.Frame(move_frame, bg='white', relief="sunken", borderwidth=1)
            btn_frame.pack(side="left", expand=True, fill="both", padx=0, pady=0)
            btn = tk.Button(btn_frame, text=move, command=lambda m=i: self.toggle_move(m))
            btn.pack(fill="both", expand=False)
            self.__move_buttons[i] = btn
            self.create_tooltip(btn, move_descriptions[i])
            checkmark = tk.Label(btn_frame, text="V", font=('Arial', 6, 'bold'), fg='green', bg='white')
            self.__move_checkmarks[i] = checkmark
            checkmark.pack_forget()

    def toggle_selection(self, character_name) -> None:
        """
        Toggles the selection state of a character in the simulation setup.
        Args:
        character_name (str): The name of the character to toggle.
        This method updates the selection status of characters. If a character is already selected, it will be deselected,
        and vice versa. It visually updates the checkmark status near the character's name to reflect this change.
        """
        if character_name in self.__selected_characters:
            self.__selected_characters.remove(character_name)
            self.__checkmarks[character_name].pack_forget()
        else:
            self.__selected_characters.add(character_name)
            self.__checkmarks[character_name].pack(side="top", pady=(0, 0), anchor='ne')

    def toggle_move(self, move) -> None:
        """
        Toggles the selection state of a move in the simulation setup.
        Args:
        move (int): The move number to toggle.
        This method updates the selection status of simulation moves. If a move is already selected, it will be deselected,
        and vice versa. It visually updates the checkmark status on the move button to reflect this change.
        """
        if move in self.__selected_moves:
            self.__selected_moves.remove(move)
            self.__move_buttons[move].config(relief="raised")
            self.__move_checkmarks[move].pack_forget()
        else:
            self.__selected_moves.add(move)
            self.__move_buttons[move].config(relief="sunken")
            self.__move_checkmarks[move].pack()

    def finalize_selection(self) -> None:
        """
        Finalizes the selections of simulations, steps, characters, and moves, and starts the simulation.
        This method validates the inputs for the number of simulations and steps, checks if characters and moves have been
        selected, and handles conditions related to the selection of specific moves when only one character is selected.
        It gathers all configuration data and starts the simulation.
        """
        try:
            num_simulations = int(self.__sim_input.get().strip())
            num_steps1 = int(self.__steps_input1.get().strip())
            num_steps2 = int(self.__steps_input2.get().strip())
            if not (1 <= num_simulations <= 999) or not (1 <= num_steps1 <= 9999) or not (1 <= num_steps2 <= 9999):
                raise ValueError("Inputs must be within the specified ranges.")
        except ValueError as e:
            messagebox.showerror("Input Error", f"Invalid input: {e}")
            return

        if not self.__selected_characters or not self.__selected_moves:
            messagebox.showerror("Selection Error", "Please choose at least one character and one move.")
            return

        allowed_moves_with_one_character = {1, 2, 3, 4}
        if len(self.__selected_characters) == 1 and not self.__selected_moves.issubset(allowed_moves_with_one_character):
            allowed_moves_str = ', '.join(f"Move {m}" for m in sorted(allowed_moves_with_one_character))
            messagebox.showerror("Selection Error",
                                 f"With one character selected, you can only choose from these moves: {allowed_moves_str}.")
            return

        walkers_list = []
        for name in list(self.__selected_characters):
            walkers_list.append(Walker(name))

        number = num_steps1
        if num_steps2 < num_steps1:  # we ignore from the placement of the edges numbers
            num_steps1 = num_steps2
            num_steps2 = number

        moves_list = [str(move) for move in self.__selected_moves]
        self.__simulation_data['Simulations'] = num_simulations
        self.__simulation_data['Steps_range'] = (num_steps1, num_steps2)
        self.__simulation_data['Walkers'] = walkers_list
        self.__simulation_data['Moves'] = moves_list
        self.__simulation_data['Environment'] = self.get_environment()

        self.run_simulation()


    def setup_objects(self, parent) -> None:
        """
        Configures the layout for object settings in the GUI, allowing users to define and configure spatial objects.
        Includes setup for type, size, shape, position, and destination with validation and control for user input.
        """
        # Adding a frame to push everything below down
        spacer_frame = tk.Frame(parent, height=20)  # Adjust height as needed for more space
        spacer_frame.pack(side="top", fill="x")

        main_frame = tk.Frame(parent, bg='', pady=10)  # Add vertical padding
        main_frame.pack(side="top", fill="x", expand=True)

        labels = ["Object Type", "Size", "           Shape", "Position    ",
                  "Destination                            "]
        frames = []
        for label in labels:
            frame = tk.Frame(main_frame, bg='', padx=2)
            frame.pack(side="left", fill="both", expand=True)
            tk.Label(frame, text=label).pack(side="top")
            frames.append(frame)

        main_frame = tk.Frame(parent)
        main_frame.pack(side="top", fill="x", pady=0, padx=15)

        for i in range(10):
            frame = tk.Frame(main_frame)
            frame.pack(side="top", fill="x", expand=True)

            object_type_combobox = ttk.Combobox(frame, values=['Obstacle', 'Magic Gate', 'Mud', 'Energy Ball'],
                                                state='readonly')
            object_type_combobox.pack(side="left")
            object_type_combobox.bind("<<ComboboxSelected>>",
                                      lambda event, idx=i: self.handle_combobox_selection(event, idx))
            self.__object_type_comboboxes[i] = object_type_combobox

            size_combobox = ttk.Combobox(frame, values=list(range(1, 21)), state='readonly')
            size_combobox.pack(side="left")
            self.__size_entries[i] = size_combobox

            shape_combobox = ttk.Combobox(frame, values=['circle', 'square'], state='readonly')
            shape_combobox.pack(side="left")
            self.__shape_comboboxes[i] = shape_combobox

            # Position X Entry
            position_x_entry = tk.Entry(frame, width=5)
            position_x_entry.pack(side="left")
            self.__position_x_entries[i] = position_x_entry  # Store the reference

            # Position Y Entry
            position_y_entry = tk.Entry(frame, width=5)
            position_y_entry.pack(side="left")
            self.__position_y_entries[i] = position_y_entry

            # Destination X Entry
            destination_x = tk.Entry(frame, width=5)
            self.__destination_entries_x[i] = destination_x

            # Destination Y Entry
            destination_y = tk.Entry(frame, width=5)
            self.__destination_entries_y[i] = destination_y

            confirm_button = tk.Button(frame, text="Confirm", command=lambda idx=i: self.confirm_action(idx))
            confirm_button.pack(side="left", padx=10)
            self.__confirm_buttons.append(confirm_button)

            remove_button = tk.Button(frame, text="Remove", command=lambda idx=i: self.remove_action(idx))
            remove_button.pack(side="left", padx=10)
            remove_button.pack_forget()
            self.__remove_buttons.append(remove_button)

            self.__destination_frames.append(frame)

    def confirm_action(self, index) -> None:
        """
        Validates and confirms the input for an object setup. Disables the fields if the input is correct and displays
        appropriate error messages if validations fail.
        """
        object_type = self.__object_type_comboboxes[index].get()
        size = self.__size_entries[index].get()
        position_x = self.__position_x_entries[index].get()
        position_y = self.__position_y_entries[index].get()
        shape = self.__shape_comboboxes[index].get()

        # Check all required fields are filled out and are valid numbers
        try:
            size = int(size)
            position_x = float(position_x)
            position_y = float(position_y)
            if object_type == 'Magic Gate':
                destination_x = self.__destination_entries_x[index].get()
                destination_y = self.__destination_entries_y[index].get()
                destination_x = float(destination_x)
                destination_y = float(destination_y)
                self.__description[index]['destination'] = (destination_x, destination_y)
        except ValueError:
            messagebox.showerror("Input Error", "Please ensure all inputs are numeric and valid.")
            return

        self.__description[index]['type'] = object_type
        self.__description[index]['position'] = (position_x, position_y)
        self.__description[index]['shape'] = shape
        self.__description[index]['size'] = size

        if self.is_valid_object(index):
            self.__object_type_comboboxes[index].config(state='disabled')
            self.__size_entries[index].config(state='disabled')
            self.__shape_comboboxes[index].config(state='disabled')
            self.__position_x_entries[index].config(state='disabled')
            self.__position_y_entries[index].config(state='disabled')
            if 'Magic Gate' in object_type:
                self.__destination_entries_x[index].config(state='disabled')
                self.__destination_entries_y[index].config(state='disabled')
            self.__confirm_buttons[index].config(text="Added", state='disabled')
            self.__remove_buttons[index].pack(side="left", padx=10)
        else:
            if self.__error_objects_types == 1:
                messagebox.showerror("Input Error", "Objects cannot be in a 2X2 square around (0,0) position.")
            elif self.__error_objects_types == 2:
                messagebox.showerror("Input Error", "Magic gate destination cannot be inside himself.")
            elif self.__error_objects_types == 3:
                messagebox.showerror("Input Error", "Objects cannot collide each over.")
            elif self.__error_objects_types == 4:
                messagebox.showerror("Input Error", "Magic Gate destination cannot be inside Obstacle object.")
            self.__error_objects_types = 0

    def remove_action(self, index) -> None:
        """" Enables modification of previously confirmed object settings, allowing users to adjust or correct object details."""
        self.__object_type_comboboxes[index].config(state='readonly')  # Restore state to readonly for comboboxes
        self.__size_entries[index].config(state='normal')
        self.__shape_comboboxes[index].config(state='readonly')
        self.__position_x_entries[index].config(state='normal')
        self.__position_y_entries[index].config(state='normal')
        if 'Magic Gate' in self.__description[index]['type']:
            self.__destination_entries_x[index].config(state='normal')
            self.__destination_entries_y[index].config(state='normal')

        self.__confirm_buttons[index].config(text="Confirm", state='normal')
        self.__remove_buttons[index].pack_forget()
        chosen_object = self.__objects[index]
        self.__objects[index] = SpatialObject((0.0, 0.0), 'circle', 1)
        self.__environment.remove_object(chosen_object)

    def setup_finalize_button(self, parent) -> None:
        """Sets up the finalize button in the GUI which triggers the final processing of all configured settings and data."""
        button_frame = tk.Frame(parent)
        button_frame.pack(side="bottom", fill="x", pady=20)

        # Map button setup, packed to the left
        map_button = tk.Button(button_frame, text="Map", command=self.open_new_window,
                               font=('Helvetica', '12'))  # Larger font size
        map_button.pack(side="left", padx=(10, 10))  # Pack to the left with some padding

        # Frame for centering the finalize button
        center_frame = tk.Frame(button_frame)
        center_frame.pack(side="left", fill="x", expand=True)  # This frame expands to fill the remaining space

        # Finalize button setup, now centered within the center frame
        finalize_button = tk.Button(center_frame, text="Finalize Selection", command=self.finalize_selection)
        finalize_button.pack(side="bottom", expand=False)  # Centering the button by expanding it

    def open_new_window(self) -> None:
        """
        Opens a new window displaying an interactive map with images representing different types of objects
        in the simulation environment.
        """
        new_window = tk.Toplevel(self.__master)
        new_window.title("Map")
        new_window.geometry("400x300")

        title_label = tk.Label(new_window, text="Interactive Map", font=('Helvetica', 12, 'bold'), bg='#69cdf1',
                               fg='black')
        title_label.pack(side='top', fill='x')  # Fill the x-axis to ensure visibility

        # Load and display the background image
        base_image_path = os.path.join(os.path.dirname(__file__), 'images')
        background_image = Image.open(os.path.join(base_image_path, self.__environment.get_background()))
        background_image = background_image.resize((400, 300), Image.LANCZOS)

        background_photo = ImageTk.PhotoImage(background_image)
        background_label = tk.Label(new_window, image=background_photo)
        background_label.place(x=0, y=0, relwidth=1, relheight=1)
        background_label.image = background_photo  # Keep a reference to prevent garbage collection
        background_label.pack()

        # Define positions for the four additional images
        positions1 = [(120, 60), (120, 120), (120, 180), (120, 240)]
        positions2 = [(320, 60), (320, 120), (320, 180)]
        energy_ball = EnergyBall((0, 0), 'circle', 1, self.__world)

        # Define the items and their corresponding image paths
        image_paths = ["wall.png", "magic_gate.png", "mud.png", energy_ball.get_path()]

        # Define captions for the images
        captions1 = ["Circle Obstacle", "Circle Magic Gate", "Circle Mud", "Energy Ball"]
        captions2 = ["Square Obstacle", "Square Magic Gate", "Square Mud"]

        if self.__environment.get_world() == 'Spongebob':
            ball = 'Krabby Patty'
        elif self.__environment.get_world() == 'Pokemon':
            ball = 'PokeBall'
        else:
            ball = 'Dragon Ball'

        descriptions1 = [
            "Brick wall, the walker can't get inside of it or cross it",
            "Magic Gate, entry into its domain launch the walker to another location you decide\nA line will stretch"
            "all the way to the destination, remember the walker don't pass on this line, just change his location",
            "Muddy area, slowing down the walker\nWhile he is in this area, his speed will be a random real number"
            "between 0.1 to 0.5\nThe walker's default speed is 1",
            f"{ball}.\nEnergy ball, gives to the walker 'extra speed' for the 3 next moves.\nNew speed for each move"
            f" will be a random real number between 1.5 to 3.\nThe walker's default speed is 1"
        ]
        descriptions2 = [
            "Brick wall, the walker can't get inside of it or cross it",
            "Magic Gate, entry into its domain launch the walker to another location you decide\nA line will stretch"
            "all the way to the destination, remember the walker don't pass on this line, just change his location",
            "Muddy area, slowing down the walker\nWhile he is in this area, his speed will be a random real number"
            "between 0.1 to 0.5\nThe walker's default speed is 1"
        ]

        # List to hold image references to prevent garbage collection
        self.image_references = []

        # Load, resize, apply circular mask, and display each image with text labels
        for position, path, caption, description in zip(positions1, image_paths, captions1, descriptions1):
            img = Image.open(os.path.join(base_image_path, path))
            img = img.resize((50, 50), Image.LANCZOS)
            mask = Image.new('L', (50, 50), 0)
            draw = ImageDraw.Draw(mask)
            draw.ellipse((0, 0, 50, 50), fill=255)
            img.putalpha(mask)

            # Convert the result to a format suitable for Tkinter
            photo = ImageTk.PhotoImage(img)
            label = tk.Label(new_window, image=photo)
            label.place(x=position[0], y=position[1])
            label.image = photo  # Keep a reference to prevent garbage collection
            self.image_references.append(photo)

            # Create and place a text label
            text_label = tk.Label(new_window, text=caption)
            text_label.place(x=position[0] - 110, y=position[1] + 15)

            # Set up tooltip
            self.create_tooltip(label, description)

        # Display the images from the second list without masks
        for position, path, caption, description in zip(positions2, image_paths[:3], captions2, descriptions2):
            img = Image.open(os.path.join(base_image_path, path))
            img = img.resize((50, 50), Image.LANCZOS)

            # Convert the result to a format suitable for Tkinter
            photo = ImageTk.PhotoImage(img)
            label = tk.Label(new_window, image=photo)
            label.place(x=position[0], y=position[1])
            label.image = photo  # Keep a reference to prevent garbage collection
            self.image_references.append(photo)

            # Create and place a text label
            text_label = tk.Label(new_window, text=caption)
            text_label.place(x=position[0] - 125, y=position[1] + 15)

            # Set up tooltip
            self.create_tooltip(label, description)

    def run_simulation(self) -> None:
        """
    Clears the current GUI, sets up simulations based on the user's input, and runs a GUI representation
    of each simulation.
    """
        for widget in self.__master.winfo_children():
            widget.destroy()
        simulations_num = self.__simulation_data['Simulations']
        step_range = self.__simulation_data['Steps_range']
        walkers_list = self.__simulation_data['Walkers']
        moves_list = self.__simulation_data['Moves']
        environment = self.__simulation_data['Environment']
        for _ in range(simulations_num):
            num_steps = random.randint(step_range[0], step_range[1])
            sim = Simulation(num_steps, walkers_list, moves_list, environment)
            self.__simulations.append(sim)

        for num in range (len(self.__simulations)):
            sim = self.__simulations[num]
            if num == 0:
                app = GuiSimulation(self.__master, 800, sim, 1, len(self.__simulations))
                app.run()
            else:
                root = tk.Tk()
                app = GuiSimulation(root, 800, sim, num + 1, len(self.__simulations))
                app.run()
                root.mainloop()
        sim_statistics = SimStatistics(self.__simulations)
        sim_statistics.export_results()
        sim_statistics.plot_statistics()
        sim_statistics.window.mainloop()

    def get_environment(self) -> Environment:
        """
        Retrieves the current environment configuration for the simulation.
        :return: An Environment object representing the current simulation environment.
        """
        return self.__environment

    def get_data_dict(self) -> dict:
        """
        Returns a dictionary containing the current simulation configuration data.
        :return: A dictionary with simulation parameters and objects.
        """
        return self.__simulation_data