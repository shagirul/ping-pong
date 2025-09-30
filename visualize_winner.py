import neat
import pickle
import os
from visualize import draw_net

def visualize_winner():
    local_dir = os.path.dirname(__file__)
    config_path = os.path.join(local_dir, "neat-config.txt")
    genome_path = os.path.join(local_dir, "best_genome.pkl")

    # Load config
    config = neat.Config(
        neat.DefaultGenome,
        neat.DefaultReproduction,
        neat.DefaultSpeciesSet,
        neat.DefaultStagnation,
        config_path,
    )

    # Load best genome
    with open(genome_path, "rb") as f:
        genome = pickle.load(f)

    print("Visualizing the best genome...")

    # Draw the network (this will pop up a matplotlib window or save if filename given)
    draw_net(config, genome, filename="winner_network.png")

if __name__ == "__main__":
    visualize_winner()
