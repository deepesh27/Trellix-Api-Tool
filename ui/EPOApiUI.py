import tkinter as tk
from tkinter import ttk  # Import themed widgets for better appearance

# --- Create the main window ---
root = tk.Tk()
root.title("Three Frames Layout (Stacked & Horizontal)")

# Attempt to maximize the window on startup
try:
    # 'zoomed' state maximizes the window across platforms
    root.state('zoomed')
except tk.TclError:
    # Provide a fallback for systems where 'zoomed' might not be fully supported
    # Get screen dimensions
    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()
    # Set geometry to fill the screen (might show behind taskbars on some OS)
    root.geometry(f"{screen_width}x{screen_height}+0+0")
    print("Note: 'zoomed' state failed, using geometry fallback.")


# --- Create and place the first LabelFrame (Top-Left) ---
label_frame1 = ttk.LabelFrame(root, text="Frame 1", padding=(10, 5))
# Place in row 0, column 0
label_frame1.grid(row=0, column=0, padx=10, pady=(10, 5), sticky='nsew') # pady top=10, bottom=5

# --- Create widgets inside the first LabelFrame ---
entry_label1 = ttk.Label(label_frame1, text="Input 1:")
entry_label1.grid(row=0, column=0, padx=5, pady=5, sticky='w')
entry_box1 = ttk.Entry(label_frame1)
entry_box1.grid(row=0, column=1, padx=5, pady=5, sticky='ew')
label_frame1.grid_columnconfigure(1, weight=1) # Configure internal column expansion

# --- Create and place the second LabelFrame (Bottom-Left) ---
label_frame2 = ttk.LabelFrame(root, text="Frame 2", padding=(10, 5))
# Place in row 1, column 0 (below Frame 1)
label_frame2.grid(row=1, column=0, padx=10, pady=(5, 10), sticky='nsew') # pady top=5, bottom=10

# --- Create widgets inside the second LabelFrame ---
entry_label2 = ttk.Label(label_frame2, text="Input 2:")
entry_label2.grid(row=0, column=0, padx=5, pady=5, sticky='w')
entry_box2 = ttk.Entry(label_frame2)
entry_box2.grid(row=0, column=1, padx=5, pady=5, sticky='ew')
label_frame2.grid_columnconfigure(1, weight=1) # Configure internal column expansion

# --- Create and place the third LabelFrame (Right) ---
label_frame3 = ttk.LabelFrame(root, text="Frame 3", padding=(10, 5))
# Place in row 0, column 1, spanning 2 rows
label_frame3.grid(row=0, column=1, rowspan=2, padx=10, pady=10, sticky='nsew')

# --- Create widgets inside the third LabelFrame ---
entry_label3 = ttk.Label(label_frame3, text="Input 3:")
entry_label3.grid(row=0, column=0, padx=5, pady=5, sticky='w')
entry_box3 = ttk.Entry(label_frame3)
entry_box3.grid(row=0, column=1, padx=5, pady=5, sticky='ew')
label_frame3.grid_columnconfigure(1, weight=1) # Configure internal column expansion


# --- Configure root window grid weights ---
# Configure column weights: column 0 (Frames 1&2) gets less weight than column 1 (Frame 3)
root.grid_columnconfigure(0, weight=1) # Column for Frame 1 & 2
root.grid_columnconfigure(1, weight=3) # Column for Frame 3 (takes 3x more horizontal space on expansion)

# Configure row weights: allow both rows containing Frames 1 & 2 to expand vertically
root.grid_rowconfigure(0, weight=1) # Row for Frame 1
root.grid_rowconfigure(1, weight=1) # Row for Frame 2


# --- Start the Tkinter event loop ---
root.mainloop()
