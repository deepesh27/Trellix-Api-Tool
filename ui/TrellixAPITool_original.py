# This is the main class to load the UI
# All the APIs call will happen from here

#This examples is with text box, later i will change into scroll box

import tkinter as tk
from tkinter import *
from pathlib import *

from callapi.CallAPI import CallAPI
from logger.logging_config import app_logger

root = tk.Tk()
root.title("Trellix API Tool")
root.state('zoomed')

root.grid_rowconfigure(0, weight=1)
root.grid_columnconfigure(0, weight=1)

# root.grid_rowconfigure(1, weight=1)
root.grid_columnconfigure(1, weight=1)
#root.resizable(0, 0)

#Declare variables here
client_id = ""
client_secret = ""
scopes = ""
api_key = ""
http_method = ""
api_resource = ""

initial_text = ""

# Declare constant list here
http_method_list = ["GET", "POST", "PATCH", "DELETE"]
# These are not used as of now
api_scopes_list = ["epo.agtdp.r", "epo.tasks.r", "epo.tasks.w", "epo.device.r", "epo.device.w",
                     "epo.grps.r", "epo.grps.w", "epo.repo.r",  "epo.tags.r", "epo.tags.w",
                     "epo.taggroup.r","epo.taggroup.w"]

#List of api resources, now they are configured here in next step i will make them externalized

api_resource_list = ["agentdeploymenturls", "clientTaskAssignments", "clientTasks", "clientTaskSchedules", "clientTaskScheduleSettings",
                     "clientTaskSettings", "devices", "groups", "repositoryPackages", "tagGroups", "tags"]



http_method_clicked = StringVar()
http_method_clicked.set(http_method_list[0])

api_resource_clicked = StringVar()
api_resource_clicked.set(api_resource_list[0])

resource_count_check = IntVar()
resource_count_check.set(0)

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

def selected_api_resource(value):
    return

def call_api_ui_action():

    #set the variable here which needs to be sent to another module
    # what will happen if we don't set the variable as global here
    global client_id, client_secret, scopes, api_key, http_method, api_resource, initial_text, resource_id
    global api_query_string, api_resource_count


    # app_logger.info("Calling the api now...")
    client_id = client_id_entry.get()
    client_secret = client_secret_entry.get()
    scopes = scope_entry.get()
    api_key = api_key_entry.get()
    http_method = http_method_clicked.get()
    api_resource = api_resource_clicked.get()
    resource_id = api_resource_id_entry.get()
    api_query_string = api_query_string_entry.get()
    api_resource_count = resource_count_check.get()

    final_string = (client_id +"\n" + client_secret + "\n"+ scopes + "\n" + api_key +
                    "\n" + http_method +"\n" + api_resource + "\n" + resource_id)

    # test_label.config(text=final_string)

    call_api = CallAPI()
    data = call_api.invoke_api_ui(client_id, client_secret, scopes, api_key, http_method,
                                  api_resource, resource_id, api_query_string , api_resource_count)
    api_output_text.delete("1.0", tk.END)
    api_output_text.insert(tk.END, data)
    return



label_frame1 = tk.LabelFrame(root, text="Enter Client Credentials", padx=5, pady=10)  #Padding inside the frame
label_frame1.grid(row=0, column=0, padx=20, pady=20, sticky='nsew')   # Padding outside the frame

label_frame1.grid_columnconfigure(0, weight=0) # Column for labels, should not expand (default is 0, but explicit is fine)
label_frame1.grid_columnconfigure(1, weight=1)

#Client credentials labels
client_id_label = tk.Label(label_frame1, text = "CLIENT ID ")
client_id_label.grid(row = 0, column = 0, sticky = 'w')
client_secret_label = tk.Label(label_frame1, text = "CLIENT SECRET ")
client_secret_label.grid(row = 1, column = 0, sticky ='w', pady=10)
scopes_label = tk.Label(label_frame1, text = "SCOPES")
scopes_label.grid(row = 2, column = 0, sticky ='w')
api_key_label = tk.Label(label_frame1, text = "API KEY")
api_key_label.grid(row=3, column=0, sticky ='w', pady =10)

http_method_label = tk.Label(label_frame1, text = "HTTP METHOD")
http_method_label.grid(row =4, column = 0, sticky ='w', pady=5)
# http_method_selected_label = tk.Label(label_frame1, text = http_method_clicked.get() +" method is selected")
# http_method_selected_label.grid(row = 3, column = 1, padx = 220, pady=15, sticky = 'w')
api_resource_label = tk.Label(label_frame1, text = "API RESOURCE")
api_resource_label.grid(row=5, column=0, sticky ='w')
# api_resource_selected_label = tk.Label(label_frame1, text = api_resource_clicked.get() +" resource is selected")
# api_resource_selected_label.grid(row = 4, column = 1, padx = 220, pady=10, sticky = 'w')
api_resource_id_label= tk.Label(label_frame1, text ="RESOURCE ID")
api_resource_id_label.grid(row=6, column=0, sticky='w', pady = 5)
api_query_string_label = tk.Label(label_frame1, text="QUERY STRING")
api_query_string_label.grid(row=7, column=0, sticky='w', pady=10)
api_resource_count = tk.Label(label_frame1, text="RESOURCE COUNT")
api_resource_count.grid(row=8, column=0, sticky='w', pady=5)


#Client credentials entry boxes
client_id_entry = tk.Entry(label_frame1)
client_id_entry.grid(row=0, column=1, padx = 25, sticky = 'we')
client_secret_entry = tk.Entry(label_frame1)
client_secret_entry.grid(row=1, column=1, padx = 25, sticky = 'we')
scope_entry = tk.Entry(label_frame1)
scope_entry.grid(row=2, column=1, padx=25, sticky = 'we')
api_key_entry = tk.Entry(label_frame1)
api_key_entry.grid(row=3, column=1, padx=25, sticky ='we')

#we can call same method as well for all the dropdowns
http_method_drop = tk.OptionMenu(label_frame1, http_method_clicked, *http_method_list, command=selected_http_method )
http_method_drop.config(width=7)
http_method_drop.grid(row=4, column=1, padx = 21, sticky = 'w')

api_resource_drop = tk.OptionMenu(label_frame1, api_resource_clicked, *api_resource_list, command=selected_http_method )
api_resource_drop.config(width=25)
api_resource_drop.grid(row=5, column=1, padx = 21, sticky = 'w', pady=10)

api_resource_id_entry = tk.Entry(label_frame1, width=31)
api_resource_id_entry.grid(row=6, column=1, padx=25, sticky ='w', pady = 5)

api_query_string_entry = tk.Entry(label_frame1)
api_query_string_entry.grid(row=7, column=1, padx=25, sticky ='we', pady=10)

api_resource_count_check = tk.Checkbutton(label_frame1, text ="ALL", variable=resource_count_check, command=get_checkbox_state )
api_resource_count_check.grid(row=8, column=1, padx=20, sticky ='w', pady=5)



send_button = tk.Button(label_frame1, text = "CALL API", command=call_api_ui_action)
send_button.config(width=23)
send_button.grid(row=9, column=1, padx = 21, pady=30, sticky = 'w')


#Test label, it can be deleted
#TODO
# test_label = tk.Label(label_frame1, text ='**')
# test_label.grid(row=10, column=1, sticky='w')


# fileName= Path(__file__).parent.parent.absolute()/"output"/"groups.json"
# with open(fileName, 'r', encoding='utf-8') as f:
#     initial_text =f.read()



label_frame2 = tk.LabelFrame(root, text="API OUTPUT", padx=5, pady=5)  #Padding inside the frame
label_frame2.grid(row=0, column=1, padx=20, pady=20, sticky='nsew')
label_frame2.grid_rowconfigure(0, weight=1)
label_frame2.grid_columnconfigure(0, weight=1)

api_output_text = tk.Text(label_frame2, wrap='word')  #, bg='lightyellow'
api_output_text.insert(tk.END, initial_text)
api_output_text.grid(row=0, column=0, sticky='nsew' )

# Create the vertical Scrollbar
scrollbar = tk.Scrollbar(label_frame2, orient='vertical', command=api_output_text.yview)
scrollbar.grid(row=0, column=1, sticky='ns')
# Link Text widget to scrollbar
api_output_text.config(yscrollcommand=scrollbar.set)

root.mainloop()