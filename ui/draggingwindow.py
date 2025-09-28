import tkinter as tk

class DragWindow:
    def __init__(self, root):
        self.root = root
        self.root.overrideredirect(True)  # Remove window decorations
        self.root.bind("<ButtonPress-1>", self.start_move)
        self.root.bind("<B1-Motion>", self.move_window)
        self.last_x = 0
        self.last_y = 0

    def start_move(self, event):
        self.last_x = event.x
        self.last_y = event.y

    def move_window(self, event):
        delta_x = event.x - self.last_x
        delta_y = event.y - self.last_y
        x = self.root.winfo_x() + delta_x
        y = self.root.winfo_y() + delta_y
        self.root.geometry(f"+{x}+{y}")

if __name__ == "__main__":
    root = tk.Tk()
    root.title("Draggable Window")
    DragWindow(root)

    label = tk.Label(root, text="Drag me!")
    label.pack(pady=20, padx=20)

    root.mainloop()