import random, math, time
class Walker:
    def __init__(self, name: str):
        """
        Initializes a new Walker instance.
        Args:
            name (str): The name of the walker, used to identify the walker uniquely.
        Attributes:
                __name (str): Stores the name of the walker.
                __cord_list (list of tuple[float, float]): Tracks the coordinates of the walker's path, starting from (0.0, 0.0).
                __popular_directions (dict): Keeps a count of directions taken based on the movement angle.
                __speed (int): Current speed of the walker, initialized to 1.
                __speed_boost_duration (int): Duration in steps for which a speed boost is active, initialized to 0.
                speed_change_timeout (NoneType): Time until the current speed setting expires, initialized to None.
                __positions_time (dict): Maps positions to timestamps to track the time at each position.
        """
        self.__name = name
        self.__cord_list = [(0.0, 0.0)]
        self.__popular_directions = {'up': 1, 'down': 1, 'right': 1, 'left': 1, 'origin': 1}
        self.__speed = 1 # default walker speed
        self.__speed_boost_duration = 0 # count the steps for extra speed
        self.speed_change_timeout = None
        self.__positions_time = {}
        self.__stuck_counter = 0

    def update_directions_dict(self, angel: float) -> None:
        """
    Updates the direction counts in __popular_directions based on the provided angle.

    Args:
        angel (float): The angle of movement in degrees.

    Functionality:
        Increments the count for the appropriate direction(s) based on the angle:
        - 'right': Angle is 0 or between 270 and 360 degrees.
        - 'up': Angle is between 0 and 180 degrees.
        - 'left': Angle is 180 degrees or between 90 and 270 degrees.
        - 'down': Angle is between 180 and 360 degrees.
        """
        if angel == 0 or angel == 360: # angel 0/360 degrees defined to br 'right'
            self.__popular_directions['right'] += 1
        elif 0 < angel < 90: # first quarter
            self.__popular_directions['right'] += 1
            self.__popular_directions['up'] += 1
        elif angel == 90: # positive axes y
            self.__popular_directions['up'] += 1
        elif 90 < angel < 180: # second quarter
            self.__popular_directions['up'] += 1
            self.__popular_directions['left'] += 1
        elif angel == 180: # negative axes x
            self.__popular_directions['left'] += 1
        elif 180 < angel < 270: # third quarter
            self.__popular_directions['left'] += 1
            self.__popular_directions['down'] += 1
        elif angel == 270: # negative axes y
            self.__popular_directions['down'] += 1
        elif 270 < angel < 360: # fourth quarter
            self.__popular_directions['right'] += 1
            self.__popular_directions['down'] += 1

    def update_cord_list(self, coordinates: tuple[float, float]) -> None:
        """
       Appends new coordinates to the walker's path.

       Args:
           coordinates (tuple[float, float]): The new coordinates to add to the path.
       """
        self.__cord_list.append(coordinates)

    def update_time_dictionary(self, seconds: time) -> None:
        """
       Updates the time spent at the current position.

       Args:
           seconds (time): The timestamp to record for the current position.
       """
        self.__positions_time[self.get_position()] = seconds

    def step_one(self) -> tuple[[float, float], float]:
        """
        Moves the walker one unit in a random direction using a uniformly distributed angle.

        Returns:
            tuple[[float, float], float]: The new location as a tuple of coordinates and the angle in degrees.
        """
        angel = random.uniform(0, 360)
        new_loc = ((self.__cord_list[-1][0] + math.cos(angel)) * self.__speed,
                   (self.__cord_list[-1][1] + math.sin(angel)) * self.__speed)
        return new_loc, angel

    def step_two(self) -> tuple[[float, float], float]:
        """
       Moves the walker a random distance between 0.5 and 1.5 units in a random direction.

       Returns:
           tuple[[float, float], float]: The new location as a tuple of coordinates and the angle in degrees.
       """
        angel = random.uniform(0, 360)
        step = random.uniform(0.5, 1.5)
        new_loc = ((self.__cord_list[-1][0] + step * math.cos(angel)) * self.__speed,
                   (self.__cord_list[-1][1] + step * math.sin(angel)) * self.__speed)
        return new_loc, angel

    def step_three(self) -> tuple[[float, float], float]:
        """
        Moves the walker one unit in one of the four cardinal directions (N, S, E, W) chosen randomly.

        Returns:
            tuple[[float, float], float]: The new location as a tuple of coordinates and the angle in degrees.
        """
        optional_directions = [90, 180, 270, 360]
        angel = random.choice(optional_directions)
        new_loc = ((self.__cord_list[-1][0] + math.cos(angel)) * self.__speed,
                   (self.__cord_list[-1][1] + math.sin(angel)) * self.__speed)
        return new_loc, angel

    def step_four(self) -> tuple[[float, float], float]:
        """
        Moves the walker one unit in the most popular direction based on historical movement data.

        Returns:
            tuple[[float, float], float]: The new location as a tuple of coordinates and the angle in degrees.
        """
        directions_list = []
        for direction, count in self.__popular_directions.items():
            directions_list.extend([direction] * count) # add all the directions we did to a list
        direction = random.choice(directions_list) # choose random direction from the list
        self.__popular_directions[direction] += 1
        x, y = self.__cord_list[-1]
        if direction == 'up':
            return (x, y + self.__speed), 90
        elif direction == 'left':
            return (x - self.__speed, y), 180
        elif direction == 'down':
            return (x, y - self.__speed), 270
        elif direction == 'origin':
            angel = math.atan2(y, x)
            angel_deg = math.degrees(angel)
            return (x - math.cos(angel_deg) * self.__speed, y - math.sin(angel_deg) * self.__speed), angel_deg
        else:
            return (x + self.__speed, y), 360

    def step_five(self, x: float, y: float) -> tuple[[float, float], float]:
        """
        Moves the walker towards a specified target point.

        Args:
            x (float): Target x-coordinate.
            y (float): Target y-coordinate.

        Returns:
            tuple[[float, float], float]: The new location as a tuple of coordinates and the angle in degrees.
        """
        dx = x - self.get_position()[0]
        dy = y - self.get_position()[1]
        angle_rad = math.atan2(dy, dx)
        angle_deg = math.degrees(angle_rad)
        new_loc = ((self.get_position()[0] + math.cos(angle_deg)) * self.__speed,
                   (self.get_position()[1] + math.sin(angle_deg)) * self.__speed)
        return new_loc, angle_deg

    def step_six(self, x: float, y: float):
        """
        Moves the walker directly away from a specified point.

        Args:
            x (float): Point x-coordinate from which to move away.
            y (float): Point y-coordinate from which to move away.

        Returns:
            tuple[[float, float], float]: The new location as a tuple of coordinates and the angle in degrees.
        """
        dx = x - self.get_position()[0]
        dy = y - self.get_position()[1]
        angle_rad = math.atan2(dy, dx)
        angle_deg = math.degrees(angle_rad) + 180 # opposite direction from that point
        new_loc = ((self.get_position()[0] + math.cos(angle_deg)) * self.__speed,
                   (self.get_position()[1] + math.sin(angle_deg)) * self.__speed)
        return new_loc, angle_deg

    def target_location(self, move_number: str, x=0, y=0) -> tuple[tuple[float, float], float]:
        """
        Determines the new location of the walker based on the specified movement type.
        Args:
            move_number (str): Identifier for the type of movement.
            x (float): Target x-coordinate for movements that require a specific target (default 0).
            y (float): Target y-coordinate for movements that require a specific target (default 0).
        Returns:
            tuple[tuple[float, float], float]: The new location as a tuple of coordinates and the angle in degrees.
        """
        if move_number == '1':
            new_cord, angel = self.step_one()
        elif move_number == '2':
            new_cord, angel = self.step_two()
        elif move_number == '3':
            new_cord, angel = self.step_three()
        elif move_number == '5':
            new_cord, angel = self.step_five(x, y)
        elif move_number == '6':
            new_cord, angel = self.step_six(x, y)
        else:
            new_cord, angel = self.step_four()
        return new_cord, angel


    def move(self, target_location: tuple[float, float], angel: float, time_stamp: float) -> None:
        """
        Updates the walker's position to a new location, records the movement direction and logs the time.
        Args:
            target_location (tuple[float, float]): The new coordinates to move to.
            angel (float): The angle of the move which influenced the direction.
            time_stamp (float): The timestamp when the move occurred.
        """
        self.update_cord_list(target_location)
        self.update_directions_dict(angel)
        self.__positions_time[target_location] = time_stamp


    def set_speed(self, new_speed, duration=0):
        """
        Sets the walker's speed to a new value for a specified duration.
        Args:
            new_speed (int): The new speed to set.
            duration (int): How long the new speed should last in steps. Default is 0, which means the speed is permanent until changed again.
        """
        self.__speed = new_speed
        self.__speed_boost_duration = duration

    def calibrate_cord_list(self) -> None:
        """
        Resets the coordinate list of the walker to the starting position (0, 0).
        """
        self.__cord_list = [(0, 0)]

    def decrease_speed_duration(self):
        """
        Manages the countdown of the speed boost duration. Resets speed to normal when duration ends.
        """
        if self.__speed_boost_duration > 0:
            self.__speed_boost_duration -= 1
        if self.__speed_boost_duration == 0:
            self.__speed = 1  # Reset to normal speed after duration ends

    def reset_speed(self):
        """
        Resets the walker's speed to normal if the set duration for a speed change has expired.
        """
        if self.speed_change_timeout and time.time() > self.speed_change_timeout:
            self.__speed = 1
            self.speed_change_timeout = None

    def get_name(self):
        """Returns the name of the walker."""
        return self.__name

    def update(self):
        """
        Regular update method called to manage the walker's state, specifically speed adjustments.
        """
        self.reset_speed()

    def get_speed(self) -> int:
        """
        Returns the current speed of the walker.

        Returns:
            int: The current speed.
        """
        return self.__speed

    def get_duration(self):
        """
        Returns the remaining duration of the speed boost.
        Returns:
        int: The number of steps left until the speed boost expires.
        """
        return self.__speed_boost_duration

    def set_stuck_counter(self, new_num: int) -> None:
        self.__stuck_counter = new_num

    def update_stuck_counter(self) -> None:
        self.__stuck_counter += 1

    def get_stuck_counter(self) -> int:
        return self.__stuck_counter

    def get_popular_directions(self):
        """
        Returns the dictionary of popular directions with their counts.
        Returns:
        dict: A dictionary containing counts of movements in each direction.
        """
        return self.__popular_directions

    def get_cord_list(self):
        """
        Returns the list of all recorded positions of the walker.
        Returns:
        list of tuple[float, float]: A list of coordinates representing the walker's path.
        """
        return self.__cord_list

    def get_position(self) -> tuple[float, float]:
        """
        Returns the current position of the walker, which is the last entry in the coordinates list.
        Returns:
        tuple[float, float]: The current coordinates of the walker.
        """
        return self.__cord_list[-1]

    def get_positions_time(self) -> dict:
        """
        Returns a dictionary mapping each position to its corresponding timestamp.
        Returns:
        dict: A dictionary with coordinates as keys and timestamps as values.
        """
        return self.__positions_time

    def get_path(self) -> str:
        """
        Returns the path to an image file based on the walker's name. Each character has a corresponding image.
        Returns:
        str: The file path to the character's image.
        """
        if self.__name == 'Spongebob':
            return "spongebob.png"
        elif self.__name == 'Patrick':
            return "patrick.png"
        elif self.__name == 'Squidward':
            return "squidward.png"
        elif self.__name == 'Sandy':
            return "sandy.png"
        elif self.__name == 'Mr.Krabs':
            return "mr_krabs.png"
        elif self.__name == 'Larry':
            return "larry.png"
        elif self.__name == 'Pikachu':
            return "pikachu.png"
        elif self.__name == 'Charmander':
            return "charmander.png"
        elif self.__name == 'Bulbasaur':
            return "bulbasaur.png"
        elif self.__name == 'Squirtle':
            return "squirtle.png"
        elif self.__name == 'Meowth':
            return "meowth.png"
        elif self.__name == 'Clefairy':
            return "clefairy.png"
        elif self.__name == 'Songoku':
            return "songoku.png"
        elif self.__name == 'Vegeta':
            return "vegeta.png"
        elif self.__name == 'Gohan':
            return "gohan.png"
        elif self.__name == 'Frieza':
            return "frieza.png"
        elif self.__name == 'Piccolo':
            return "piccolo.png"
        else:
            return "majin_buu.png"

