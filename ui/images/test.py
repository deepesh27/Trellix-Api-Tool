import tkinter as tk

# --- Configuration ---
# <<< Try changing this value (e.g., 400 or 800) >>>
FIXED_LF_WIDTH = 800

LF_BG_COLOR = 'lightgrey'
ROOT_BG_COLOR = 'white'
LF_TEXT = "Data Entry (Place)"

# --- Setup ---
root = tk.Tk()
root.title(f"LabelFrame Width: {FIXED_LF_WIDTH} (Place - Reliable)")
root.configure(bg=ROOT_BG_COLOR)

# --- Maximize ---
try:
    root.state('zoomed')
except tk.TclError:
    try:
        root.attributes('-zoomed', True)
    except tk.TclError:
        print("Warning: Could not automatically maximize window...")
        # Fallback geometry adjusted
        root.geometry(f"{max(1200, FIXED_LF_WIDTH + 100)}x800")

# --- Create the LabelFrame ---
label_frame = tk.LabelFrame(
    root,
    text=LF_TEXT,
    padx=15,
    pady=15,
    bg=LF_BG_COLOR
)

# --- Place the LabelFrame using place() ---
# This directly controls position and size
label_frame.place(
    x=0,
    y=0,
    anchor='nw',          # Anchor at top-left
    width=FIXED_LF_WIDTH, # *** Explicitly set absolute width ***
    relheight=0.5         # Set relative height (50%)
)

# --- Create and Place Entry Widget inside LabelFrame ---
# You can use pack or grid inside the LabelFrame now
entry_widget = tk.Entry(
    label_frame,
    font=('Arial', 11)
)
# Using pack is simple here
entry_widget.pack(fill='x', expand=False, pady=5, padx=5)

# --- Main Loop ---
root.mainloop()