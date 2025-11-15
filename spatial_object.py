import random

class SpatialObject:
    def __init__(self, position: tuple[float, float], shape: str, size: int):
        """
        Initializes a new SpatialObject instance.
        Args:
            position (tuple[float, float]): The initial position of the object in 2D space.
            shape (str): The geometric shape of the object (e.g., 'circle', 'square').
            size (int): A size parameter that defines the scale of the object. For circles, it's typically
                                the radius. For squares, it's the length of the side.
        Attributes:
            __position (tuple[float, float]): Stores the position of the object.
            __shape (str): The shape of the object.
            __size (int): The size of the object.
        """
        self.__position = position
        self.__shape = shape
        self.__size = size

    def intersects(self, x: float, y: float) -> bool:
        """
        Determines if a point (x, y) intersects with the spatial object.
        Args:
            x (float): The x-coordinate of the point.
            y (float): The y-coordinate of the point.
        Returns:
            bool: True if the point intersects with the object, False otherwise.
        """
        if self.get_shape() == 'circle':
            return (x - self.get_position()[0])**2 + (y - self.get_position()[1]) ** 2 <= self.get_size() ** 2
        elif self.get_shape() == 'square':
            half_size = self.__size / 2
            return (self.get_position()[0] - half_size <= x <= self.get_position()[0] + half_size and
                    self.get_position()[1] - half_size <= y <= self.get_position()[1] + half_size)
        else:
            return False

    def get_position(self) -> tuple:
        """"Returns the current position of the spatial object."""
        return self.__position

    def get_size(self) -> float:
        """" Returns the size of the spatial object.
            For a circle size is the diameter, for square the size is the side"""
        return self.__size

    def get_shape(self):
        """"Returns the shape of the spatial object, it can be a square or circle"""
        return self.__shape



class MagicGate(SpatialObject):
    def __init__(self, position: tuple[float, float], shape: str, size: int, destination: tuple[float, float]):
        """
        Initializes a new MagicGate instance. A MagicGate is a specialized type of SpatialObject that allows
        teleportation to a specified destination.

        Args:
            position (tuple[float, float]): The initial position of the magic gate in 2D space.
            shape (str): The geometric shape of the magic gate (typically 'circle' or 'square').
            size (int): The size parameter of the magic gate, defining the scale (e.g., radius or side length).
            destination (tuple[float, float]): The destination coordinates where the gate teleports to.

        Attributes:
            __destination (tuple[float, float]): Stores the teleport destination of the gate.
            __path (str): Path to the image representation of the magic gate.
        """
        super().__init__(position, shape, size)
        self.__destination = destination
        self.__path = "magic_gate.png"

    def get_destination(self) -> tuple[float, float]:
        """
        Returns the destination coordinates of the magic gate.

        Returns:
            tuple[float, float]: The teleport destination as a tuple of (x, y) coordinates.
        """
        return self.__destination

    def get_path(self):
        """ Returns the path to the image representing the magic gate."""
        return self.__path


class Obstacle(SpatialObject):
    def __init__(self, position: tuple[float, float], shape: str, size: int):
        """
        Initializes a new Obstacle instance. An Obstacle is a type of SpatialObject that blocks or hinders movement.

        Args:
            position (tuple[float, float]): The initial position of the obstacle in 2D space.
            shape (str): The geometric shape of the obstacle (e.g., 'circle' or 'square').
            size (int): The size parameter of the obstacle, defining the scale (e.g., radius or side length).

        Attributes:
            __path (str): Path to the image representation of the obstacle.
        """
        super().__init__(position, shape, size)
        self.__path = "wall.png"

    def get_path(self):
        """ Returns the path to the image representing the magic gate."""
        return self.__path


class MuddyArea(SpatialObject):
    def __init__(self, position, shape, size):
        super().__init__(position, shape, size)
        self.__new_speed = random.uniform(0.1, 0.5)
        self.__path = "mud.png"

    def get_path(self):
        """ Returns the path to the image representing the magic gate."""
        return self.__path

    def get_new_speed(self):
        """
        Returns the modified speed for entities crossing the muddy area.
        Returns:
            float: The new speed multiplier.
        """
        return self.__new_speed


class EnergyBall(SpatialObject):
    def __init__(self, position, shape, size, world: str):
        """
        Initializes a new EnergyBall instance. An EnergyBall is a type of SpatialObject that enhances the speed of entities
        that interact with it. The visual representation and behavior of the EnergyBall can vary depending on the world it belongs to.

        Args:
            position (tuple[float, float]): The initial position of the energy ball in 2D space.
            shape (str): The geometric shape of the energy ball (e.g., 'circle').
            size (int): The size parameter of the energy ball, typically representing its radius.
            world (str): The world or theme that the energy ball belongs to (e.g., 'Spongebob', 'Pokemon').

        Attributes:
            __new_speed (float): The new speed multiplier for entities that interact with the energy ball, randomly set between 1.5 and 3.
            __world (str): The thematic world that determines the appearance of the energy ball.
            __path (str): Path to the image representation of the energy ball, determined by the world.
        """
        super().__init__(position, shape, size)
        self.__new_speed = random.uniform(1.5, 3)
        self.__world = world
        self.__path = self.ball_image()

    def get_new_speed(self):
        """
        Returns the speed multiplier provided by the energy ball.

        Returns:
            float: The new speed multiplier for entities interacting with the energy ball.
        """
        return self.__new_speed


    def get_world(self):
        """
        Returns the world or theme to which the energy ball belongs.

        Returns:
            str: The name of the world ('Spongebob', 'Pokemon', 'Dragonball').
        """
        return self.__world

    def ball_image(self) -> str:
        """
        Determines the appropriate image path based on the world the energy ball is associated with.

        Returns:
            str: The file path to the image representing the energy ball, specific to its world.
        """
        if self.get_world() == 'Spongebob':
            return "krabby_patty.jpg"
        elif self.get_world() == 'Pokemon':
            return "pokemon_ball.jpg"
        else:
            return "power_ball.jpg"

    def get_path(self):
        """ Returns the path to the image representing the magic gate."""
        return self.__path
