from bson import ObjectId
from pymongo.mongo_client import MongoClient
from pymongo.server_api import ServerApi
from certifi import where
from datetime import datetime
import uuid
import time
import re
from tkinter import messagebox
from ttkbootstrap.widgets import Button, Label, Checkbutton, Frame, LabelFrame, Entry
from layout import *
from tkcode import CodeEditor

uri = "mongodb+srv://kimia:2UwAd2LyUPg8ehhP@tutor.tqz15pn.mongodb.net/?retryWrites=true&w=majority&appName=tutor"
dbClient = MongoClient(uri, server_api=ServerApi('1'), tlsCAFile=where())
tutorDB = dbClient["tutor"]
questionsCollec = tutorDB["questions"]
logsCollec = tutorDB["logs"]
completed_levels = set()

try:
    print("Pinged your deployment. You successfully connected to MongoDB!")
except Exception as e:
    print(e)

answered_questions_per_level = {}
question_colors_per_level = {}
hint_click_count = 0
skip_click_count = 0
wrong_then_correct = False
start_time = 0
target_listboxes = {}
undo_stack = []
drag_data = {"item": None, "x": 0, "y": 0, "group": None}
questionsLoaded = []
session_id = uuid.uuid1()
level_points = {}
selected_answer = tk.StringVar()


def fetch_questions_from_mongodb():
    global questionsLoaded
    try:
        questions = questionsCollec.find()
        questionsLoaded = list(questions)
    except Exception as err:
        print("Could not connect to MongoDB:", err)


fetch_questions_from_mongodb()


def filter_questions_by_level(level):
    return [q for q in questionsLoaded if q['level'] == level]


questions = filter_questions_by_level(1)

default_button_style = {"bootstyle": "secondary"}
selected_button_style = {"bootstyle": "info"}
finished_button_style = {"bootstyle": "success"}
activated_button_style = {"bootstyle": "Activated.TButton"}


def reset_level_button_colors():
    for button in [level1_button, level2_button, level3_button]:
        button.configure(**default_button_style)
def show_frame():
    home_frame.tkraise()
    initial_image_label.pack()

level_points = {1: 0, 2: 0, 3: 0}


def update_level_points(level):
    global level_points
    points = level_points.get(level, 0)
    if level == 1:
        level1_point_label.config(text=f"Level 1 points: {points}")
    elif level == 2:
        level2_point_label.config(text=f"Level 2 points: {points}")
    elif level == 3:
        level3_point_label.config(text=f"Level 3 points: {points}")


def calculate_final_points():
    final_points = sum(level_points.values())
    final_point_label.config(text=f"Final points: {final_points}")


def select_level(level):
    global questions, current_question_index, points

    reset_feedback()
    reset_level_button_colors()

    # Save current progress
    current_level = questions[0]['level'] if questions else level
    answered_questions_per_level[current_level] = submit_answer.answered_questions
    question_colors_per_level[current_level] = submit_answer.question_colors
    level_points[current_level] = points

    # Update the level points display
    update_level_points(current_level)

    # Update the level button and images
    if level == 1:
        level1_button.configure(**selected_button_style)
        placeholder1.config(image=arrow_photo)
        placeholder2.grid_remove()
        placeholder3.grid_remove()
        level1_point_label.config(text=f"Level 1 points: {level_points[1]}")
        if 1 in completed_levels:
            level2_button.configure(**activated_button_style)

    elif level == 2:
        level2_button.configure(**selected_button_style)
        level1_button.configure(**finished_button_style)
        placeholder1.config(image=check_photo)
        placeholder2.config(image=arrow_photo)
        placeholder2.grid()
        placeholder3.grid_remove()
        level1_point_label.config(text=f"Level 1 points: {level_points[1]}")
        level2_point_label.config(text=f"Level 2 points: {level_points[2]}")
        if 2 in completed_levels:
            level3_button.configure(**activated_button_style)
    elif level == 3:
        level3_button.configure(**selected_button_style)
        level1_button.configure(**finished_button_style)
        level2_button.configure(**finished_button_style)
        placeholder1.config(image=check_photo)
        placeholder2.config(image=check_photo)
        placeholder3.config(image=arrow_photo)
        placeholder3.grid()
        level1_point_label.config(text=f"Level 1 points: {level_points[1]}")
        level2_point_label.config(text=f"Level 2 points: {level_points[2]}")
        level3_point_label.config(text=f"Level 3 points: {level_points[3]}")

    questions = filter_questions_by_level(level)
    current_question_index = 0
    points = level_points.get(level, 0)  # Retrieve points for the selected level
    points_label.config(text=f"Points: {points}")

    # Restore progress
    submit_answer.answered_questions = answered_questions_per_level.get(level, set())
    submit_answer.question_colors = question_colors_per_level.get(level, {})

    load_question()
    update_level_question_label()
    update_next_button_state()
    update_previous_button_state()
    update_nav_listbox()


def reset_feedback():
    feedback_label.config(state=tk.NORMAL)
    feedback_label.delete(1.0, tk.END)
    feedback_label.config(bg='#ffebcc', state=tk.DISABLED)
    initial_image_label.pack_forget()
    correct_message_label.pack_forget()
    incorrect_message_label.pack_forget()
    correct_image_label.pack_forget()
    incorrect_image_label.pack_forget()


def update_nav_listbox():
    for widget in progress_indicator_frame.winfo_children():
        widget.destroy()

    for index, question in enumerate(questions):
        color = submit_answer.question_colors.get(index, "gray")
        if index == current_question_index:
            button_style = "primary.TButton"  # Style for the current task
        else:
            button_style = "success.TButton" if color == "green" else "danger.TButton" if color == "red" else "info.TButton" if color == "blue" else "secondary.TButton"

        btn = Button(progress_indicator_frame, text=f"Task {index + 1}", style=button_style,
                     command=lambda idx=index: navigate_to_task(idx))
        btn.pack(fill='x', padx=5, pady=5, ipadx=30, ipady=5)

        # Add down-arrow between tasks and center it
        if index < len(questions) - 1:
            down_arrow_label = tk.Label(progress_indicator_frame, image=down_arrow_photo)
            down_arrow_label.configure(bg='#FFFAE7')
            down_arrow_label.pack(anchor='center', pady=2)



# update_level_question_label()

questions = questionsLoaded
current_question_index = 0
answer_entry = None
points = 0


def navigate_to_task(index):
    global current_question_index
    current_question_index = index
    set_initial_state()
    load_question()
    update_nav_listbox()
    update_level_question_label()


def load_selected_question(event, listbox):
    global current_question_index
    selected_index = listbox.curselection()
    if selected_index:
        current_question_index = selected_index[0]
        set_initial_state()
        load_question()
        update_nav_listbox()


def log_data(result, points, start_time, answer=None, hint_count=0):
    global session_id
    end_time = time.time()
    time_spent = int(end_time - start_time)

    log_entry = {
        "timestamp": datetime.now(),
        "result": result,
        "points": points,
        "question_id": questions[current_question_index]["question_id"],
        "time_spent_seconds": time_spent,  # Log the time spent
        "session_id": str(session_id),
        "hint_count": hint_count  # Add hint count to the log entry
    }

    if answer:
        log_entry['user_answer'] = answer

    try:
        logsCollec.insert_one(log_entry)
        print("Log entry added to MongoDB.")
    except Exception as e:
        print(f"Failed to log data to MongoDB: {e}")


def get_logged_question_ids():
    try:
        logged_question_ids = []
        distinct_question_ids = logsCollec.distinct("question_id")

        for qid in distinct_question_ids:
            if isinstance(qid, ObjectId):
                logged_question_ids.append(str(qid))
            else:
                logged_question_ids.append(qid)

        return logged_question_ids
    except Exception as e:
        print(f"Error retrieving logged question IDs: {e}")
        return []


def get_logged_questions():
    logged_question_ids = get_logged_question_ids()
    logged_questions = []

    for q in questionsLoaded:
        if str(q["question_id"]) in logged_question_ids:
            logged_questions.append(q)

    return logged_questions


logged_questions = get_logged_questions()


def forget_agent():
    initial_image_label.place_forget()
    correct_message_label.place_forget()
    incorrect_message_label.place_forget()
    correct_image_label.place_forget()
    incorrect_image_label.place_forget()


def init_agent():
    initial_image_label.pack(side="bottom")
    correct_image_label.pack_forget()
    incorrect_image_label.pack_forget()


def reset_button_colors():
    done_button.configure(bootstyle=SUCCESS)
    retry_button.configure(bootstyle=PRIMARY)
    hint_button.configure(bootstyle=WARNING)


def set_initial_state():
    reset_button_colors()
    init_agent()
    feedback_label.config(state=tk.NORMAL)
    feedback_label.delete(1.0, tk.END)
    feedback_label.config(bg='#ffebcc', state=tk.DISABLED)


def load_question():
    global start_time, hint_click_count
    question_type = questions[current_question_index]["type"]

    for widget in answer_frame.winfo_children():
        widget.destroy()

    hint_click_count = 0

    lines_needed = questions[current_question_index]["question"].count('\n') + 3
    question_entry_height = max(5, lines_needed)
    # add more space between lines
    question_entry.config(spacing1=5, spacing2=2, spacing3=5)
    question_entry.config(state=tk.NORMAL, height=question_entry_height, font=("Calibri", 14), bg='#ffebcc')
    question_entry.delete("1.0", tk.END)
    question_entry.insert(tk.END, questions[current_question_index]["question"])

    if start_time == 0:
        start_time = time.time()

    if question_type == "multiple_choice":
        load_multiple_choice_question()
    elif question_type == "drag_and_drop":
        load_drag_and_drop_question()
    elif question_type == "user_input":
        load_user_input_question()
    elif question_type == "gap_fill":
        load_gap_fill_question()
    start_time = time.time()  # Reset the start_time when a new question loads
    show_hint.hint_index = 0
    update_next_button_state()
    skip_button.config(state=tk.NORMAL)
    submit_answer.hint_used = 0
    update_nav_listbox()


def load_multiple_choice_question():
    question_entry.config(state=tk.NORMAL)
    question_entry.delete("1.0", tk.END)
    question_entry.insert(tk.END, questions[current_question_index]["question"])
    question_entry.config(state=tk.DISABLED)

    selected_answer.set(None)

    # Create a frame to hold all choices, add more padding to move it down
    choices_frame = Frame(answer_frame, padding=(10, 10), style='Custom.TFrame')
    choices_frame.pack(anchor="center", pady=0)

    check_vars = []
    checkbuttons = []

    def on_checkbutton_selected(var):
        for cb_var, cb in zip(check_vars, checkbuttons):
            if cb_var != var:
                cb_var.set("")
        selected_answer.set(var.get())

    for idx, choice in enumerate(questions[current_question_index]["choices"]):
        check_var = tk.StringVar(value="")

        # Create a LabelFrame for each choice using ttkbootstrap LabelFrame
        choice_frame = LabelFrame(choices_frame, text=f"Option {idx + 1}", padding=(5, 5), bootstyle="primary", style="Custom.TLabelframe")
        choice_frame.grid(row=idx // 2, column=idx % 2, padx=20, pady=2, sticky="nsew")

        # Create a rounded toggle button using ttkbootstrap
        checkbutton = Checkbutton(choice_frame, text=choice, variable=check_var, onvalue=choice, offvalue="", bootstyle="round-toggle", style="Custom.TCheckbutton",
                                  command=lambda v=check_var: on_checkbutton_selected(v))
        checkbutton.pack(fill="both", expand=True, pady=2)

        check_vars.append(check_var)
        checkbuttons.append(checkbutton)

    for i in range(len(questions[current_question_index]["choices"]) // 2 + 1):
        choices_frame.rowconfigure(i, weight=1)
    for i in range(2):
        choices_frame.columnconfigure(i, weight=1)





def load_gap_fill_question():
    global answer_entries
    question_entry.config(state=tk.NORMAL)
    question_entry.delete("1.0", tk.END)
    question_entry.insert(tk.END, questions[current_question_index]["question"])
    question_entry.config(state=tk.DISABLED)

    for widget in answer_frame.winfo_children():
        widget.destroy()

    answer_entries = []
    current_question = questions[current_question_index]

    if "answer" in current_question:
        gaps = current_question["answer"]
        for i, gap in enumerate(gaps):
            label = Label(answer_frame, text=f"Gap {i + 1}", font=("Calibri", 13), style='Custom.TLabel')
            label.grid(row=i, column=0, padx=5, pady=5, sticky="w")

            entry = Entry(answer_frame, width=20, font=("Calibri", 12), style='Custom.TEntry')
            entry.grid(row=i, column=1, padx=5, pady=5)

            answer_entries.append(entry)


def on_mouse_wheel(event):
    subcanvas.yview_scroll(-1 * (event.delta // 120), "units")


def mouse_wheel_binding(event):
    if event.type == tk.EventType.Enter:
        subcanvas.bind_all("<MouseWheel>", on_mouse_wheel)
    elif event.type == tk.EventType.Leave:
        subcanvas.unbind_all("<MouseWheel>")


def load_drag_and_drop_question():
    question_entry.config(state=tk.NORMAL)
    question_entry.delete("1.0", tk.END)
    question_entry.insert(tk.END, questions[current_question_index]["question"])
    question_entry.config(state=tk.DISABLED)

    global subcanvas, inner_answer_frame, choice_objects, choice_positions, gap_positions, gap_filled, gap_text_ids

    choice_objects = []
    choice_positions = {}
    gap_positions = {}
    gap_filled = {}
    gap_text_ids = {}

    source_items = questions[current_question_index]["choices"]
    answers = questions[current_question_index]["answer"]

    for widget in answer_frame.winfo_children():
        widget.destroy()

    subcanvas = tk.Canvas(answer_frame, width=500, height=200, scrollregion=(0, 0, 800, 500))
    inner_answer_frame = tk.Frame(subcanvas)
    # scrollbar = tk.Scrollbar(answer_frame, orient="vertical", command=subcanvas.yview)
    # subcanvas.configure(yscrollcommand=scrollbar.set)

    # scrollbar.pack(side="right", fill="y")
    subcanvas.pack(side="left", fill="both", expand=True)
    subcanvas.create_window((0, 0), window=inner_answer_frame, anchor="nw")

    subcanvas.configure(bg='#FFFAE7')
    # subcanvas.bind("<Enter>", mouse_wheel_binding)
    # subcanvas.bind("<Leave>", mouse_wheel_binding)

    # inner_answer_frame.bind("<Configure>", lambda e: subcanvas.configure(scrollregion=subcanvas.bbox("all")))

    create_choices(subcanvas, source_items, choice_objects, choice_positions)
    gap_positions = {index: (200, 150 + (index - 1) * 50) for index in range(1, len(answers) + 1)}
    create_gaps(subcanvas, gap_positions, gap_filled, gap_text_ids)


def create_choices(canvas, choices, choice_objects, choice_positions):
    global choice_width
    global choice_height
    choice_width = 100  # the width of choice
    choice_height = 35  # the height of choice
    for index, choice in enumerate(choices):
        group = f"choice{index}"
        x0 = 50
        y0 = 10 + index * (choice_height + 15)  # Adjust vertical spacing
        choice_rect = canvas.create_rectangle(x0, y0, x0 + choice_width, y0 + choice_height, outline="gray",
                                              fill="white", tags=(group, "choice"))
        choice_text = canvas.create_text(x0 + choice_width / 2, y0 + choice_height / 2, text=choice,
                                         font=("Calibri", 14),
                                         tags=(group, "choice"))
        choice_objects.append((choice_rect, choice_text))
        choice_positions[choice] = (x0, y0, x0 + choice_width, y0 + choice_height)
    canvas.tag_bind("choice", "<ButtonPress-1>", on_drag_start)
    canvas.tag_bind("choice", "<ButtonRelease-1>", on_drag_stop)
    canvas.tag_bind("choice", "<B1-Motion>", on_drag)


def create_gaps(canvas, gap_positions, gap_filled, gap_text_ids):
    global gap_width
    global gap_height
    gap_width = 100  # Width of gap
    gap_height = 50  # height of gap

    for index, pos in gap_positions.items():
        x0 = 200
        y0 = 10 + index * (gap_height + 10) - 50  # Make sure the y coordinate of gap is consistent with choice
        gap_rect = canvas.create_rectangle(x0, y0, x0 + gap_width, y0 + gap_height, outline="black", fill="lightgray",
                                           tags=f"gap{index}")
        gap_text = f"gap {index}"
        gap_text_id = canvas.create_text(x0 + gap_width / 2, y0 + gap_height / 2, text=gap_text, font=("Calibri", 12),
                                         tags=f"gap{index}")
        gap_text_ids[index] = gap_text_id
        gap_filled[index] = None
        gap_positions[index] = (x0, y0)
        canvas.tag_bind(f"gap{index}", "<ButtonPress-1>", on_gap_click)


def on_drag_start(event):
    item = subcanvas.find_withtag("current")
    if item:
        drag_data["item"] = item[0]
        tags = subcanvas.gettags(drag_data["item"])
        if tags:
            drag_data["group"] = tags[0]
            drag_data["x"] = event.x
            drag_data["y"] = event.y

            # Raise the selected choice to the top
            items = subcanvas.find_withtag(drag_data["group"])
            for item in items:
                subcanvas.tag_raise(item)
        else:
            drag_data["item"] = None
            drag_data["group"] = None
    else:
        drag_data["item"] = None
        drag_data["group"] = None


def on_drag(event):
    if drag_data["item"] is not None and drag_data["group"] is not None:
        dx = event.x - drag_data["x"]
        dy = event.y - drag_data["y"]
        items = subcanvas.find_withtag(drag_data["group"])
        for item in items:
            subcanvas.move(item, dx, dy)
        drag_data["x"] = event.x
        drag_data["y"] = event.y


def on_drag_stop(event):
    if drag_data["item"] is not None and drag_data["group"] is not None:
        items = subcanvas.find_withtag(drag_data["group"])
        item_coords = subcanvas.coords(items[1])
        item_text = subcanvas.itemcget(items[1], "text")
        placed = False

        for index, (x, y) in gap_positions.items():
            if x <= item_coords[0] <= x + gap_width and y <= item_coords[1] <= y + gap_height:
                if gap_filled[index]:
                    previous_item_text = gap_filled[index]
                    for choice_rect, choice_text in choice_objects:
                        if subcanvas.itemcget(choice_text, "text") == previous_item_text:
                            subcanvas.coords(choice_rect, *choice_positions[previous_item_text])
                            subcanvas.coords(choice_text, (
                                choice_positions[previous_item_text][0] + choice_width / 2,
                                choice_positions[previous_item_text][1] + choice_height / 2))
                            break

                # Clear the previous gap
                for prev_index, filled_text in gap_filled.items():
                    if filled_text == item_text:
                        gap_filled[prev_index] = None
                        subcanvas.itemconfig(gap_text_ids[prev_index], text=f"gap {prev_index}")
                        break

                subcanvas.coords(items[0], x, y, x + gap_width, y + gap_height)
                subcanvas.coords(items[1], x + gap_width / 2, y + gap_height / 2)
                gap_filled[index] = item_text
                subcanvas.itemconfig(gap_text_ids[index], text=item_text)
                placed = True
                break

        if not placed:
            # Reset the gap that previously held this item to empty if it was moved
            for index, filled_text in gap_filled.items():
                if filled_text == item_text:
                    gap_filled[index] = None
                    subcanvas.itemconfig(gap_text_ids[index], text=f"gap {index}")
                    break

            subcanvas.coords(items[0], *choice_positions[item_text])
            subcanvas.coords(items[1], (
            choice_positions[item_text][0] + choice_width / 2, choice_positions[item_text][1] + choice_height / 2))

        # update_result_label()
        drag_data["item"] = None
        drag_data["group"] = None


def on_gap_click(event):
    gap_id = subcanvas.find_withtag("current")
    if gap_id:
        gap_id = gap_id[0]
        gap_index = None
        for index, gap_text_id in gap_text_ids.items():
            if gap_text_id == gap_id:
                gap_index = index
                break

        if gap_index is not None and gap_filled[gap_index]:
            # Move the item back to choices
            previous_item_text = gap_filled[gap_index]
            for choice_rect, choice_text in choice_objects:
                if subcanvas.itemcget(choice_text, "text") == previous_item_text:
                    subcanvas.coords(choice_rect, *choice_positions[previous_item_text])
                    subcanvas.coords(choice_text, (
                        choice_positions[previous_item_text][0] + choice_width / 2,
                        choice_positions[previous_item_text][1] + choice_height / 2))
                    break

            # Clear the gap
            gap_filled[gap_index] = None
            subcanvas.itemconfig(gap_text_ids[gap_index], text=f"gap {gap_index}")

        # update_result_label()


def update_result_label():
    result_text = "\n".join([f"Gap {gap}: {value}" for gap, value in gap_filled.items() if value])
    feedback_label.config(state=tk.NORMAL)
    feedback_label.delete("1.0", tk.END)
    feedback_label.insert(tk.END, result_text)
    feedback_label.config(state=tk.DISABLED, bg='#ffebcc')


def load_user_input_question():
    global answer_editor
    question_entry.config(state=tk.NORMAL)
    question_entry.delete("1.0", tk.END)
    question_entry.insert(tk.END, questions[current_question_index]["question"])
    question_entry.config(state=tk.DISABLED)

    answer_label = tk.Label(answer_frame, text="Your Answer:", font=("Calibri", 13))
    answer_label.configure(bg='#FFFAE7')
    answer_label.pack(anchor="center", side=tk.TOP, pady=5)

    answer_editor = CodeEditor(
        answer_frame,
        height=10,
        width=50,
        language="python",
        highlighter="dracula",
        autofocus=True,
        blockcursor=True,
        insertofftime=0,
        font=("Calibri", 12)
    )
    answer_editor.pack(anchor="center")
    answer_editor.focus_set()


def retrieve_answer_input():
    global answer_input
    answer_input = answer_entry.get("1.0", tk.END).strip()


def next_question():
    global current_question_index
    if current_question_index < len(questions) - 1:
        current_question_index += 1
        set_initial_state()
        load_question()
        update_level_question_label()
        update_nav_listbox()
    update_next_button_state()
    update_previous_button_state()


def update_next_button_state():
    if current_question_index < len(questions) - 1 and current_question_index in submit_answer.answered_questions:
        next_button.config(state=tk.NORMAL)
    else:
        next_button.config(state=tk.DISABLED)


def update_previous_button_state():
    if current_question_index > 0:
        prev_button.config(state=tk.NORMAL)
    else:
        prev_button.config(state=tk.DISABLED)


def previous_question():
    global current_question_index
    if current_question_index > 0:
        current_question_index -= 1
        set_initial_state()
        load_question()
        update_nav_listbox()
        update_level_question_label()
    update_next_button_state()
    update_previous_button_state()


def skip_question():
    global skip_click_count, start_time, points
    skip_click_count += 1
    log_data(f" skipped tasks:{skip_click_count}", points, start_time)
    set_initial_state()
    next_question()


def remove_empty_lines(text):
    global result
    text = re.sub(r'\t+', lambda match: ' ' * (3 * len(match.group(0))), text)
    lines = text.split("\n")
    cleaned_lines = [line.rstrip() for line in lines if line.strip() != ""]
    result = "\n".join(cleaned_lines)
    return result


def submit_answer():
    global question_id, answer_input, current_question_index, target_listboxes, answer_entries, points, hint_click_count, start_time, skip_click_count
    set_initial_state()

    question_type = questions[current_question_index]["type"]
    correct_answer = questions[current_question_index]["answer"]
    feedback = questions[current_question_index].get("feedback", "")
    question_id = questions[current_question_index]["question_id"]
    is_correct = False

    if question_type == "multiple_choice":
        answer = selected_answer.get()
        choices = questions[current_question_index]["choices"]
        incorrect_choices = [choice for choice in choices if choice != correct_answer]
        if answer == correct_answer:
            is_correct = True
            feedback_label.config(state=tk.NORMAL)
            feedback_label.delete(1.0, tk.END)
            feedback_label.insert(tk.END, f"{feedback[0]}")
            feedback_label.config(fg="white", bg="#43ab6a", state=tk.DISABLED, font=('Calibri', 14))
        for index, choice in enumerate(choices):
            if answer == choice:
                if answer in incorrect_choices:
                    selected_feedback = feedback[index + 1]
                    feedback_label.config(state=tk.NORMAL)
                    feedback_label.delete(1.0, tk.END)
                    feedback_label.insert(tk.END, selected_feedback)
                    feedback_label.config(fg="white", bg="#F5755D", state=tk.DISABLED, font=('Calibri', 14))
    elif question_type == "drag_and_drop":
        correct_answers = questions[current_question_index].get("answer", {})
        user_answers = {f"Gap {index}": subcanvas.itemcget(gap_text_ids[index], "text") for index in gap_text_ids}
        all_correct = True
        for target, correct_item in correct_answers.items():
            if user_answers.get(target) == correct_item:
                continue
            else:
                all_correct = False
                break
        if all_correct:
            is_correct = True
            feedback_label.config(state=tk.NORMAL)
            feedback_label.delete(1.0, tk.END)
            feedback_label.insert(tk.END, f"{feedback[0]}")
            feedback_label.config(fg="white", bg="#43ab6a", state=tk.DISABLED, font=('Calibri', 14))
        else:
            feedback_label.config(state=tk.NORMAL)
            feedback_label.delete(1.0, tk.END)
            feedback_label.insert(tk.END, f"{feedback[1]}")
            feedback_label.config(fg="white", bg="#F5755D", state=tk.DISABLED, font=('Calibri', 14))
    elif question_type == "gap_fill":
        correct_answers = questions[current_question_index].get("answer", [])
        incorrect_answers = questions[current_question_index].get("incorrect_answer", [])
        user_answers = [entry.get().strip() for entry in answer_entries]
        if user_answers == correct_answers:
            is_correct = True
            feedback_label.config(state=tk.NORMAL)
            feedback_label.delete(1.0, tk.END)
            feedback_label.insert(tk.END, f"{feedback[0]}")
            feedback_label.config(fg="white", bg="#43ab6a", state=tk.DISABLED, font=('Calibri', 14))
        else:
            specific_feedback_found = False
            for incorrect_answer in incorrect_answers:
                if any(answer in incorrect_answer for answer in user_answers):
                    selected_feedback = feedback[incorrect_answers.index(incorrect_answer) + 1]
                    feedback_label.config(state=tk.NORMAL)
                    feedback_label.delete(1.0, tk.END)
                    feedback_label.insert(tk.END, selected_feedback)
                    feedback_label.config(fg="white", bg="#F5755D", state=tk.DISABLED, font=('Calibri', 14))
                    specific_feedback_found = True
                    break
            if not specific_feedback_found:
                last_index = len(feedback) - 1
                selected_feedback = feedback[last_index]
                feedback_label.config(state=tk.NORMAL)
                feedback_label.delete(1.0, tk.END)
                feedback_label.insert(tk.END, selected_feedback)
                feedback_label.config(fg="white", bg="#F5755D", state=tk.DISABLED, font=('Calibri', 14))
    elif question_type == "user_input":
        answer_data = questions[current_question_index]
        if "answer" in answer_data and isinstance(answer_data["answer"], list):
            correct_answers = questions[current_question_index].get("answer", [])
            incorrect_answers = questions[current_question_index].get("incorrect_answer", [])
            answer_input = answer_editor.get("1.0", tk.END).strip()
            answer_input = remove_empty_lines(answer_input)
            cleaned_correct_answers = [correct.strip() for correct in correct_answers]
            cleaned_incorrect_answers = [incorrect.strip() for incorrect in incorrect_answers]
            if answer_input in cleaned_correct_answers:
                is_correct = True
                feedback_label.config(state=tk.NORMAL)
                feedback_label.delete(1.0, tk.END)
                feedback_label.insert(tk.END, f"{feedback[0]}")
                feedback_label.config(fg="white", bg="#43ab6a", state=tk.DISABLED, font=('Calibri', 14))
                correct_image_label.pack(side="bottom")
                initial_image_label.pack_forget()
                incorrect_image_label.pack_forget()
            elif answer_input in cleaned_incorrect_answers:
                index = cleaned_incorrect_answers.index(answer_input)
                selected_feedback = feedback[index + 1]
                feedback_label.config(state=tk.NORMAL)
                feedback_label.delete(1.0, tk.END)
                feedback_label.insert(tk.END, selected_feedback)
                feedback_label.config(fg="white", bg="#F5755D", state=tk.DISABLED, font=('Calibri', 14))
            else:
                last_index = len(feedback) - 1
                selected_feedback = feedback[last_index]
                feedback_label.config(state=tk.NORMAL)
                feedback_label.delete(1.0, tk.END)
                feedback_label.insert(tk.END, selected_feedback)
                feedback_label.config(fg="white", bg="#F5755D", state=tk.DISABLED, font=('Calibri', 14))
        else:
            correct_answer = questions[current_question_index].get("answer", "").strip()
            incorrect_answers = questions[current_question_index].get("incorrect_answer", [])
            answer_input = answer_editor.get("1.0", tk.END).strip()
            answer_input = remove_empty_lines(answer_input)
            cleaned_correct_answer = correct_answer.strip()
            cleaned_incorrect_answers = [incorrect.strip() for incorrect in incorrect_answers]
            if answer_input == cleaned_correct_answer:
                is_correct = True
                feedback_label.config(state=tk.NORMAL)
                feedback_label.delete("1.0", tk.END)
                feedback_label.insert(tk.END, f"{feedback[0]}")
                feedback_label.config(fg="white", bg="#43ab6a", state=tk.DISABLED, font=('Calibri', 14))
                correct_image_label.pack(side="bottom")
                initial_image_label.pack_forget()
                incorrect_image_label.pack_forget()
            elif answer_input in cleaned_incorrect_answers:
                index = cleaned_incorrect_answers.index(answer_input)
                selected_feedback = feedback[index + 1]
                feedback_label.config(state=tk.NORMAL)
                feedback_label.delete(1.0, tk.END)
                feedback_label.insert(tk.END, selected_feedback)
                feedback_label.config(fg="white", bg="#F5755D", state=tk.DISABLED, font=('Calibri', 14))
            else:
                last_index = len(feedback) - 1
                selected_feedback = feedback[last_index]
                feedback_label.config(state=tk.NORMAL)
                feedback_label.delete(1.0, tk.END)
                feedback_label.insert(tk.END, selected_feedback)
                feedback_label.config(fg="white", bg="#F5755D", state=tk.DISABLED, font=('Calibri', 14))

    if is_correct:
        correct_image_label.pack(side="bottom")
        initial_image_label.pack_forget()
        incorrect_image_label.pack_forget()
        wrong_then_correct = False
        if current_question_index not in submit_answer.answered_questions:
            submit_answer.answered_questions.add(current_question_index)
            points += 1  # Add point for correct answer
            unused_hints = len(questions[current_question_index].get("hint", [])) - hint_click_count
            if unused_hints > 0:
                points += unused_hints  # Add points for unused hints
            points_label.config(text=f"Points: {points}")
            log_data('right', points, start_time, hint_count=hint_click_count)

            # Save points for the current level
            current_level = questions[current_question_index]['level']
            level_points[current_level] = points

        done_button.configure(bootstyle="success")
        next_button.config(state=tk.NORMAL)
        skip_button.config(state=tk.DISABLED)
        submit_answer.question_colors[current_question_index] = "green"
    else:
        incorrect_image_label.pack(side="bottom")
        correct_image_label.pack_forget()
        initial_image_label.pack_forget()
        log_data('wrong', points, start_time, selected_answer.get(), hint_click_count)
        wrong_then_correct = True
        done_button.configure(bootstyle="danger")
        next_button.config(state=tk.DISABLED)
        skip_button.config(state=tk.NORMAL)
        submit_answer.question_colors[current_question_index] = "red"

    update_nav_listbox()

    if len(submit_answer.answered_questions) == len(questions):
        completed_levels.add(questions[0]['level'])
        level_status_label.config(text=f"Level {questions[0]['level']} completed!", fg="green")
        update_level_button_states()
        next_button.config(state=tk.DISABLED)

    if questions[current_question_index]['level'] == 3 and current_question_index == len(questions) - 1:
        level3_point_label.config(text=f"Level 3 points: {level_points[3]}")
        final_point_label.config(text=f"Final points: {sum(level_points.values())}")

    update_next_button_state()
    update_previous_button_state()



submit_answer.answered_questions = set()
submit_answer.question_colors = {}


def update_level_button_states():
    if 1 in completed_levels:
        level2_button.config(state=tk.NORMAL, **activated_button_style)
        placeholder1.config(image=check_photo)
        placeholder2.config(image=arrow_photo)
        placeholder2.grid()
    if 2 in completed_levels:
        level3_button.config(state=tk.NORMAL, **activated_button_style)
        placeholder2.config(image=check_photo)
        placeholder3.config(image=arrow_photo)
        placeholder3.grid()
    if 3 in completed_levels:
        placeholder3.config(image=check_photo)

update_level_button_states()


def retry():
    global answer_entries, subcanvas, choice_objects, choice_positions, gap_filled, gap_text_ids

    question_type = questions[current_question_index]["type"]

    # Clear user input based on question type
    if question_type == "user_input":
        answer_editor.delete("1.0", tk.END)
    elif question_type == "multiple_choice":
        selected_answer.set(None)
    elif question_type == "drag_and_drop":
        for choice_rect, choice_text in choice_objects:
            choice_text_value = subcanvas.itemcget(choice_text, "text")
            subcanvas.coords(choice_rect, *choice_positions[choice_text_value])
            subcanvas.coords(choice_text,
                             (choice_positions[choice_text_value][0] + 50, choice_positions[choice_text_value][1] + 15))
        for gap_index in gap_text_ids.keys():
            subcanvas.itemconfig(gap_text_ids[gap_index], text="")
            gap_filled[gap_index] = None
    elif question_type == "gap_fill":
        for entry in answer_entries:
            entry.delete(0, tk.END)

    set_initial_state()


def show_hint():
    global hint_click_count, points
    hint_click_count += 1
    log_data('hint_clicked', points, start_time, hint_count=hint_click_count)

    if "hint_index" not in show_hint.__dict__:
        show_hint.hint_index = 0

    hints = questions[current_question_index].get("hint", [])

    if hints:
        current_hint_index = show_hint.hint_index + 1
        total_hints = len(hints)
        hint_message = hints[show_hint.hint_index]
        hint_message_with_index = f"Hint {current_hint_index} of {total_hints}:\n\n{hint_message}"

        # change the hint from popping up to showing in feedback labels
        feedback_label.config(state=tk.NORMAL)
        feedback_label.delete("1.0", tk.END)
        feedback_label.insert(tk.END, hint_message_with_index)
        feedback_label.config(fg="white", bg="#FFB266", state=tk.DISABLED, font=('Calibri', 14))

        show_hint.hint_index = (show_hint.hint_index + 1) % len(hints)


def show_skip_tooltip(event):
    x = skip_button.winfo_rootx() - root.winfo_rootx() + skip_button.winfo_width() + 10
    y = skip_button.winfo_rooty() - root.winfo_rooty()
    skip_tooltip.place(x=x, y=y)
    skip_tooltip.lift()


def hide_skip_tooltip(event):
    skip_tooltip.place_forget()


def show_hint_tooltip(event):
    x = hint_button.winfo_rootx() - root.winfo_rootx() + hint_button.winfo_width() + 10
    y = hint_button.winfo_rooty() - root.winfo_rooty()
    hint_tooltip.place(x=x, y=y)
    hint_tooltip.lift()


def hide_hint_tooltip(event):
    hint_tooltip.place_forget()


def show_point_tooltip(event):
    x = points_icon_label.winfo_rootx() - root.winfo_rootx() + points_icon_label.winfo_width() + 10
    y = points_icon_label.winfo_rooty() - root.winfo_rooty()
    point_tooltip.place(x=x, y=y)
    point_tooltip.lift()


def hide_point_tooltip(event):
    point_tooltip.place_forget()


def exit_full_screen(event):
    root.attributes("-fullscreen", False)


def update_level_question_label():
    global current_question_index, questions, current_question_number, total_questions
    current_level = questions[0]['level']
    current_question_number = current_question_index + 1
    total_questions = len(questions)
    # current_level_label.config(text=f"level{current_level}")
    # current_level_label.config(text=f"Level {current_level} | Task {current_question_number} of {total_questions}")
    current_level_label.config(text=f" {current_question_number} out of {total_questions}", font=("Calibri", 14))


def conditional_submit(event):
    try:
        if event.widget != answer_editor:
            submit_answer()
    except NameError:
        submit_answer()


def end_fullscreen(event=None):
    root.attributes("-fullscreen", False)


root.bind("<Escape>", end_fullscreen)

start_button.config(command=lambda:show_frame())
level1_button.config(command=lambda: select_level(1))
level2_button.config(command=lambda: select_level(2))
level3_button.config(command=lambda: select_level(3))

prev_button.config(command=previous_question)
next_button.config(command=next_question)
skip_button.config(command=skip_question)
done_button.config(command=submit_answer)
retry_button.config(command=retry)
hint_button.config(command=show_hint)

skip_button.bind("<Enter>", show_skip_tooltip)
skip_button.bind("<Leave>", hide_skip_tooltip)

hint_button.bind("<Enter>", show_hint_tooltip)
hint_button.bind("<Leave>", hide_hint_tooltip)

points_icon_label.bind("<Enter>", show_point_tooltip)
points_icon_label.bind("<Leave>", hide_point_tooltip)

root.bind('<Return>', conditional_submit)

select_level(1)
load_question()



welcome_frame.tkraise()
root.mainloop()
