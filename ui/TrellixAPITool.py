# mvision-epo-api-py/ui/TrellixAPITool.py
import subprocess
import sys
import tkinter as tk
from tkinter import *
from tkinter import ttk
import json
import os

from PIL import ImageTk, Image

from callapi.CallAPI import CallAPI
from logger.logging_config import app_logger
import threading


class ToolTip:
    def __init__(self, widget):
        self.widget = widget
        self.tipwindow = None
        widget.bind("<Enter>", self.show_tip)
        widget.bind("<Leave>", self.hide_tip)

    def show_tip(self, event=None):
        value = self.widget.get()
        if value and not self.tipwindow:
            x, y, _, _ = self.widget.bbox("insert")
            x += self.widget.winfo_rootx() + 25
            y += self.widget.winfo_rooty() + 20
            self.tipwindow = tw = tk.Toplevel(self.widget)
            tw.wm_overrideredirect(True)
            tw.wm_geometry(f"+{x}+{y}")
            label = tk.Label(tw, text=value, background="#ffffe0", relief="solid", borderwidth=1)
            label.pack()

    def hide_tip(self, event=None):
        if self.tipwindow:
            self.tipwindow.destroy()
            self.tipwindow = None



# This file saves the users client credentials, scopes and API keys
CONFIG_FILE = 'config.json'

def load_config():
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, "r") as f:
            return json.load(f)
    return {}

def save_config(data):
    try:
        with open(CONFIG_FILE, 'w') as f:
            json.dump(data, f, indent=4)
        app_logger.info("Configuration saved successfully.")
    except Exception as e:
        app_logger.error(f"Error saving configuration: {e}")

def main():
    root = tk.Tk()
    root.title("Trellix API Tool")
    root.state('zoomed')

    icon_path = os.path.join(os.path.dirname(__file__), 'images', 'icon.ico')
    root.iconbitmap(icon_path)

    root.grid_rowconfigure(0, weight=1)
    root.grid_columnconfigure(0, weight=1)
    root.grid_columnconfigure(1, weight=1)

    client_id = ""
    client_secret = ""
    scopes = ""
    api_key = ""
    http_method = ""
    api_resource = ""
    initial_text = ""

    http_method_list = ["GET", "POST", "PATCH", "DELETE"]

    chatbot_agent_options = {
        "api_data": "Chat with API data",
        "openapi_spec": "Chat with Open API Spec",
        "log_analyzer": "Chat with Log Analyzer"
    }

    # These are actual API's name
    api_resource_list = ["agentdeploymenturls", "clientTaskAssignments", "clientTasks", "clientTaskSchedules", "clientTaskScheduleSettings",
                        "clientTaskSettings", "devices", "groups", "repositoryPackages", "tagGroups", "tags"]

    http_method_clicked = StringVar()
    http_method_clicked.set(http_method_list[0])

    api_resource_clicked = StringVar()
    api_resource_clicked.set(api_resource_list[0])

    resource_count_check = IntVar()
    resource_count_check.set(0)

    chatbot_agent_select = StringVar()
    chatbot_agent_select.set(list(chatbot_agent_options.keys())[0])

    def get_checkbox_state():
        is_checked = resource_count_check.get()
        if is_checked:
            api_resource_id_entry.config(state=tk.DISABLED)
            api_query_string_entry.config(state=tk.DISABLED)
        else:
            api_resource_id_entry.config(state=tk.NORMAL)
            api_query_string_entry.config(state=tk.NORMAL)

    def selected_http_method(value):
        return

    # Reverse mapping for display name to key
    display_to_key = {v: k for k, v in chatbot_agent_options.items()}

    def on_chat_combo_change(event):
        selected_display = chat_combo.get()
        selected_key = display_to_key[selected_display]
        print(f"Selected key: {selected_key}")
        chatbot_agent_select.set(selected_key)

    def selected_api_resource(value):
        return

    def call_tica_action():
        chatbot_agent_key = chatbot_agent_select.get()
        print('chatbot_agent_select ' + chatbot_agent_select.get())

        if chatbot_agent_key == "api_data":
            script_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'llm', 'api_data', 'api_data.py'))
            subprocess.Popen([sys.executable, "-m", "streamlit", "run", script_path, "--server.port=8501"])

        if chatbot_agent_key == "openapi_spec":
            script_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'llm', 'openapi_spec', 'openapi_spec.py'))
            subprocess.Popen([sys.executable, "-m", "streamlit", "run", script_path, "--server.port=8502"])
            
        if chatbot_agent_key == "log_analyzer":
            script_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'llm', 'log_analyzer', 'log_analyzer.py'))
            subprocess.Popen([sys.executable, "-m", "streamlit", "run", script_path, "--server.port=8503"])


    # TODO : AI (Added threading to not use main window thread for api call
    def call_api_ui_action():
        nonlocal client_id, client_secret, scopes, api_key, http_method, api_resource, initial_text
        global resource_id, api_query_string, api_resource_count

        client_id = client_id_entry.get()
        client_secret = client_secret_entry.get()
        scopes = scope_entry.get()
        api_key = api_key_entry.get()
        http_method = http_method_clicked.get()
        api_resource = api_resource_clicked.get()
        resource_id = api_resource_id_entry.get()
        api_query_string = api_query_string_entry.get()
        api_resource_count = resource_count_check.get()

        # Save config on button click
        save_config({
            "client_id": client_id_entry.get(),
            "client_secret": client_secret_entry.get(),
            "scopes": scope_entry.get(),
            "api_key": api_key_entry.get()
        })

        status_label.config(text="Executing request...")

        def task():
            call_api = CallAPI()
            data = call_api.invoke_api_ui(
                client_id, client_secret, scopes, api_key, http_method,
                api_resource, resource_id, api_query_string, api_resource_count
            )
            api_output_text.after(0, lambda: (
                api_output_text.delete("1.0", tk.END),
                api_output_text.after(200, lambda: api_output_text.insert(tk.END, data)),
                # api_output_text.insert(tk.END, data)
                status_label.config(text="Done")
            ))

        threading.Thread(target=task).start()



    ####################################### UI ######################################################

    label_frame1 = tk.LabelFrame(root, text="Enter Client Credentials", padx=5, pady=10,
                                 font=("TkDefaultFont", 10, "bold"),
                                 labelanchor="n")
    label_frame1.grid(row=0, column=0, padx=20, pady=10, sticky='nsew')
    label_frame1.grid_columnconfigure(0, weight=0)
    label_frame1.grid_columnconfigure(1, weight=1)


    client_id_label = tk.Label(label_frame1, text = "CLIENT ID ")
    client_id_label.grid(row = 0, column = 0, sticky = 'w' )
    client_secret_label = tk.Label(label_frame1, text = "CLIENT SECRET ")
    client_secret_label.grid(row = 1, column = 0, sticky ='w', pady=10)
    scopes_label = tk.Label(label_frame1, text = "SCOPES")
    scopes_label.grid(row = 2, column = 0, sticky ='w')
    api_key_label = tk.Label(label_frame1, text = "API KEY")
    api_key_label.grid(row=3, column=0, sticky ='w', pady =10)
    http_method_label = tk.Label(label_frame1, text = "HTTP METHOD")
    http_method_label.grid(row =4, column = 0, sticky ='w', pady=5)
    api_resource_label = tk.Label(label_frame1, text = "API RESOURCE")
    api_resource_label.grid(row=5, column=0, sticky ='w')
    api_resource_id_label= tk.Label(label_frame1, text ="RESOURCE ID")
    api_resource_id_label.grid(row=6, column=0, sticky='w', pady = 5)
    api_query_string_label = tk.Label(label_frame1, text="QUERY STRING")
    api_query_string_label.grid(row=7, column=0, sticky='w', pady=10)
    api_resource_count = tk.Label(label_frame1, text="RESOURCE COUNT")
    api_resource_count.grid(row=8, column=0, sticky='w', pady=5)

    client_id_entry = tk.Entry(label_frame1)
    client_id_entry.grid(row=0, column=1, padx = (25,5), sticky = 'we')
    ToolTip(client_id_entry)

    client_secret_entry = tk.Entry(label_frame1)
    client_secret_entry.grid(row=1, column=1, padx = (25,5), sticky = 'we')
    ToolTip(client_secret_entry)

    scope_entry = tk.Entry(label_frame1)
    scope_entry.grid(row=2, column=1, padx= (25,5), sticky = 'we')
    ToolTip(scope_entry)

    api_key_entry = tk.Entry(label_frame1)
    api_key_entry.grid(row=3, column=1, padx= (25,5), sticky ='we')

    http_method_drop = tk.OptionMenu(label_frame1, http_method_clicked, *http_method_list, command=selected_http_method )
    http_method_drop.config(width=7)
    http_method_drop.grid(row=4, column=1, padx = 21, sticky = 'w')

    api_resource_drop = tk.OptionMenu(label_frame1, api_resource_clicked, *api_resource_list, command=selected_http_method )
    api_resource_drop.config(width=25)
    api_resource_drop.grid(row=5, column=1, padx = 21, sticky = 'w', pady=10)

    api_resource_id_entry = tk.Entry(label_frame1, width=31)
    api_resource_id_entry.grid(row=6, column=1, padx=25, sticky ='w', pady = 5)

    api_query_string_entry = tk.Entry(label_frame1)
    api_query_string_entry.grid(row=7, column=1, padx= (25,5), sticky ='we', pady=10)

    api_resource_count_check = tk.Checkbutton(label_frame1, text ="ALL", variable=resource_count_check, command=get_checkbox_state )
    api_resource_count_check.grid(row=8, column=1, padx=20, sticky ='w', pady=5)


    # Create a sub-frame in column 1
    sub_frame = tk.Frame(label_frame1)
    sub_frame.grid(row=9, column=1, sticky='w')

    # Place EXECUTE button and status label side by side in sub-frame
    send_button = tk.Button(sub_frame, text="EXECUTE", command=call_api_ui_action, width=23)
    send_button.grid(row=0, column=0, padx= (21,0), pady=30, sticky = 'w')

    status_label = tk.Label(sub_frame, text="", fg="blue", width= 25, anchor='w')
    status_label.grid(row=0, column=1, padx=24, sticky='w')

    sub_frame_chat = tk.Frame(label_frame1)
    sub_frame_chat.grid(row =10, column =1, sticky ='w')

    #Trellix intelligence chat assistance button
    ask_tica_button = tk.Button(sub_frame_chat, text = "Trellix Chat bot", command=call_tica_action)
    ask_tica_button.config(width=23)
    ask_tica_button.grid(row=0, column=0, padx = 21, sticky = 'w')


    chat_combo = ttk.Combobox(sub_frame_chat, values = list(chatbot_agent_options.values()) ,
                              width= 23,
                              state="readonly")
    chat_combo.set(list(chatbot_agent_options.values())[0])  # select the first option as default
    chat_combo.grid(row=0, column=1, padx=10, sticky='w')
    chat_combo.bind("<<ComboboxSelected>>", on_chat_combo_change)

    # Configure row 11 and columns to expand
    label_frame1.grid_rowconfigure(11, weight=1)

    # Create and place the new frame
    image_frame = tk.Frame(label_frame1, bg="#e0e0e0", height=100)
    image_frame.grid(row=11, column=0, columnspan=2, sticky='nsew', pady=(100, 100))

    # After creating image_frame
    def set_bg_image():
        width = image_frame.winfo_width()
        height = image_frame.winfo_height()
        if width > 1 and height > 1:
            image_path = os.path.join(os.path.dirname(__file__), 'images', 'trellix_image.png')
            img = Image.open(image_path)
            img = img.resize((width, height), Image.LANCZOS)
            img_tk = ImageTk.PhotoImage(img)
            img_label = tk.Label(image_frame, image=img_tk)
            img_label.image = img_tk  # Keep a reference
            img_label.place(relx=0, rely=0, relwidth=1, relheight=1)

    image_frame.after(100, set_bg_image)


    label_frame2 = tk.LabelFrame(root, text="API OUTPUT", padx=5, pady=10, font=("TkDefaultFont", 10, "bold"),
                                 labelanchor="n")
    label_frame2.grid(row=0, column=1, padx=20, pady=10, sticky='nsew')
    label_frame2.grid_rowconfigure(0, weight=1)
    label_frame2.grid_columnconfigure(0, weight=1)

    api_output_text = tk.Text(label_frame2, wrap='word')
    api_output_text.insert(tk.END, initial_text)
    api_output_text.grid(row=0, column=0, sticky='nsew' )

    scrollbar = tk.Scrollbar(label_frame2, orient='vertical', command=api_output_text.yview)
    scrollbar.grid(row=0, column=1, sticky='ns')
    api_output_text.config(yscrollcommand=scrollbar.set)

    # Load config and pre-populate fields
    config = load_config()
    client_id_entry.insert(0, config.get("client_id", ""))
    client_secret_entry.insert(0, config.get("client_secret", ""))
    scope_entry.insert(0, config.get("scopes", ""))
    api_key_entry.insert(0, config.get("api_key", ""))

    root.mainloop()

if __name__ == "__main__":
    main()