import tkinter as tk

root = tk.Tk()
root.title("Scrollbar Example with Grid")
root.geometry("400x300")

# Create a Frame to hold the Text and Scrollbar
frame = tk.Frame(root)
frame.grid(row=0, column=0, sticky='nsew')

# Make the frame expandable
root.grid_rowconfigure(0, weight=1)
root.grid_columnconfigure(0, weight=1)

# Create the Text widget
text = tk.Text(frame, wrap='word')
text.grid(row=0, column=0, sticky='nsew')

# Create the vertical Scrollbar
scrollbar = tk.Scrollbar(frame, orient='vertical', command=text.yview)
scrollbar.grid(row=0, column=1, sticky='ns')

# Link Text widget to scrollbar
text.config(yscrollcommand=scrollbar.set)

# Make the text area expandable inside the frame
frame.grid_rowconfigure(0, weight=1)
frame.grid_columnconfigure(0, weight=1)

# Insert sample text
for i in range(1, 101):
    text.insert(tk.END, f"This is line {i}\n")

root.mainloop()
