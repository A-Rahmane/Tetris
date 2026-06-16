import tkinter as tk

from game import Game
from renderer import Renderer

def main():
    root = tk.Tk()

    game = Game(root)
    Renderer(root, game)

    root.mainloop()

if __name__ == "__main__":
    main()