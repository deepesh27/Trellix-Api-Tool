import tkinter as tk
from tkinter import ttk

# Create the main window
root = tk.Tk()
root.title("Tkinter Tab Example")
root.geometry("400x300")

# Create a Notebook (tab container)
notebook = ttk.Notebook(root)

# Create frames for each tab
tab1 = ttk.Frame(notebook)
tab2 = ttk.Frame(notebook)

# Add tabs to the notebook
notebook.add(tab1, text="Tab 1")
notebook.add(tab2, text="Tab 2")

# Pack the notebook to fill the window
notebook.pack(expand=True, fill='both')

# Add some widgets to Tab 1
label1 = ttk.Label(tab1, text="This is Tab 1")
label1.pack(pady=20)

# Add some widgets to Tab 2
label2 = ttk.Label(tab2, text="This is Tab 2")
label2.pack(pady=20)

# Start the GUI event loop
root.mainloop()
