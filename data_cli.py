from walker import Walker
from environment import Environment
from spatial_object import SpatialObject, Obstacle, MagicGate, MuddyArea, EnergyBall
class SimulationCLI:
    """
    Manages the CLI setup for simulations with characters from different worlds.
    Allows user interaction to configure simulation parameters and elements.
    """
    def __init__(self):
        """
        Initializes the CLI_Data class with default settings for worlds, characters,
        moves, objects, and other necessary simulation parameters.
        """
        self.__worlds = {
            1: ("SpongeBob SquarePants",
                ["Spongebob", "Patrick", "Squidward", "Sandy", "Mr.Krabs", "Larry"]),
            2: ("Pokémon", ["Pikachu", "Charmander", "Bulbasaur", "Squirtle", "Meowth", "Clefairy"]),
            3: ("Dragon Ball", ["Songoku", "Vegeta", "Gohan", "Frieza", "Piccolo", "Majin Buu"])
        }
        self.__characters = []
        self.__moves = {1: "Move 1", 2: "Move 2", 3: "Move 3", 4: "Move 4", 5: "Move 5", 6: "Move 6"}
        self.__object_types = ['Obstacle', 'Magic Gate', 'Mud', 'Energy Ball']
        self.__shapes = ['circle', 'square']
        self.__objects = []
        self.__environment = Environment([], [], [], [], '')
        self.__simulations_num = 0
        self.__range_steps = (0, 0)
        self.__chosen_moves = []
        self.__names = []
        self.__walkers = []
        self.__error_objects_types = 0

    def run(self):
        """
        Orchestrates the entire setup process including world selection, character
        selection, moves setup, and object configuration. Guides the user through
        the CLI to set up and confirm the simulation parameters.
        """
        print("Welcome to the Integrated Application CLI")
        self.choose_world()
        num_simulations = self.get_numeric_input("Enter the number of simulations (1-999): ", 1, 999)
        print("Enter the range of steps per simulation (between 1 and 9999):")
        min_steps = self.get_numeric_input("Minimum steps per simulation: ", 1, 9999)
        max_steps = self.get_numeric_input("Maximum steps per simulation: ", min_steps, 9999)
        print("Choose characters by number:")
        selected_characters = self.choose_character()
        selected_moves = self.choose_moves(selected_characters)
        self.setup_objects()

        self.__simulations_num = num_simulations
        self.__range_steps = (min_steps, max_steps)
        self.__chosen_moves = selected_moves
        self.__names = selected_characters
        self.create_walkers_list()

        print("\nSimulation setup complete.")
        print(f"Number of Simulations: {num_simulations}, Step Range: {min_steps} to {max_steps}")
        print("Selected Characters:", ', '.join(selected_characters))
        print("Selected Moves:", ', '.join(selected_moves))
        print("Configured Objects:", self.__environment.objects_attributes_dict())

        # Confirm to proceed or redo setup using numeric options
        print("Setup complete. Choose an option:")
        print("1. Confirm and proceed")
        print("2. Restart setup")
        choice = self.get_numeric_input("Enter your choice (1 or 2): ", 1, 2)
        if choice == 1:
            print("Proceeding with simulation...")
            return self.collect_simulation_data()
        else:
            print("Restarting setup...")
            self.run()  # Recursively start setup again if not confirmed

    def collect_simulation_data(self) -> dict:
        """
        Gathers and packages all relevant data configured during the setup
        process to be used for running the simulations.
        """
        # Placeholder for simulation data collection logic
        return {
            "Simulations": self.__simulations_num,
            "Steps_range": self.__range_steps,
            "Walkers": self.__walkers,
            "Moves": self.__chosen_moves,
            "Environment": self.__environment
        }

    def create_walkers_list(self) -> None:
        """
        Converts the list of character names into walker instances to be used
        in the simulation.
        """
        for name in self.__names:
            self.__walkers.append(Walker(name))

    def choose_world(self) -> None:
        """
        Displays the available worlds to the user and sets the selected world
        along with the corresponding characters.
        """
        print("Select the world for your simulation:")
        for key, (name, _) in self.__worlds.items():
            print(f"{key}. {name}")
        world_choice = self.get_numeric_input("Choose a world (1-3): ", 1, 3)
        self.__characters = self.__worlds[world_choice][1]
        if world_choice == 1:
            self.__environment.set_world('Spongebob')
        elif world_choice == 2:
            self.__environment.set_world('Pokemon')
        else:
            self.__environment.set_world('Dragonball')

    def get_numeric_input(self, prompt, min_val, max_val) -> int:
        """
        Requests a numeric input within a specified range from the user.
        Repeats the request until a valid number is entered.
        """
        while True:
            try:
                value = int(input(prompt))
                if min_val <= value <= max_val:
                    return value
                else:
                    print(f"Please enter a value between {min_val} and {max_val}.")
            except ValueError:
                print("Invalid input; please enter a numeric value.")

    def choose_character(self) -> list:
        """
        Displays a list of characters from the selected world and allows the user
        to choose multiple characters by their indices. The selection is returned as a list of names.
        """
        for index, option in enumerate(self.__characters, start=1):
            print(f"{index}. {option}")
        print("Enter the numbers of your chosen characters (comma separated):")
        while True:
            selected = input()
            try:
                selected_indices = [int(i.strip()) for i in selected.split(',')]
                if all(1 <= index <= len(self.__characters) for index in selected_indices):
                    selected_characters = [self.__characters[index - 1] for index in selected_indices]
                    return selected_characters
                else:
                    print("Invalid selection, please try again using valid character numbers.")
            except ValueError:
                print("Invalid input, please enter numbers only (comma separated if multiple).")

    def choose_moves(self, selected_characters) -> list[str]:
        """
        Presents available moves and allows the user to choose applicable moves,
        considering the number of selected characters for certain moves.
        Returns the chosen moves as a list of strings.
        """
        while True:
            print("Choose moves:")
            for key, value in self.__moves.items():
                print(f"{key}. {value}")
            selected = input("Enter the numbers of the chosen moves (comma separated): ")
            try:
                selected_indices = set(int(i.strip()) for i in selected.split(','))

                # Check for duplicate selections
                if len(selected_indices) != len(selected.split(',')):
                    print("Invalid selection, you cannot choose the same move multiple times.")
                    continue

                # Validate each selected index is within the moves dictionary
                if not all(1 <= i <= len(self.__moves) for i in selected_indices):
                    print("Invalid selection, some moves do not exist. Please try again using valid move numbers.")
                    continue

                # Check for invalid move selections based on the number of characters
                if (5 in selected_indices or 6 in selected_indices) and len(selected_characters) < 2:
                    print("Selecting move 5 or 6 requires at least two characters.")
                    continue

                # If validation passes, return the selected moves as strings
                return [str(i) for i in selected_indices]

            except ValueError:
                print("Invalid input, please enter numbers only.")

    def setup_objects(self) -> None:
        """
        Handles the configuration of various objects in the simulation.
        Users can define object types, positions, shapes, and sizes, adding them to the environment.
        """
        num_objects = self.get_numeric_input("Enter the number of objects to configure (0-10): ", 0, 10)
        i = 0
        while i < num_objects:
            print(f"\nConfiguring object {i + 1}")
            obj_type = self.choose_options("Choose object type", self.__object_types)[0]
            position_x = self.get_float_input("Enter position X as a float: ")
            position_y = self.get_float_input("Enter position Y as a float: ")

            # Set default shape for Energy Ball, ask for shape otherwise
            if obj_type == 'Energy Ball':
                shape = 'circle'
                print("Shape for Energy Ball is set to 'circle' by default.")
            else:
                shape = self.choose_options("Choose shape", self.__shapes)[0]

            size = self.get_numeric_input("Enter size (integer between 1 to 20): ", 1, 20)
            new_object_dict = {'type': obj_type, 'position': (position_x, position_y), 'shape': shape, 'size': size}

            if obj_type == 'Magic Gate':
                print("Enter destination (X, Y) as floats:")
                destination_x = self.get_float_input("Destination X: ")
                destination_y = self.get_float_input("Destination Y: ")
                new_object_dict['destination'] = (destination_x, destination_y)

            new_object = self.make_object(new_object_dict)
            if self.is_valid_object(new_object):
                self.__environment.add_object(new_object)
                self.__objects.append(new_object)
                i += 1  # Increment only if object is valid
            else:
                # Print error messages based on the error type
                if self.__error_objects_types == 1:
                    print("Input Error", "Objects cannot be in a 2X2 square around (0,0) position.")
                elif self.__error_objects_types == 2:
                    print("Input Error", "Magic gate destination cannot be inside himself.")
                elif self.__error_objects_types == 3:
                    print("Input Error", "Objects cannot collide each over.")
                elif self.__error_objects_types == 4:
                    print("Input Error", "Magic Gate destination cannot be inside Obstacle object.")
                self.__error_objects_types = 0
                print("Invalid object configuration. Please try again.")  # Notify the user and repeat the loop

    def get_float_input(self, prompt) -> float:
        """
        Prompts the user to enter a floating-point number and returns it.
        Validates that the input is indeed a float.
        """
        """Utility method to safely parse float inputs."""
        while True:
            input_str = input(prompt)
            try:
                return float(input_str)
            except ValueError:
                print("Invalid input; please enter a valid floating-point number.")
    def make_object(self, object_dict: dict) -> SpatialObject:
        """
        Converts a dictionary description of an object into an object instance.
        The type of object instance depends on the 'type' key in the dictionary.
        """
        obj_type = object_dict['type']
        position = object_dict['position'][0], object_dict['position'][1]
        shape = object_dict['shape']
        size = object_dict['size']
        if obj_type == 'Obstacle':
            new_object = Obstacle(position, shape, size)
        elif obj_type == 'Magic Gate':
            new_object = MagicGate(position, shape, size, object_dict['destination'])
        elif obj_type == 'Mud':
            new_object = MuddyArea(position, shape, size)
        else:
            new_object = EnergyBall(position, shape, size, self.__environment.get_world())
        return new_object


    def is_valid_object(self, new_object) -> bool:
        """
        Checks the validity of an object against the current environment setup.
        Ensures that objects do not overlap and meet specific type constraints.
        """
        imaginary_object = Obstacle((0, 0), 'square', 2)
        if self.__environment.check_objects_collision(imaginary_object, new_object):
            self.__error_objects_types = 1
            return False
        elif isinstance(new_object, MagicGate) and new_object.intersects(new_object.get_destination()[0], new_object.get_destination()[1]):
            self.__error_objects_types = 2
            return False
        for obj in self.__objects:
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
        return True

    def choose_options(self, prompt, options) -> list:
        """
        Displays a list of options specified by 'options' with a preceding prompt,
        and allows the user to choose one of these options by entering its number.
        Repeats the request until a valid number corresponding to an option is entered.
        Returns the selected option in a list.
        Parameters:
            prompt (str): The text to display to the user before showing the options.
            options (list): A list of strings representing the available options.
        Returns:
            list: A list containing the single selected option as its only element.
        """
        print(prompt)
        for index, option in enumerate(options, start=1):
            print(f"{index}. {option}")
        while True:
            selected = input("Enter the number of your choice: ")
            try:
                selected_index = int(selected)
                if 1 <= selected_index <= len(options):
                    return [options[selected_index - 1]]
                else:
                    print("Invalid selection, please try again.")
            except ValueError:
                print("Invalid input, please enter numbers only.")