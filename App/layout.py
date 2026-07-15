from ttkbootstrap import Style
from ttkbootstrap.widgets import Button, Label
import tkinter as tk
from tkinter.scrolledtext import ScrolledText
from PIL import Image, ImageTk
from ttkbootstrap.constants import *
from tkinter import ttk


# Create main application window with ttkbootstrap

style = Style("yeti")

# Define custom styles before creating widgets
style.configure('Custom.TFrame', background='#FFFAE7')

style.configure("Pink.TFrame", background='#ffebcc',bordercolor='#3e8ad6')
style.configure("Pink.TLabel", background="#ffebcc", foreground="black", font=("Helvetica", 20))
style.configure('Custom.TLabelframe', background='#FFFAE7',bordercolor='#3e8ad6')
style.configure('Custom.TLabelframe.Label', background='#FFFAE7')
style.configure('Custom.TCheckbutton', background='#FFFAE7')
style.configure('Custom.TLabel', background='#FFFAE7')
style.configure('Custom.TEntry', fieldbackground='#FFFAE7', bordercolor='black')

# Set default font size for all widgets
default_font = ("Arial", 14)
style.configure('.', font=default_font)

root = style.master
root.geometry("1200x700")
root.title("Python Tutoring App")

# Set row and column weights so that the Frame expands to fill the entire window
root.rowconfigure(0, weight=1)
root.columnconfigure(0, weight=1)


# Creating a Welcome Page
welcome_frame = tk.Frame(root, bg='#FFFAE7')
welcome_frame.grid(row=0, column=0, sticky="nsew")

# Set the row and column weights of welcome_frame to center its child components
welcome_frame.rowconfigure(0, weight=1)
welcome_frame.columnconfigure(0, weight=1)

# Add an intermediate frame to welcome_frame for center alignment
center_frame = tk.Frame(welcome_frame, bg='#FFFAE7')
center_frame.grid(row=0, column=0)

center_frame.grid_columnconfigure(0, weight=1)
center_frame.grid_columnconfigure(1, weight=3)

left_welcome_frame=tk.Frame(center_frame)
left_welcome_frame.grid(row=0, column=0, sticky="nsew")

initial_image1 = Image.open("initial_image.png")
initial_image1 = initial_image1.resize((250, 400))
initial_image1 = ImageTk.PhotoImage(initial_image1)
initial_image_label1 = tk.Label(left_welcome_frame, image=initial_image1)
initial_image_label1.pack(side="top")

namelabel = tk.Label(
    left_welcome_frame,
    text=(
        "def developed_by():\n"
        "    print('Bahareh')\n"
        "    print('Fiona')\n"
        "    print('Haihua')\n"
        "    print('Kimia')\n"
        "    print('Mohamed')\n"
        "    print('Raphael')"
    ),
    font=("Helvetica", 14),
    bg='#FFFAE7',
    justify="left"
)
namelabel.pack(side="top")

right_welcome_frame=tk.Frame(center_frame)
right_welcome_frame.grid(row=0, column=1, sticky="nsew")
welcome_label_frame=ttk.Frame(right_welcome_frame, style="Pink.TFrame")
welcome_label_frame.pack(side='top')
welcome_label1 = ttk.Label(welcome_label_frame, text="Welcome, Learners!", style="Pink.TLabel")
welcome_label1.pack(side="top")


welcome_label2 = ttk.Label(welcome_label_frame, text="Prepare to embark on an exciting learning journey! The tasks are divided into three levels:\n\n"

                                                    "Level 1: Variables - Explore the basics of managing data.\n\n"
                                                    "Level 2: Loops - Discover the power of automation.\n\n"
                                                    "Level 3: Functions - Master efficient and reusable code.\n\n\n"
                                                    "Explore and Discover!\n"
                                                    "As you navigate through our platform, you'll notice that certain elements react when you hover over them.\n\n"
                                                    "Go ahead, give it a try!\n"
                                                    "You'll uncover more information and insights about our features.\n"
                                                    "We encourage you to experiment and explore—there's so much to discover.\n"
                                                    "Enjoy the experience and have fun learning!", font=("Helvetica", 14),justify="left",anchor="w",style="Pink.TLabel")

welcome_label2.pack(side="top")

start_button = Button(right_welcome_frame, text="\nStart Learning\n", bootstyle='SUCCESS', width=15)
start_button.pack(side="top", pady=(50,0))



home_frame = tk.Frame(root, bg='#FFFAE7')
home_frame.grid(row=0, column=0, sticky="nsew")


leftsideframe = tk.Frame(home_frame)


leftsideframe.pack(side='left', fill='y', expand=False)

level_frame = tk.Frame(leftsideframe, height=160)
level_frame.pack(side="top", anchor="nw")

# Load the image of "arrow.png" and "check.png"
arrow_icon = Image.open("arrow.png")
arrow_icon = arrow_icon.resize((45, 30))
arrow_photo = ImageTk.PhotoImage(arrow_icon)

check_icon = Image.open("check.png")
check_icon = check_icon.resize((45, 30))
check_photo = ImageTk.PhotoImage(check_icon)


# Placeholder labels in the first column with images
placeholder1 = tk.Label(level_frame, image=arrow_photo)
placeholder1.grid(row=0, column=0, padx=(10, 0), pady=(60, 10))

placeholder2 = tk.Label(level_frame, image=arrow_photo)
placeholder2.grid(row=1, column=0, padx=(10, 0), pady=(10, 10))
placeholder2.grid_remove()  # Hide the second placeholder

placeholder3 = tk.Label(level_frame, image=arrow_photo)
placeholder3.grid(row=2, column=0, padx=(10, 0), pady=(10, 0))
placeholder3.grid_remove()  # Hide the third placeholder




# Buttons in the second column
level1_button = Button(level_frame, text="Level 1", bootstyle='SUCCESS')
level1_button.grid(row=0, column=1, ipadx=8, padx=(15, 0), pady=(60, 10))

level2_button = Button(level_frame, text="Level 2", bootstyle='INFO')
level2_button.grid(row=1, column=1, ipadx=8, padx=(15, 0), pady=(10, 10))
level2_button.config(state=tk.DISABLED)

level3_button = Button(level_frame, text="Level 3", bootstyle='WARNING')
level3_button.grid(row=2, column=1, ipadx=8, padx=(15, 0), pady=(10, 0))
level3_button.config(state=tk.DISABLED)

image_frame = tk.Frame(leftsideframe)
image_frame.pack(side="bottom", padx=10, pady=10)

# Load images
initial_image = Image.open("initial_image.png")
initial_image = initial_image.resize((150, 250))
initial_image = ImageTk.PhotoImage(initial_image)

correct_image = Image.open("correct_image.png")
correct_image = correct_image.resize((150, 250))
correct_image = ImageTk.PhotoImage(correct_image)

incorrect_image = Image.open("incorrect_image.png")
incorrect_image = incorrect_image.resize((150, 250))
incorrect_image = ImageTk.PhotoImage(incorrect_image)

initial_image_label = tk.Label(image_frame, image=initial_image)
initial_image_label.pack(side="bottom")

correct_image_label = tk.Label(image_frame, image=correct_image)
correct_image_label.pack(side="bottom")
correct_image_label.pack_forget()

incorrect_image_label = tk.Label(image_frame, image=incorrect_image)
incorrect_image_label.pack(side="bottom")
incorrect_image_label.pack_forget()

correct_message_label = tk.Label(home_frame, text="", bg="green")
incorrect_message_label = tk.Label(home_frame, text="", bg="red")

main_frame = tk.Frame(home_frame)
main_frame.pack(side="left", fill="both", expand=True, padx=(10, 0), pady=10)

question_label = tk.Label(main_frame, text="Solve the following python tasks:", font=("Helvetica", 16))
question_label.pack(side='top', anchor="center")

questionframe = tk.Frame(main_frame)
questionframe.pack(fill='both', padx=10, pady=(20, 5), side=tk.TOP, expand=True)
questionframe.pack_propagate(False)
questionscrollbar = tk.Scrollbar(questionframe)
questionscrollbar.pack(side='right', fill='y')
question_entry = tk.Text(questionframe, wrap='word', yscrollcommand=questionscrollbar.set, state=tk.DISABLED)
question_entry.pack(side='left', fill='both', expand=True)
questionscrollbar.config(command=question_entry.yview)

containerfeedbackframe = tk.Frame(main_frame)
containerfeedbackframe.pack(side='top', anchor="s", expand=False, padx=0, fill="both")

containerframe = tk.Frame(containerfeedbackframe)
feedback_frame = tk.Frame(containerfeedbackframe, width=300)

containerframe.pack(side='right', anchor="s", expand=True, pady=30)

answer_frame = tk.Frame(containerframe)
actions_buttons_frame = tk.Frame(containerframe)
answer_frame.pack(side='top', expand=True, pady=10)
actions_buttons_frame.pack(side='top', pady=10)

done_button = Button(actions_buttons_frame, text="Submit", bootstyle=SUCCESS)
done_button.pack(side=tk.LEFT, padx=5, pady=10)

retry_button = Button(actions_buttons_frame, text="Start again", bootstyle=INFO)
retry_button.pack(side=tk.LEFT, padx=5, pady=10)

hint_button = Button(actions_buttons_frame, text="Hint", bootstyle=WARNING)
hint_button.pack(side=tk.LEFT, padx=5, pady=10)

nav_frame = tk.Frame(containerframe)
nav_frame.pack(side='top', anchor="center", pady=(10, 10))

prev_button = Button(nav_frame, text="←", bootstyle=INFO)
prev_button.grid(row=0, column=0, ipadx=10, padx=5, pady=10)

current_level_label = tk.Label(nav_frame, text=" ")
current_level_label.grid(row=0, column=1, ipadx=10, padx=(0, 0), pady=10)

next_button = Button(nav_frame, text="→", bootstyle=INFO)
next_button.grid(row=0, column=2, ipadx=10, padx=5, pady=10)

skip_button = Button(nav_frame, text="Skip", bootstyle=(DANGER, OUTLINE))
skip_button.grid(row=0, column=3, ipadx=10, padx=5, pady=10)

skip_tooltip = Label(home_frame, text="You can skip it for now but you have to solve it in order to go to the next level",
                     bootstyle="inverse-danger", padding=(5, 5), wraplength=280)
hint_tooltip = Label(home_frame, text="You will lose some points if you click on me!",
                     bootstyle="inverse-warning", padding=(5, 5), wraplength=250)

feedback_frame.pack(side="left", fill='y', padx=10, pady=10, anchor='e')
feedback_frame.pack_propagate(False)

feedback_label = ScrolledText(feedback_frame, width=150, wrap=tk.WORD, state=tk.DISABLED, padx=10, pady=10)
feedback_label.configure(bg='#FFEBCC')
feedback_label.pack(pady=5, anchor='w')

rightsideframe = tk.Frame(home_frame)
rightsideframe.pack(anchor="ne", fill="y", expand=True, padx=(10, 10))

nav_bar_frame = tk.Frame(rightsideframe)
nav_bar_frame.pack(side="top", fill="y", pady=50)

points_frame = tk.Frame(leftsideframe)
points_frame.pack(side='top', pady=(50, 0), anchor='w')

points_label = tk.Label(points_frame, text="Your current points: 0", font=("Helvetica", 16))
points_label.pack(side='left', padx=(20, 0))

# Add an icon to the points label to indicate the tooltip
info_icon = Image.open("info.png")
info_icon = info_icon.resize((35, 30))
info_photo = ImageTk.PhotoImage(info_icon)

points_icon_label = tk.Label(points_frame, image=info_photo, bg='#FFFAE7')
points_icon_label.pack(side='left', padx=(5, 0))

point_tooltip = Label(home_frame,
                      text="You can collect points for every correct answer. As well, for every not used hint, you get a point. Try to reach the overall score of each level!",
                      bootstyle="inverse-info", padding=(5, 5), wraplength=400)
point_tooltip.place_forget()

# Remove nav_listbox and replace it with the new progress indicator frame
progress_indicator_frame = tk.Frame(nav_bar_frame)
progress_indicator_frame.pack(fill="both", expand=True, pady=5)

down_arrow_icon = Image.open("up-and-down-arrow.png")
down_arrow_icon = down_arrow_icon.resize((60, 40))
down_arrow_photo = ImageTk.PhotoImage(down_arrow_icon)



level_status_label = tk.Label(nav_bar_frame, text="", font=("Helvetica", 12), fg="green")
level_status_label.pack(side="bottom", padx=10, pady=5)

score_breakdown_frame = ttk.LabelFrame(leftsideframe, text="Score Breakdown", bootstyle="info",style="Custom.TLabelframe")


score_breakdown_frame.pack(side='top', padx=10, pady=(5, 0), fill="x")

level1_point_label = tk.Label(score_breakdown_frame, text="Level 1 points: 0", font=("Helvetica", 14))
level1_point_label.configure(bg='#FFFAE7')
level1_point_label.pack(side='top', pady=(10, 0))

level2_point_label = tk.Label(score_breakdown_frame, text="Level 2 points: 0", font=("Helvetica", 14))
level2_point_label.configure(bg='#FFFAE7')
level2_point_label.pack(side='top', pady=(10, 0))

level3_point_label = tk.Label(score_breakdown_frame, text="Level 3 points: 0", font=("Helvetica", 14))
level3_point_label.configure(bg='#FFFAE7')
level3_point_label.pack(side='top', pady=(10, 0))

final_point_label = tk.Label(score_breakdown_frame, text="Final points: 0", font=("Helvetica", 16, 'bold'))
final_point_label.configure(bg='#FFFAE7')
final_point_label.pack(side='top', pady=(10, 0))

root.attributes('-fullscreen', True)

# Function to set background color for all frames
def set_frames_bg_color(root, color):
    for widget in root.winfo_children():
        if isinstance(widget,  (tk.Frame, tk.Label)):
            widget.configure(bg=color)
            set_frames_bg_color(widget, color)  # Recursively set color for children frames
# Set background color for all frames
root.configure(bg='#FFFAE7')
set_frames_bg_color(root, '#FFFAE7')
