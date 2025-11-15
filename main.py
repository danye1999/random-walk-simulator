import argparse
import random
import tkinter as tk
from data_cli import SimulationCLI
from simulation import Simulation
from sim_statistics import SimStatistics
from home_page import Home_page

def start() -> None:
    # Prompt for user interface preference
    print("Please select the interface you would like to use:")
    print("1: Graphical User Interface (GUI)")
    print("2: Command Line Interface (CLI)")

    # Ensure the user selects a valid option
    choice = 0
    while choice not in [1, 2]:
        try:
            choice = int(input("Enter your choice (1 for GUI, 2 for CLI): "))
            if choice not in [1, 2]:
                print("Invalid choice. Please enter 1 or 2.")
        except ValueError:
            print("Invalid input. Please enter a number (1 or 2).")

    # Start the appropriate interface
    if choice == 1:
        root = tk.Tk()
        app = Home_page(root)
        app.run()
        root.mainloop()

    # run the simulation from CLI
    elif choice == 2:
        cli_app = SimulationCLI()
        data_dict = cli_app.run()
        simulations_num = data_dict['Simulations']
        step_range = data_dict['Steps_range']
        walkers_list = data_dict['Walkers']
        moves_list = data_dict['Moves']
        environment = data_dict['Environment']
        simulations_list = []
        for _ in range(simulations_num):
            num_steps = random.randint(step_range[0], step_range[1])
            sim = Simulation(num_steps, walkers_list, moves_list, environment)
            simulations_list.append(sim)
        sim_statistics = SimStatistics(simulations_list)
        sim_statistics.export_results()
        sim_statistics.plot_statistics()
        sim_statistics.window.mainloop()

def main():
    # initialize argument parser
    parser = argparse.ArgumentParser(description=""""
    Random Walk Simulation: This is a random walk simulation environment tailored to explore dynamic movements within 
    distinct worlds such as SpongeBob SquarePants, Pokémon, and Dragon Ball. Users can simulate various scenarios by 
    setting up characters, choosing their moves, placing objects, and watching how everything interacts in a visually
    engaging GUI. Users can choose to operate the simulation through a graphical user interface (GUI) or a command
    line interface (CLI).
    
    How to run:
    - In the initial setup, you can choose to operate the simulation through a graphical user interface (GUI) or a 
      command line interface (CLI), input the integer 1 for GUI or 2 for CLI.
    - Choose a World: Start by selecting one of the available worlds. Each world features unique characters and settings.
    - Input Simulation Details: Specify the number of simulations and the range of steps for each simulation.
      Valid inputs include integers within specified ranges (1-999 for simulations and 1-9999 for steps).
    - Select Characters and Moves: Choose from a list of characters specific to the selected world.
      Select moves that dictate how characters will navigate the environment. Moves 5 or 6 cannot be chosen with only one walker.
    - Configure Objects: Place objects like obstacles, magic gates, muddy areas and energy balls in the environment. 
      Specify each object’s type, size, shape, and position. For magic gates, also define the destination point.
      Ensure your object placements don't overlap or result in impossible configurations: Objects cannot collide, objects 
      cannot be placed within a 2x2 square area around the origin (0,0), magic gate destination cannot be inside obstacle.
    - Run the Simulation: Once your setup is complete, proceed to initiate the simulation. You can watch the characters
      move according to the defined paths and interact with the environment and objects you've set up.
    - During the simulation, you have controls to pause, continue, or skip to the end of the simulation.
      Use these to better analyze the behaviors or speed through to final outcomes.
    - The system generates a variety of graphs to represent walker statistics, which users can save for detailed analysis. 
      All statistical data is stored in a JSON file.
    """, formatter_class=argparse.RawTextHelpFormatter)

    # parse command-line arguments
    parser.parse_args()

    # start the simulation
    start()



if __name__ == "__main__":
    main()

