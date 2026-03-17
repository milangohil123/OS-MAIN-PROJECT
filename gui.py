import tkinter as tk
import os
import sys
import re
from commands import execute_command, COMMAND_LIST
from history import add_history, history_list

class RedirectText(object):
    def __init__(self, text_widget, tag="output"):
        self.text_widget = text_widget
        self.tag = tag
        self.buffer = ""

    def write(self, string):
        self.buffer += string
        if "\n" in self.buffer:
            lines = self.buffer.split("\n")
            for line in lines[:-1]:
                self.text_widget.write_output(line + "\n", self.tag)
            self.buffer = lines[-1]

    def flush(self):
        if self.buffer:
            self.text_widget.write_output(self.buffer + "\n", self.tag)
            self.buffer = ""

class MiniCLITerminal:
    def __init__(self, root):
        self.root = root
        self.root.title("🖥 MiniCLI Terminal")
        # Optional icon source for title bar (system-dependent)
        try:
            # 16x16 transparent/pseudo icon for terminal aesthetic
            self.root.iconphoto(False, tk.PhotoImage(data='''R0lGODlhEAAQAPAAAAAAAP///yH5BAAAAAAALAAAAAAQABAAAAIjjI+py+0Po5y02ouz3rz7D4biSJbmmiabqyrbuC8fyrv2m0wAAOw=='''))
        except Exception:
            pass
        self.base_font = ("Fira Code", 13)
        self.monospace_font = ("Fira Code", 13)
        
        # Fixed size, non-resizable, centered on screen
        self.root.geometry("800x600")
        self.root.resizable(False, False)
        self.center_window(800, 600)
        
        # Dark modern theme background
        self.root.configure(bg="#1e1e1e")

        self.history_index = 0

        self.create_header_area()
        self.create_input_area()
        self.create_output_area()
        self.create_autocomplete_box()
        
        # Redirect standard output to our custom object
        sys.stdout = RedirectText(self, "output")
        # Ensure errors are directed appropriately 
        sys.stderr = RedirectText(self, "error")

        # Professional welcome banner
        self.write_output("MiniCLI Terminal v1.0\n", "system")
        self.write_output("Type 'help' to get started\n", "system")

    def create_header_area(self):
        self.header_frame = tk.Frame(self.root, bg="#161616", bd=0, relief=tk.FLAT)
        self.header_frame.pack(fill=tk.X, padx=0, pady=0)

        self.title_label = tk.Label(
            self.header_frame,
            text="MiniCLI Terminal",
            fg="#d4d4d4",
            bg="#161616",
            font=("Fira Code", 14, "bold")
        )
        self.title_label.pack(side=tk.LEFT, padx=12, pady=8)

        self.status_label = tk.Label(
            self.header_frame,
            text="Status: Connected",
            fg="#00ff9c",
            bg="#161616",
            font=("Fira Code", 11)
        )
        self.status_label.pack(side=tk.RIGHT, padx=12, pady=8)

        # Subtle separator after header
        self.header_separator = tk.Frame(self.root, height=1, bg="#2a2a2a")
        self.header_separator.pack(fill=tk.X, padx=12)

    def update_status(self, text):
        self.status_label.config(text=f"Status: {text}")

    def center_window(self, width, height):
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x = int((screen_width / 2) - (width / 2))
        y = int((screen_height / 2) - (height / 2))
        self.root.geometry(f"{width}x{height}+{x}+{y}")

    def create_output_area(self):
        # Frame to hold the Text widget and Scrollbar
        self.output_frame = tk.Frame(self.root, bg="#1e1e1e", bd=0, relief=tk.FLAT)
        self.output_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=12, pady=(12, 6))

        # Subtle separator before input area
        self.output_separator = tk.Frame(self.root, height=1, bg="#2a2a2a")
        self.output_separator.pack(side=tk.TOP, fill=tk.X, padx=12)

        # Scrollbar
        self.scrollbar = tk.Scrollbar(self.output_frame, troughcolor="#2a2a2a", bd=0, relief=tk.FLAT, bg="#2a2a2a", activebackground="#00ff9c")
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Read-only Text widget for terminal output
        self.output_area = tk.Text(
            self.output_frame,
            wrap=tk.WORD,
            bg="#1e1e1e",
            fg="#ffffff",
            font=self.monospace_font,
            insertbackground="#00ff9c",
            selectbackground="#323232",
            bd=0,
            relief=tk.FLAT,
            highlightthickness=0,
            yscrollcommand=self.scrollbar.set,
            padx=12,
            pady=12,
            spacing1=4,
            spacing3=8,
            state=tk.DISABLED
        )
        self.output_area.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=6, pady=6)
        self.scrollbar.config(command=self.output_area.yview)

        # Configure Text Tags for colors
        self.output_area.tag_config("command", foreground="#00ffff")  # Cyan for commands
        self.output_area.tag_config("output", foreground="#ffffff")   # White for standard output
        self.output_area.tag_config("error", foreground="#ff5555")    # Red for errors
        self.output_area.tag_config("system", foreground="#00ff00")   # Green for system messages
        
        # Style for clickable file paths
        self.output_area.tag_config("link", foreground="#1e90ff", underline=True)
        self.output_area.tag_bind("link", "<Enter>", lambda e: self.output_area.config(cursor="hand2"))
        self.output_area.tag_bind("link", "<Leave>", lambda e: self.output_area.config(cursor=""))
        self.output_area.tag_bind("link", "<Button-1>", self.open_link)
        
        # Prevent output area from stealing focus
        self.output_area.bind("<Button-1>", lambda e: self.root.after(10, self.input_entry.focus_set))

    def open_link(self, event):
        """Handle clicks on file paths to open them"""
        index = self.output_area.index(f"@{event.x},{event.y}")
        # Find the tag boundaries for the clicked item
        ranges = self.output_area.tag_ranges("link")
        
        for i in range(0, len(ranges), 2):
            if self.output_area.compare(ranges[i], "<=", index) and self.output_area.compare(index, "<=", ranges[i+1]):
                path = self.output_area.get(ranges[i], ranges[i+1])
                # Execute the system default file open command
                if os.name == 'nt':
                    os.startfile(path)
                elif sys.platform == 'darwin':
                    os.system(f'open "{path}"')
                else:
                    os.system(f'xdg-open "{path}"')
                break

    def highlight_links(self, start_index, end_index):
        """Scans for file/directory paths and highlights them"""
        text = self.output_area.get(start_index, end_index)
        
        # Regex to match paths (looks for C:\... or similar patterns and basic file endings)
        # It's a simplified regex prioritizing common folder logic and file extensions over exact URL correctness
        # Handles paths with / or \ 
        path_pattern = re.compile(r'([a-zA-Z]:\\[^\s]+|/[^\s]+\.[a-zA-Z0-9]+|[^\s]+\.(txt|py|md|csv|json))')
        
        for match in path_pattern.finditer(text):
            span = match.span()
            # Calculate the exact Tkinter indices
            start = f"{start_index}+{span[0]}c"
            end = f"{start_index}+{span[1]}c"
            
            # Verify if it actually points to an existing file/directory on the system to avoid false highlights
            path = match.group()
            if os.path.exists(path):
                self.output_area.tag_add("link", start, end)

    def _insert_text(self, text, tag):
        self.output_area.config(state=tk.NORMAL)

        start_index = self.output_area.index(tk.END + "-1c")
        self.output_area.insert(tk.END, text, tag)
        end_index = self.output_area.index(tk.END + "-1c")
        self.highlight_links(start_index, end_index)

        self.output_area.config(state=tk.DISABLED)
        self.output_area.yview_moveto(1.0)
        self.output_area.update_idletasks()

    def _animate_text(self, text, tag, idx=0):
        if idx < len(text):
            self.output_area.config(state=tk.NORMAL)
            self.output_area.insert(tk.END, text[idx], tag)
            self.output_area.config(state=tk.DISABLED)
            self.output_area.yview_moveto(1.0)
            self.root.after(12, lambda: self._animate_text(text, tag, idx + 1))
        else:
            self.output_area.yview_moveto(1.0)
            self.output_area.update_idletasks()

    def write_output(self, text, tag="output", animate=False):
        """Helper method to display outputs with color tags and auto-scroll (optional typing effect)"""
        if text != "\n" and text != "":
            clean_text = text.replace("\033[92m", "").replace("\033[0m", "")

            if not clean_text.endswith('\n'):
                clean_text += '\n'
            if clean_text.endswith('\n\n'):
                clean_text = clean_text[:-1]

            if animate:
                self._animate_text(clean_text, tag)
            else:
                self._insert_text(clean_text, tag)

    def create_input_area(self):
        # Bottom frame dedicated to command input
        self.input_frame = tk.Frame(self.root, bg="#1e1e1e", bd=0, relief=tk.FLAT)
        self.input_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=12, pady=12)

        # Prompt label in terminal style
        self.prompt_label = tk.Label(
            self.input_frame,
            text="[MiniCLI ~] $",
            fg="#00ff9c",
            bg="#1e1e1e",
            font=("Fira Code", 12, "bold")
        )
        self.prompt_label.pack(side=tk.LEFT, padx=(6, 8), pady=6)

        # Simple full-width input entry
        self.input_entry = tk.Entry(
            self.input_frame,
            bg="#2d2d2d",
            fg="#ffffff",
            font=self.monospace_font,
            insertbackground="#ffffff",
            relief=tk.FLAT,
            bd=0,
            highlightthickness=0,
            width=1
        )
        self.input_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, pady=6, ipady=7)

        # Enter to send command and clear input
        def on_enter(event=None):
            self.process_command(None)
            return "break"

        self.input_entry.bind("<Return>", on_enter)
        self.input_entry.bind("<Up>", self.history_up)
        self.input_entry.bind("<Down>", self.history_down)
        self.input_entry.bind("<KeyRelease>", self.update_autocomplete)
        self.input_entry.bind("<Tab>", self.apply_autocomplete)
        self.input_entry.bind("<Control-l>", lambda e: (self.clear_screen(), "break"))
        self.input_entry.bind("<FocusOut>", lambda e: self.hide_autocomplete())

        self.input_entry.focus()
        
    def create_autocomplete_box(self):
        self.autocomplete_listbox = tk.Listbox(
            self.root, 
            bg="#2d2d2d", 
            fg="#d4d4d4", 
            font=self.monospace_font, 
            selectbackground="#00ff9c",
            selectforeground="#1e1e1e",
            relief=tk.FLAT,
            bd=0,
            highlightthickness=1,
            highlightbackground="#2a2a2a",
            height=5
        )
        # Keep it hidden initially
        self.autocomplete_listbox.place_forget()
        self.autocomplete_listbox.bind("<Double-Button-1>", self.apply_autocomplete)

    def update_autocomplete(self, event):
        # Don't trigger on Returns, Arrows, Tabs, or other non-letter keys
        if event.keysym in ("Return", "Up", "Down", "Tab", "Left", "Right"):
            return
            
        current_text = self.input_entry.get().strip()
        
        # Only suggest on the first word (command)
        if not current_text or " " in current_text:
            self.hide_autocomplete()
            return
            
        suggestions = [cmd for cmd in COMMAND_LIST if cmd.startswith(current_text.lower())]
        
        if suggestions:
            self.autocomplete_listbox.delete(0, tk.END)
            for suggestion in suggestions:
                self.autocomplete_listbox.insert(tk.END, suggestion)

            # Make sure the suggestions are styled block and placed directly above input box
            self.autocomplete_listbox.config(bg="#2d2d2d", fg="#d4d4d4", selectbackground="#00ff9c", selectforeground="#1e1e1e")
            self.autocomplete_listbox.update_idletasks()

            x = self.input_entry.winfo_rootx() - self.root.winfo_rootx()
            input_top_y = self.input_entry.winfo_rooty() - self.root.winfo_rooty()
            box_height = self.autocomplete_listbox.winfo_reqheight()
            y = input_top_y - box_height - 4
            if y < 0:
                y = 4

            self.autocomplete_listbox.place(x=x, y=y, width=self.input_entry.winfo_width())
            self.autocomplete_listbox.selection_clear(0, tk.END)
            self.autocomplete_listbox.selection_set(0) # Select first item
        else:
            self.hide_autocomplete()
            
    def hide_autocomplete(self):
        self.autocomplete_listbox.place_forget()
        
    def apply_autocomplete(self, event=None):
        if self.autocomplete_listbox.winfo_ismapped() and self.autocomplete_listbox.size() > 0:
            selection = self.autocomplete_listbox.curselection()
            if selection:
                selected_cmd = self.autocomplete_listbox.get(selection[0])
                self.input_entry.delete(0, tk.END)
                self.input_entry.insert(0, selected_cmd + " ") # Add space ready for args
                self.hide_autocomplete()
                return "break" # Prevent default Tab behavior

    def clear_screen(self):
        """Action for the Clear button"""
        self.output_area.config(state=tk.NORMAL)
        self.output_area.delete(1.0, tk.END)
        self.output_area.config(state=tk.DISABLED)

    def update_prompt(self):
        """Update prompt to look like a real terminal prompt"""
        cwd = os.getcwd()
        self.prompt_label.config(text=f"[MiniCLI {cwd}] $ ")

    def history_up(self, event):
        """Navigate backward in command history"""
        self.hide_autocomplete()
        if history_list and self.history_index > 0:
            self.history_index -= 1
            self.input_entry.delete(0, tk.END)
            self.input_entry.insert(0, history_list[self.history_index])

    def history_down(self, event):
        """Navigate forward in command history"""
        self.hide_autocomplete()
        if history_list and self.history_index < len(history_list) - 1:
            self.history_index += 1
            self.input_entry.delete(0, tk.END)
            self.input_entry.insert(0, history_list[self.history_index])
        elif self.history_index == len(history_list) - 1:
            self.history_index += 1
            self.input_entry.delete(0, tk.END)

    def process_command(self, event):
        self.hide_autocomplete()
        user_input = self.input_entry.get().strip()
        
        if not user_input:
            return
            
        self.write_output(f"\n{self.prompt_label.cget('text')} {user_input}", "command", animate=True)
        self.input_entry.delete(0, tk.END)

        add_history(user_input)
        self.history_index = len(history_list) 

        parts = user_input.split()
        command = parts[0].lower()
        args = parts[1:]

        if command == "exit":
            self.write_output("Exiting MiniCLI GUI...", "output")
            self.root.after(1000, self.root.destroy)
            return

        # Execute the command 
        try:
            res = execute_command(command, args)
            if res == "CLEAR":
                self.clear_screen()
        except Exception as e:
            self.write_output(f"Error executing command: {e}", "error")
            
        self.update_prompt()
        self.input_entry.focus_set()

if __name__ == "__main__":
    root = tk.Tk()
    app = MiniCLITerminal(root)
    app.update_prompt()
    
    # GUI Remains responsive inherently through the mainloop!
    root.mainloop()
