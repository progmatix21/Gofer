import tkinter as tk
from tkinter import ttk
from tkscrolledframe import ScrolledFrame
from tkinter import *
from tkinter import scrolledtext
from tkinter.messagebox import showinfo
from pydantic_ai.models.openai import OpenAIModel
from pydantic_ai.providers.openrouter import OpenRouterProvider
from pydantic_ai import Agent
import os
from pydantic_ai.usage import UsageLimits


from tktooltip import ToolTip

import yaml

# Set width and height variables for the root window and the scrolled frame
width=950   
height=850

# Initialize the root window
root = tk.Tk()
root.title("Gofer your friendly AI agent")
root.geometry(f"{width}x{height}")  # Set the root window size
root.resizable(0,0)   # Restricting root window to change its size


# Create a scrolled frame widget from the root frame and use the width and height variables
scrolled_root = ScrolledFrame(root, 
width=width, 
height=height-10
)
scrolled_root.pack(side="top", expand=0, fill="both")

# Create a frame within the scrolled frame to fit inside it
inner_frame = scrolled_root.display_widget(tk.Frame)

# -------------------------------
# Create a Header frame using the inner frame
header_frame = tk.Frame(inner_frame, bd=2, relief=tk.RIDGE)
header_frame.pack(fill="both", expand=0)

# Create a heading inside the header frame using the Label widget
header = tk.Label(header_frame, text="Gofer Your friendly AI agent", font = ("Arial",24), justify="left",anchor='w',fg="#ff7566")

# Fit the header inside the header frame using the grid layout
header.grid(row=0, column=0 , sticky='w')  


# Create a label widget to hold the usage instructions
instructions = tk.Label(header_frame, text="Steps to use app:\n 1. Select a model from the list.\n \
2. Select a system prompt after selecting a model.\n 3. Select a user prompt after selecting system prompt and click Submit button.\n \
Note: Select user prompts with matching system prompts for best results.\n", justify="left",
width=65,font=("Arial",15))

# Fit the instructions in the header frame using the grid layout
instructions.grid(row=1, column=0, sticky=tk.W, columnspan=2)

# Read the YAML prompts file
with open('prompts.yml','r') as file:
    yaml_lines = yaml.safe_load(file)

# Function to disable button
def disable_button():
    submit_button.config(state='disabled')

# Function to enable button
def enable_button():
    submit_button.config(state='normal')

# -------------------------------
# Radio button frame
rb_frame = tk.Frame(inner_frame, bd=2, relief=tk.RIDGE)
rb_frame.pack(fill="both", expand=0)  # pack the radio button frame in place

# Create a label to make the header of the radio button frame
label = tk.Label(rb_frame, text="Select a model.", font=("Arial",15,"bold"), fg="#ff7566")#fg="#ffc800")#)fg="#bee4ff"

# Create a grid layout and fit the heading of the radio button frame
label.grid(row=0, column=0, padx=10, pady=10, columnspan = 2, sticky = tk.W)

# Initialize the selection variables to None first
select_model = None
system_prompt_selected_indices = None
user_prompt_selected_indices = None

# Function to implement radio button functionality
def show_selected_model():
    
    # Declaring a set of global variables that can be used in any function
    global select_model
    global model
    global model_tooltip
    select_model=selected_model.get()
    
    # checking if all options are selected before activating the submit button
    if all([select_model, system_prompt_selected_indices, user_prompt_selected_indices]):
        enable_button()
    else:
        disable_button()
    
    print("Selected model: ",select_model)
    print("Selected system prompt indices: ",system_prompt_selected_indices)
    print("Selected user prompt indices: ",user_prompt_selected_indices)
    
    # Initialize an Openrouter model from the list of LLMs in the YAML file
    model = OpenAIModel(
        yaml_lines['models'][select_model]['name'],
        provider = OpenRouterProvider(api_key=os.getenv("OPENROUTER_API_KEY")), # get the environment variable that contains the API key
    )


# Initialize a tk variable to accept selected model as a string variable
selected_model = tk.StringVar(value=-1)  # Assign an unrelated value to keep options deselected


# radio buttons created from the model list
for i,model in enumerate(yaml_lines['models'],start=0):
    r = tk.Radiobutton(
        rb_frame,
        text=model,
        value=model,
        variable=selected_model,
        command=show_selected_model
    )
    # Grid layout is more accurate in placing widgets and hence preferred over pack
    r.config(font=("Arial", 12, "bold"))

    r.grid(row=1, column=i, padx=10, pady=10, sticky=tk.W)
    # Assign a tooltip to each of the radio buttons
    ToolTip(r, msg=yaml_lines['models'][model]['description'])



# --------------------------------------
# System Prompt Listbox frame

# Create a system prompt frame using the inner frame
sys_prompt_frame = tk.Frame(inner_frame, bd=2, relief=tk.RIDGE)

# Pack the system prompt frame below the radio button frame with width extending to edges
sys_prompt_frame.pack(fill=tk.BOTH, expand=1)


# List label as a heading over the list box containing system prompts
list_label = tk.Label(
    sys_prompt_frame,
    text = "Select a system prompt.",
    font = ("Arial",15,"bold"),
    justify="left", # left justify list label to make it lie on the left
    anchor="w",
    fg="#ff7566"
)

# Pack the heading list label in the right place
list_label.pack(padx=10,pady=10,anchor = "w", fill=tk.BOTH, expand=True)

# Unicode character for listbox bullet symbol
b =  "\u2726 " 

# Add bullets to the prompts
bulleted_system_prompts = list(map(lambda s: b+s,yaml_lines['system-prompts'].values()))

system_prompt_keys = list(yaml_lines['system-prompts'].keys())

#print("Bulleted system prompts: ",bulleted_system_prompts)

# Convert the tuple of system prompts into a list variable for using in the list box
list_variable = tk.Variable(value=bulleted_system_prompts)


# system prompt listbox to hold all the system prompts
sys_prompt_listbox = tk.Listbox(
    sys_prompt_frame,
    listvariable = list_variable,
    height=5,
    width=61,#450,
    borderwidth=5,
    relief="ridge",
    activestyle="dotbox",
    selectmode=tk.SINGLE,
    exportselection=False
)

# colorize alternate lines of the list box
for i in range(0,len(yaml_lines['system-prompts']),2):
    sys_prompt_listbox.itemconfigure(i, background='#f0f0ff')

# Assign a font type and a font size to the system prompt listbox
sys_prompt_listbox.config(font=("Comic Sans", 12))

# Listbox changed to fill frame horizontally and vertically
sys_prompt_listbox.pack(padx=5, pady=5, fill=tk.BOTH, expand=1, side="left")


# Function to handle system prompt selection
def handle_item_select(event):

    # Declare the global variables for easy accessibility in all functions
    global system_prompt_selected_indices
    global agent
    global selected_system_prompts

    # To ensure proper selection of listbox widget options
    if not event.widget.curselection():
        return

    # Assign the selected option to a variable where selection is performed based on indices
    system_prompt_selected_indices = sys_prompt_listbox.curselection()

    # Keeping selected option selected always
    if system_prompt_selected_indices:
        sys_prompt_listbox.select_set(system_prompt_selected_indices[0])
    
    # Select the system prompts based on the currently selected indices
    selected_system_prompts = ",".join([sys_prompt_listbox.get(i) for i in system_prompt_selected_indices])

    #print("Selected system prompts: ",selected_system_prompts)
    

    # Checking if radio button, and the two list boxes are selected to activate submit button
    if all([select_model, system_prompt_selected_indices, user_prompt_selected_indices]):        
        enable_button()
    else:
        disable_button()
    
    # Printing the selected options on the terminal to show they are selected
    print("Selected model: ",select_model)
    print("Selected system prompt indices: ",system_prompt_selected_indices)
    print("Selected user prompt indices: ",user_prompt_selected_indices)
    

# Bind the action function to the listbox
sys_prompt_listbox.bind("<<ListboxSelect>>", handle_item_select)


# Configuring the grid to allow row and column expansion
sys_prompt_frame.grid_rowconfigure(0,weight=1)
sys_prompt_frame.grid_columnconfigure(0,weight=1)


# --------------------------------------
# User listbox frame

# Create a user prompt frame as an instance of the inner frame
user_prompt_frame = tk.Frame(inner_frame, bd=2, relief=tk.RIDGE)
user_prompt_frame.pack(fill=tk.BOTH, expand=1)


# Add bullets to the prompts
bulleted_user_prompts = list(map(lambda s: b+s,yaml_lines['user-prompts'].values()))

# User prompt list converted into a tkinter variable
user_list_variable = tk.Variable(value=bulleted_user_prompts)


# List label to hold the heading of the user prompt frame
user_list_label = tk.Label(
    user_prompt_frame,
    text = "Select a user prompt.",
    font = ("Arial",15,"bold"),
    justify = "left",
    anchor="w",
    fg="#ff7566"     
)

# Pack the user list label at the top of the user frame
user_list_label.pack(padx=10,pady=10,side=tk.TOP,fill=tk.BOTH, expand=True) #, anchor='w')

# Initialize a listbox containing all the user prompts
user_listbox = tk.Listbox(
    user_prompt_frame,
    listvariable = user_list_variable,
    height=5,
    width=89,#450,
    borderwidth=5,
    relief="ridge",
    activestyle="dotbox",
    exportselection=False,
    selectmode=tk.SINGLE
)

# colorize alternate lines of the list box
for i in range(0,len(yaml_lines['user-prompts']),2):
    user_listbox.itemconfigure(i, background='#f0f0ff')

# Give a font size and font style to the user prompt listbox
user_listbox.config(font=("Comic Sans", 12))

# Pack the user listbox below the system prompt frame
user_listbox.pack(padx=5, pady=5,fill=tk.BOTH, expand=True)

# Function to handle user prompt selection
def handle_user_item_select(event):

    # Declare global variables to ensure easy access in all functions
    global user_prompt_selected_indices
    global selected_user_prompts
    
    # To ensure proper option selection in user prompt listbox
    if not event.widget.curselection():
        return

    # Keeping selected option always selected
    user_prompt_selected_indices = user_listbox.curselection()
    
    # Keeping selected option always selected
    if user_prompt_selected_indices:
        user_listbox.select_set(user_prompt_selected_indices)

    # User prompts selected based on the selected indices
    selected_user_prompts = ",".join([user_listbox.get(i) for i in user_prompt_selected_indices])


    # Check if all the three menus are selected to proceed with the activation of submit button
    if all([select_model, system_prompt_selected_indices, user_prompt_selected_indices]):        
        enable_button()
    else:
        disable_button()
    
    # Print the selected radio button and the two listbox options
    print("Selected model: ",select_model)
    print("Selected system prompt indices: ",system_prompt_selected_indices)
    print("Selected user prompt indices: ",user_prompt_selected_indices)


# Bind the user listbox to its action function
user_listbox.bind("<<ListboxSelect>>", handle_user_item_select)


# --------------------------------------
# Button frame

# Create a button frame
button_frame = tk.Frame(inner_frame, bd=2, relief=tk.RIDGE)

# Pack the button frame fitting the width of the window
button_frame.pack(fill="both", expand=False)

# Function to enable submit button
def enable_submit_button():

    text_area.configure(state="normal") # change text area to editable mode

    # if text area contains previous answer clear it first
    text_area.delete('1.0',tk.END)
    
    agent = Agent(model, system_prompt = selected_system_prompts[2:])

    # Enable result after selecting the user prompt

    # Catch the error message in the try-except block and print it as output in text area
    try:
        result = agent.run_sync(selected_user_prompts[2:],usage_limits=UsageLimits(response_tokens_limit=1500))
        text_area.insert(tk.INSERT, result.output)  # insert outputted result in text area of app
        text_area.configure(state="disabled") # change text area to uneditable mode
    
    except Exception as e:
        text_area.insert(tk.INSERT, f"An unexpected error occurred: {e}")

    # Configure the submit button as disabled after giving out the output
    submit_button.configure(state="disabled")


# Create a submit button to fit inside the button frame
submit_button = tk.Button(
    button_frame,
    text="Submit",
    state='disabled',
    command=enable_submit_button)


# Pack the button with the appropriate padding
submit_button.pack(padx=5, pady=5)

# --------------------------------------
# Output frame

# Create an output frame to hold the text area
output_frame = tk.Frame(inner_frame, bd=2, relief=tk.RIDGE, height=4)# width=756, height=200)

# Pack the output frame
output_frame.pack(fill='both',expand=True)

# Create an output label for the output frame
# Print the output label of the output frame on top of the text area
output_label = tk.Label(
    output_frame,
    text = "Result",
    font = ("Arial",15,"bold"),
    justify="left", # left justify list label to make it lie on the left
    anchor="w",
    fg="#ff7566"
)

# Pack or place the output label in the output frame
output_label.pack(padx=10, pady=10, side=tk.TOP,fill='both', expand=True)


# Create a scrolled text widget to hold and display the output
text_area = scrolledtext.ScrolledText(output_frame, wrap=tk.WORD,font = ("Arial",15,"bold"),state="disabled")
text_area.pack(pady=10, padx=10, fill='both', expand=True)


# To make the widget appear in focus when the application starts
text_area.focus()

# Run the tkinter event loop
root.mainloop()