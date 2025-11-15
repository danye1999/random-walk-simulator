import math, copy
from spatial_object import Obstacle, MagicGate, EnergyBall, MuddyArea, SpatialObject

class Environment:
    def __init__(self, obstacles_list: list[Obstacle], magic_gate: list[MagicGate], muddy_area_list: list[MuddyArea],
                 energy_balls_list: list[EnergyBall], world: str):
        """
        Initializes a new Environment instance that contains various spatial objects.

        Args:
            obstacles_list (list[Obstacle]): A list of Obstacle objects in the environment.
            magic_gate (list[MagicGate]): A list of MagicGate objects allowing for teleportation between points.
            muddy_area_list (list[MuddyArea]): A list of MuddyArea objects that affect the movement speed of entities.
            energy_balls_list (list[EnergyBall]): A list of EnergyBall objects that can alter the speed of entities.
            world (str): The thematic world in which these objects exist (e.g., 'Spongebob', 'Pokemon').

        Attributes:
            __obstacles (list[Obstacle]): Copied list of obstacle objects.
            __gates (list[MagicGate]): Copied list of magic gate objects.
            __muddy_areas (list[MuddyArea]): Copied list of muddy area objects.
            __energy_balls (list[EnergyBall]): Copied list of energy ball objects.
            __world (str): A string representing the world theme of the environment.
        """
        self.__obstacles = copy.deepcopy(obstacles_list)
        self.__gates = copy.deepcopy(magic_gate)
        self.__muddy_areas = copy.deepcopy(muddy_area_list)
        self.__energy_balls = copy.deepcopy(energy_balls_list)
        self.__world = world

    def check_objects_collision(self, object1: SpatialObject, object2: SpatialObject) -> bool:
        """
        Checks if two spatial objects collide.
        Args:
            object1 (SpatialObject): The first spatial object.
            object2 (SpatialObject): The second spatial object.
        Returns:
            bool: True if there is a collision; False otherwise.
        """
        if object1.get_shape() == 'circle' and object2.get_shape() == 'circle':
            return self.circles_collision(object1, object2) # check collision of 2 circles
        elif object1.get_shape() == 'circle' and object2.get_shape() == 'square':
            return self.square_circle_collision(object1, object2) # check collision of circle and square
        elif object1.get_shape() == 'square' and object2.get_shape() == 'circle':
            return self.square_circle_collision(object2, object1) # check collision of circle and square
        elif object1.get_shape() == 'square' and object2.get_shape() == 'square':
            return self.squares_collision(object1, object2) # check collision of 2 circles
        return False


    def line_intersects_shape(self, current_loc: tuple[float, float], target_loc: tuple[float, float], object: SpatialObject) -> bool:
        """
    Determines if a line between two points intersects with a specified spatial object.
    Args:
        current_loc (tuple[float, float]): The starting coordinates of the line.
        target_loc (tuple[float, float]): The ending coordinates of the line.
        object (SpatialObject): The spatial object (e.g., circle, square) to check for intersection.
    Returns:
        bool: True if the line intersects with the object; False otherwise.
    """
        if object.intersects(current_loc[0], current_loc[1]): # if one of the points in the shape the line intersects it
            return True
        if object.intersects(target_loc[0], target_loc[1]):
            return True
        x1, y1 = current_loc[0], current_loc[1] # current point
        x2, y2 = target_loc[0], target_loc[1] # target point
        center_x, center_y = object.get_position()[0], object.get_position()[1] # the center of the shape
        size = object.get_size()
        shape = object.get_shape()
        half_size = size / 2
        max_y = max(y1, y2)
        min_y = min(y1, y2)
        max_x = max(x1, x2)
        min_x = min(x1, x2)
        if x1 == x2: # vertical line
            edge1 = center_x - half_size
            edge2 = center_x + half_size
            between_edges = edge1 <= x1 <= edge2
            if shape == 'circle':
                discriminant = 4 * center_y ** 2 - 4 * (x1 ** 2 - 2 * center_x * x1 + center_x ** 2
                                                        + center_y ** 2 - half_size ** 2)
                if discriminant < 0:
                    return False
                y3 = (-2 * center_y + math.sqrt(discriminant)) / 2
                return between_edges and min_y <= y3 <= max_y
            else:
                return between_edges and (min_y <= edge1 <= max_y or min_y <= edge2 <= max_y)  # check the edges
        if y1 == y2: # horizontal line
            edge1 = center_y - half_size
            edge2 = center_y + half_size
            between_edges = edge1 <= y1 <= edge2
            if shape == 'circle':
                discriminant = 4 * center_x ** 2 - 4 * (y1 ** 2 - 2 * center_y * y1 + center_x ** 2
                                                        + center_y ** 2 - half_size ** 2)
                if discriminant < 0:
                    return False
                x3 = (-2 * center_x + math.sqrt(discriminant)) / 2
                return between_edges and min_x <= x3 <= max_x
            else:
                return between_edges and (min_x <= edge1 <= max_x or min_x <= edge2 <= max_x) # check the edges

        slope1 = (y2 - y1) / (x2 - x1) # slope of the line
        b1 = y1 - slope1 * x1 # constant term

        if shape == 'circle': # check intersects with circle
            slope2 = -1 / slope1
            b2 = center_y - slope2 * center_x
            x_intersection = (b2 - b1) / (slope1 - slope2)
            y_intersection = slope1 * x_intersection + b1
            if not object.intersects(x_intersection, y_intersection):
                return False
            else:
                if x1 < x2 and y1 < y2:
                    return x1 <= x_intersection <= x2 and y1 <= y_intersection <= y2
                elif x1 < x2 and y2 < y1:
                    return x1 <= x_intersection <= x2 and y2 <= y_intersection <= y1
                elif x2 < x1 and y1 < y2:
                    return x2 <= x_intersection <= x1 and y1 <= y_intersection <= y2
                elif x2 < x1 and y2 < y1:
                    return x2 <= x_intersection <= x1 and y2 <= y_intersection <= y1
        else:  # check intersects with square
            point1 = ((center_y + 0.5 * size - b1) / slope1, center_y + 0.5 * size)
            point2 = ((center_y - 0.5 * size - b1) / slope1, center_y - 0.5 * size)
            point3 = (slope1 * (center_x + 0.5 * size) + b1, center_x + 0.5 * size)
            point4 = (slope1 * (center_x - 0.5 * size) + b1, center_x - 0.5 * size)
            check_point1 = object.intersects(point1[0], point1[1])
            check_point2 = object.intersects(point2[0], point2[1])
            check_point3 = object.intersects(point3[0], point3[1])
            check_point4 = object.intersects(point4[0], point4[1])
            return check_point1 or check_point2 or check_point3 or check_point4


    def circles_collision(self, circle1: SpatialObject, circle2: SpatialObject) -> bool:
        """
        Checks if two circles collide based on their centers and radii.
        Args:
            circle1 (SpatialObject): The first circle.
            circle2 (SpatialObject): The second circle.
        Returns:
            bool: True if the circles overlap, False otherwise.
        """
        center_x1, center_y1 = circle1.get_position()[0], circle1.get_position()[1]
        center_x2, center_y2 = circle2.get_position()[0], circle2.get_position()[1]
        value1 = center_x1 - center_x2
        value2 = center_y1 - center_y2
        distance = math.sqrt(value1 ** 2 + value2 ** 2)
        radius1 = circle1.get_size() / 2
        radius2 = circle2.get_size() / 2
        return distance <= radius1 + radius2 # check if the distance between centers bigger than the diameter

    def squares_collision(self, square1: SpatialObject, square2: SpatialObject) -> bool:
        """
        Checks if two squares collide based on their coordinates and side lengths.
        Args:
            square1 (SpatialObject): The first square.
            square2 (SpatialObject): The second square.
        Returns:
            bool: True if the squares overlap, False otherwise.
        """
        center_x1, center_y1 = square1.get_position()[0], square1.get_position()[1]
        center_x2, center_y2 = square2.get_position()[0], square2.get_position()[1]

        side1 = square1.get_size()
        side2 = square2.get_size()

        point1_1 = center_x1 + 0.5 * side1, center_y1 + 0.5 * side1
        point2_1 = center_x1 + 0.5 * side1, center_y1 - 0.5 * side1
        point3_1 = center_x1 - 0.5 * side1, center_y1 + 0.5 * side1
        point4_1 = center_x1 - 0.5 * side1, center_y1 - 0.5 * side1

        point1_2 = center_x2 + 0.5 * side2, center_y2 + 0.5 * side2
        point2_2 = center_x2 + 0.5 * side2, center_y2 - 0.5 * side2
        point3_2 = center_x2 - 0.5 * side2, center_y2 + 0.5 * side2
        point4_2 = center_x2 - 0.5 * side2, center_y2 - 0.5 * side2

        # check if one of the side intersects the other square
        check1 = (square1.intersects(point1_2[0], point1_2[1]) or square1.intersects(point2_2[0], point2_2[1]) or
                  square1.intersects(point3_2[0], point3_2[1]) or square1.intersects(point4_2[0], point4_2[1]))

        check2 = (square2.intersects(point1_1[0], point1_1[1]) or square2.intersects(point2_1[0], point2_1[1]) or
                  square2.intersects(point3_1[0], point3_1[1]) or square2.intersects(point4_1[0], point4_1[1]))
        return check1 or check2


    def square_circle_collision(self, object1: SpatialObject, object2: SpatialObject) -> bool:
        """
        Checks for collision between a square and a circle.

        Args:
            object1 (SpatialObject): Either the square or the circle.
            object2 (SpatialObject): The other object, not the same type as object1.

        Returns:
            bool: True if there is a collision between the square and the circle, False otherwise.

        Description:
            Determines if any edge of the square intersects with the circle by using the line-segment-to-circle
            collision algorithm. This method is useful when the shapes are not axis-aligned or when precise collision
            detection is required.
        """
        if object1.get_shape() == 'circle':
            circle = object1
            square = object2
        else:
            circle = object2
            square = object1

        center_x1, center_y1 = square.get_position()[0], square.get_position()[1]
        side1 = square.get_size()

        point1 = center_x1 + 0.5 * side1, center_y1 + 0.5 * side1
        point2 = center_x1 + 0.5 * side1, center_y1 - 0.5 * side1
        point3 = center_x1 - 0.5 * side1, center_y1 + 0.5 * side1
        point4 = center_x1 - 0.5 * side1, center_y1 - 0.5 * side1

        # check if one of the square sides intersects the circle
        check1 = self.line_intersects_shape(point1, point2, circle)
        check2 = self.line_intersects_shape(point1, point3, circle)
        check3 = self.line_intersects_shape(point2, point4, circle)
        check4 = self.line_intersects_shape(point3, point4, circle)

        return check1 or check2 or check3 or check4


    def add_object(self, object) -> None:
        """
        Adds a spatial object to the environment based on its type.
        Args:
            object (SpatialObject): The spatial object to be added to the environment. It can be an instance
                                    of Obstacle, MagicGate, MuddyArea, or EnergyBall.
        Description:
            Depending on the type of the object, it appends it to the respective list maintained within
            the environment. This allows the environment to handle different types of objects dynamically.
        """
        if isinstance(object, Obstacle):
            self.__obstacles.append(object)
        elif isinstance(object, MagicGate):
            self.__gates.append(object)
        elif isinstance(object, MuddyArea):
            self.__muddy_areas.append(object)
        elif isinstance(object, EnergyBall):
            self.__energy_balls.append(object)


    def remove_object(self, object) -> None:
        """
        Removes a spatial object from the environment based on its type.
        Args:
            object (SpatialObject): The spatial object to be removed from the environment. It can be an instance
                                    of Obstacle, MagicGate, MuddyArea, or EnergyBall.
        """
        if isinstance(object, Obstacle):
            self.__obstacles.remove(object)
        elif isinstance(object, MagicGate):
            self.__gates.remove(object)
        elif isinstance(object, MuddyArea):
            self.__muddy_areas.remove(object)
        elif isinstance(object, EnergyBall):
            self.__energy_balls.remove(object)

    def get_obstacles(self):
        """Retrieves the list of obstacle objects in the environment."""
        return self.__obstacles

    def get_gates(self):
        """Retrieves the list of magic gate objects in the environment."""
        return self.__gates

    def get_muddy_areas(self):
        """Retrieves the list of muddy area objects in the environment."""
        return self.__muddy_areas

    def get_energy_balls(self):
        """Retrieves the list of energy ball objects in the environment."""
        return self.__energy_balls

    def get_object_type(self, object) -> str:
        """
        Determines the type of a given spatial object based on its class.
        Args:
            object (SpatialObject): The spatial object whose type is to be determined.
        Returns:
            str: A string indicating the type of the object, such as 'Obstacle', 'Magic Gate', 'Mud', or 'Energy Ball'.
        """
        if isinstance(object, Obstacle):
            return 'Obstacle'
        elif isinstance(object, MagicGate):
            return 'Magic Gate'
        elif isinstance(object, MuddyArea):
            return 'Mud'
        elif isinstance(object, EnergyBall):
            return 'Energy Ball'


    def get_all_objects(self) -> list[SpatialObject]:
        """
        Retrieves a consolidated list of all spatial objects present in the environment across all categories.
        Returns:
            list[SpatialObject]: A list containing all spatial objects in the environment, including obstacles,
                                 magic gates, muddy areas, and energy balls.
        """
        objects_list = []
        for obs in self.get_obstacles():
            objects_list.append(obs)
        for gate in self.get_gates():
            objects_list.append(gate)
        for mud in self.get_muddy_areas():
            objects_list.append(mud)
        for energy_ball in self.get_energy_balls():
            objects_list.append(energy_ball)
        return objects_list

    def objects_attributes_dict(self) -> dict:
        """
        Constructs a dictionary with detailed descriptions of all spatial objects in the environment.
        Returns:
            dict: A dictionary where each key is 'Object {index}' and the value is a string describing the object's attributes.
                  Attributes include type, position, shape, size, and destination (if applicable).
        Description:
            Iterates through all objects, retrieving their attributes and compiling them into a descriptive string.
            For Magic Gates, it also includes the destination attribute.
        """
        objects_dict = {}
        counter = 0
        for obj in self.get_all_objects():
            counter += 1
            key = f'Object {counter}'
            object_details = (f"Type: {self.get_object_type(obj)}, Position: {obj.get_position()},"
                              f" Shape: {obj.get_shape()}, Size: {obj.get_size()}")
            if isinstance(obj, MagicGate):
                object_details = (f"Type: {self.get_object_type(obj)}, Position: {obj.get_position()},"
                                  f" Shape: {obj.get_shape()}, Size: {obj.get_size()}, Destination: {obj.get_destination()}")
            objects_dict[key] = object_details
        return objects_dict

    def objects_attributes_list(self) -> list:
        """
        Generates a list of dictionaries, each containing attributes of a spatial object in the environment.
        Returns:
            list: A list of dictionaries, where each dictionary includes the object's type, position, shape, size,
                  and destination (if it's a Magic Gate).
        Description:
            Similar to `objects_attributes_dict`, but returns a list for potentially easier manipulation or iteration
            in other parts of the application.
        """
        objects_list = []
        for obj in self.get_all_objects():
            object_details = {
                'Type': self.get_object_type(obj),
                'Position': obj.get_position(),
                'Shape': obj.get_shape(),
                'Size': obj.get_size(),
                'Destination': getattr(obj, 'get_destination', lambda: (0.0, 0.0))() if isinstance(obj, MagicGate) else (0.0, 0.0)
            }
            objects_list.append(object_details)
        return objects_list

    def set_world(self, world: str) -> None:
        """"Sets the world theme of the environment."""
        self.__world = world

    def get_world(self) -> str:
        """
        Retrieves the current world theme of the environment.
        Returns:
            str: The theme of the world.
        """
        return self.__world

    def get_background(self) -> str:
        """
        Retrieves the background image path based on the current world theme.
        Returns:
            str: The file path to the background image appropriate for the current world.
        """
        if self.__world == 'Spongebob':
            return "spongebob_background.jpg"
        elif self.__world == 'Pokemon':
            return "pokemon_background.jpeg"
        else:
            return "dragonball_background.jpeg"

