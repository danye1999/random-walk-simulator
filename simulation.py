import random, math, time, copy
from walker import Walker
from environment import Environment

class Simulation:
    def __init__(self, steps_num: int, walkers_list: list[Walker], moves_list: list[str], environment: Environment):
        """
        Initializes a new simulation with a set number of steps, a list of walkers, possible moves, and the environment.
        Args:
            steps_num (int): The total number of steps the simulation will run.
            walkers_list (list[Walker]): A list of Walker objects participating in the simulation.
            moves_list (list[str]): A list of possible moves (represented as strings) that walkers can execute.
            environment (Environment): The environment in which the simulation occurs, containing spatial objects.
        Attributes:
            __walkers (list[Walker]): Deep copy of the list of walkers to prevent modifications to original objects.
            __steps (int): The number of steps the simulation will execute.
            __moves (list[str]): The list of possible moves.
            __start_time (float): Record of the Unix time at simulation start.
            __environment (Environment): The simulation's environment.
            __stuck_counter (int): Counter to manage how often walkers are stuck and unable to move.
        """
        self.__walkers = copy.deepcopy(walkers_list)
        self.__steps = steps_num
        self.__moves = moves_list
        self.__start_time = time.time()
        self.__environment = environment
        self.initial_lists()
        self.run()

    def initial_lists(self) -> None:
        """"Initializes or resets the walkers' coordinates lists at the beginning of the simulation."""
        for walker in self.__walkers:
            walker.calibrate_cord_list()

    def inside_magic_gate(self, walker: Walker) -> bool:
        for gate in self.__environment.get_gates():
            if gate.intersects(walker.get_position()[0], walker.get_position()[1]):
                return True
        return False


    def is_valid_move(self, walker: Walker, target_loc: tuple[float, float]) -> bool:
        """
        Determines if a proposed move for a walker is valid within the current environment.
        Args:
            walker (Walker): The walker attempting the move.
            target_loc (tuple[float, float]): The target coordinates of the proposed move.
        Returns:
            bool: True if the move is valid (no collisions or blocked paths); False otherwise.
        """
        if self.inside_magic_gate(walker):
            return True
        x1, y1 = walker.get_position()
        x2, y2 = target_loc
        for obs in self.__environment.get_obstacles():
            if obs.intersects(x2, y2):
                return False
            elif self.__environment.line_intersects_shape((x1, y1), (x2, y2), obs):
                return False
        return True


    def handle_special_areas(self, walker: Walker, current_time: time) -> None:
        """
        Handles interactions with special spatial objects like gates, muddy areas, or energy balls.

        Args:
            walker (Walker): The walker to check for interactions with special areas.
            current_time (time): The current time stamp in the simulation.
        """
        current_position = walker.get_position()
        for gate in self.__environment.get_gates():
            if gate.intersects(current_position[0], current_position[1]):
                x1, y1 = current_position[0], current_position[1]
                x2, y2 = gate.get_destination()
                angle_radians = math.atan2(y2 - y1, x2 - x1)
                angle_degrees = math.degrees(angle_radians)
                walker.move((x2, y2), angle_degrees, current_time)
                return None
        for muddy in self.__environment.get_muddy_areas():
            if muddy.intersects(current_position[0], current_position[1]):
                walker.set_speed(muddy.get_new_speed())
                return None
            elif walker.get_duration() == 0:
                walker.set_speed(1)
        for ball in self.__environment.get_energy_balls():
            if ball.intersects(current_position[0], current_position[1]):
                walker.set_speed(ball.get_new_speed(), 3)
                return None
            elif walker.get_duration() != 0:
                walker.decrease_speed_duration()

    def single_turn(self, current_time: time):
        current_move = random.choice(self.__moves)
        x, y = 0, 0
        for walker in self.__walkers:
            if current_move == '5' or current_move == '6':
                target_walker = random.choice(self.__walkers)
                while target_walker == walker:
                    target_walker = random.choice(self.__walkers)
                x, y = target_walker.get_position()
            target_loc, angel = walker.target_location(current_move, x, y)
            while not self.is_valid_move(walker, target_loc) and walker.get_stuck_counter() != 10:
                walker.update_stuck_counter()
                current_move = random.choice(self.__moves)
                if current_move == '5' or current_move == '6':
                    target_walker = random.choice(self.__walkers)
                    while target_walker == walker:
                        target_walker = random.choice(self.__walkers)
                    x, y = target_walker.get_position()
                target_loc, angel = walker.target_location(current_move, x, y)
            if walker.get_stuck_counter() == 10:
                angel_rad = math.atan2(y, x)
                angel_deg = math.degrees(angel_rad)
                walker.move((0, 0), angel_deg, current_time)
            else:
                walker.move(target_loc, angel, current_time)
                self.handle_special_areas(walker, current_time)
            walker.set_stuck_counter(0)

    def run(self):
        """"Runs the simulation for the specified number of steps."""
        start_time = time.time()
        for step in range(self.__steps):
            current_time = time.time() - start_time
            self.single_turn(current_time)


    def get_walkers(self) -> list[Walker]:
        """
        Retrieves the list of all walkers currently participating in the simulation.
        Returns:
            list[Walker]: A list of Walker objects.
        """
        return self.__walkers

    def get_cord_lists(self) -> list[str]:
        """
        Retrieves the lists of coordinates for each walker in the simulation.

        Returns:
            list[list[tuple[float, float]]]: A list of lists, where each sublist contains tuples representing
                                             the coordinates (x, y) of a walker's path.
        """
        return [walker.get_cord_list() for walker in self.__walkers]

    def get_environment(self):
        """
        Retrieves the environment in which the simulation is taking place.
        Returns:
            Environment: The environment object that contains all spatial objects and settings.
        """
        return self.__environment

    def get_step_num(self) -> int:
        """
        Retrieves the total number of steps the simulation is set to run.
        Returns:
            int: The number of steps.
        """
        return self.__steps