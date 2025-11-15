import os
import tkinter as tk
from tkinter import PhotoImage
from PIL import Image, ImageTk
import pygame.mixer
from data_page import DataPage

class Home_page:
    def __init__(self, master):
        """
        Initialize the Home_page class with the main tkinter window.
        :param master: Tkinter window.
        """
        self.master = master
        self.master.title("Random Walk Simulation")
        self.master.geometry("800x600")

        self.base_image_path = os.path.join(os.path.dirname(__file__), 'images')
        self.base_sound_path = os.path.join(os.path.dirname(__file__), 'sounds')

        self.setup_home_page()
        self.simulations = []
        self.simulation_data = {}

    def home_background(self) -> None:
        """"Loads and sets the background image for the main window."""
        # Load the background image and resize it
        bg_image = Image.open(os.path.join(self.base_image_path, "space_background.jpg"))
        bg_image = bg_image.resize((800, 600), Image.Resampling.LANCZOS)
        self.bg_photo = ImageTk.PhotoImage(bg_image)  # Maintain a reference as an instance variable
        bg_label = tk.Label(self.master, image=self.bg_photo)
        bg_label.place(x=0, y=0, relwidth=1, relheight=1)  # Make the label cover the entire window

    def setup_home_page(self) -> None:
        """"Sets up the initial view of the home page with titles and a start button."""
        self.home_background()
        # Main title centered across the top
        title = tk.Label(self.master, text="Welcome to 2D Random Walk Simulation", font=("Helvetica", 16), bg='#69cdf1')
        title.grid(row=0, column=0, columnspan=3, pady=(20, 0), padx=20, sticky='ew')

        # Subtitle centered directly below the main title
        sub_title = tk.Label(self.master, text="Press the 2D button to start", font=("Helvetica", 14), bg='#69cdf1')
        sub_title.grid(row=1, column=0, columnspan=3, pady=(10, 20), sticky='ew')

        # Load and configure images for buttons
        img_2d = PhotoImage(file=os.path.join(self.base_image_path, "2d_button.png"))
        img_2d = img_2d.subsample(3, 3)  # Resize image by subsampling

        # Buttons with images, placed on the sides with enough padding
        btn_2d = tk.Button(self.master, image=img_2d, command=self.details_2d_page)
        btn_2d.grid(row=2, column=0, padx=(250, 10), pady=(130, 20))

        # Configure grid weights to allocate extra space to the middle column
        self.master.grid_columnconfigure(0, weight=1)
        self.master.grid_columnconfigure(1, weight=1)  # Middle column with no buttons can have a larger weight if needed
        self.master.grid_columnconfigure(2, weight=1)

        # Keep a reference to the images to prevent garbage collection
        btn_2d.image = img_2d

    def details_2d_page(self) -> None:
        """"Clears the window and displays the description for the simulation setup."""
        self.clear_window()
        self.home_background()
        text_page = """
                    Welcome to the Random Walk Simulation.

                    In this simulation, you will customize the characters and the environment.

                    Characters: These are the walkers that move across the 2D board.

                    Obstacles: These are objects on the board that walkers cannot pass through or enter.
                    Obstacles can be either circular or square in shape.

                    Magic Gate: These objects transport walkers to another location on the board when entered.
                    Magic gates can be circular or square in shape.

                    Muddy Area: Entering this area reduces a walker's speed due to the mud.
                    The muddy area is always circular.

                    Energy Ball: If a walker collides with an energy ball, their speed will increase for the next 3 moves.
                    The energy ball is circular in shape.

                    You can set the parameters on the next page.
                    """

        # Create text over the image
        text = tk.Label(self.master, text=text_page, font=('Helvetica', 12, 'bold'), fg='white', bg='#5556d5')
        text.grid(row=1, column=0, columnspan=3, sticky="ew")  # Use grid, make it span across columns

        next_page_image = Image.open(os.path.join(self.base_image_path, 'next_page.jpg'))
        next_page_image = next_page_image.resize((470, 100), Image.Resampling.LANCZOS)
        self.next_page_photo = ImageTk.PhotoImage(next_page_image)
        button_next_page = tk.Button(self.master, image=self.next_page_photo, command=self.open_2d_simulation, borderwidth=0)
        button_next_page.grid(row=2, column=1, pady=(10, 10))  # Centered by placing it in column 1
        button_next_page.image = self.next_page_photo  # Keep a reference to prevent garbage collection

        # Configure the grid to allocate space correctly
        self.master.grid_rowconfigure(0, weight=1)
        self.master.grid_rowconfigure(1, weight=2)  # Give more weight to the text row to center it vertically
        self.master.grid_rowconfigure(2, weight=1)
        self.master.grid_columnconfigure(0, weight=1)
        self.master.grid_columnconfigure(1, weight=1)
        self.master.grid_columnconfigure(2, weight=1)

    def open_2d_simulation(self) -> None:
        """"Clears the window and displays world selection options for the simulation."""
        self.clear_window()
        self.home_background()
        # Assuming 'text' is a widget defined outside that needs to be destroyed
        # Create new content for the 2D simulation
        new_label = tk.Label(self.master, text="Choose your favorite world", font=("Helvetica", 16, 'normal'), bg='#69cdf1')
        new_label.grid(row=0, column=0, columnspan=3, sticky="ew", pady=(20, 10), padx=20)  # Span across all columns

        # SpongeBob Button and Label
        img_spongebob = PhotoImage(file=os.path.join(self.base_image_path, "spongebob_characters.png"))
        img_spongebob = img_spongebob.subsample(4, 4)  # Resize the image
        button_spongebob = tk.Button(self.master, image=img_spongebob, command=self.spongebob_page, borderwidth=0)
        button_spongebob.grid(row=1, column=0, padx=(10, 5), pady=(10, 10))
        button_spongebob.image = img_spongebob  # Keep a reference
        label_spongebob = tk.Label(self.master, text="SpongeBob SquarePants", bg='white')
        label_spongebob.grid(row=2, column=0, padx=(10, 5), sticky="ew")

        # Songoku Button and Label
        img_songoku = PhotoImage(file=os.path.join(self.base_image_path, "dragonball_characters.png"))
        img_songoku = img_songoku.subsample(4, 3)  # Resize the image
        button_songoku = tk.Button(self.master, image=img_songoku, command=self.dragonball_page, borderwidth=0)
        button_songoku.grid(row=1, column=1, padx=(5, 5), pady=(10, 10))
        button_songoku.image = img_songoku  # Keep a reference
        label_songoku = tk.Label(self.master, text="Dragon Ball", bg='white')
        label_songoku.grid(row=2, column=1, padx=(5, 5), sticky="ew")

        # Pikachu Button and Label
        img_pikachu = PhotoImage(file=os.path.join(self.base_image_path, "pokemon_characters.png"))
        img_pikachu = img_pikachu.subsample(3, 4)  # Resize the image
        button_pikachu = tk.Button(self.master, image=img_pikachu, command=self.pokemon_page, borderwidth=0)
        button_pikachu.grid(row=1, column=2, padx=(5, 10), pady=(10, 10))
        button_pikachu.image = img_pikachu  # Keep a reference
        label_pikachu = tk.Label(self.master, text="Pokemon", bg='white')
        label_pikachu.grid(row=2, column=2, padx=(5, 10), sticky="ew")

        # Configure grid row/column weights to allocate space properly
        self.master.grid_rowconfigure(0, weight=1)
        self.master.grid_rowconfigure(1, weight=3)
        self.master.grid_rowconfigure(2, weight=1)
        self.master.grid_columnconfigure(0, weight=1)
        self.master.grid_columnconfigure(1, weight=1)
        self.master.grid_columnconfigure(2, weight=1)

    def spongebob_page(self) -> None:
        """"Spongebob page"""
        self.clear_window()
        pygame.mixer.init()
        pygame.mixer.music.load(os.path.join(self.base_sound_path, "spongebob.mp3"))
        pygame.mixer.music.play(-1)
        create_sim = DataPage(self.master, 'Spongebob')
        self.simulation_data = create_sim.get_data_dict()

    def pokemon_page(self) -> None:
        """"Pokemon page"""
        self.clear_window()
        pygame.mixer.init()
        pygame.mixer.music.load(os.path.join(self.base_sound_path, "pokemon.mp3"))
        pygame.mixer.music.play(-1)
        create_sim = DataPage(self.master, 'Pokemon')
        self.simulation_data = create_sim.get_data_dict()

    def dragonball_page(self) -> None:
        """"Dragonball page"""
        self.clear_window()
        pygame.mixer.init()
        pygame.mixer.music.load(os.path.join(self.base_sound_path, "dragonball.mp3"))
        pygame.mixer.music.play(-1)
        create_sim = DataPage(self.master, 'Dragonball')
        self.simulation_data = create_sim.get_data_dict()


    def on_simulation_end(self, sim_window) -> None:
        """"close the window"""
        sim_window.destroy()


    def clear_window(self) -> None:
        """"Clears all widgets from the main window."""
        for widget in self.master.winfo_children():
            widget.destroy()


    def run(self) -> None:
        """"Starts the main event loop of the tkinter interface."""
        self.master.mainloop()
