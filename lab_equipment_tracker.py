
import csv
import os
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date

DATA_FILE = "equipment_records.csv"
FIELDS = [
    "item_id", "item_name", "quantity",
    "status", "student", "checkout_date"
]

class LabEquipmentTracker:

    def __init__(self, root):
        self.root = root
        self.root.title("Campus Lab Equipment Tracker")
        self.root.geometry("950x600")
        self.root.minsize(800, 520)

        self.records = []

        self.build_interface()
        self.load_records()
        self.refresh_table()

    def build_interface(self):
        heading = ttk.Label(
            self.root,
            text="Campus Lab Equipment Checkout & Return Tracker",
            font=("Arial", 16, "bold")
        )
        heading.pack(pady=(12, 8))

        form = ttk.LabelFrame(
            self.root, text="Equipment Details", padding=10
        )
        form.pack(fill="x", padx=12, pady=6)

        self.item_id_var = tk.StringVar()
        self.item_name_var = tk.StringVar()
        self.quantity_var = tk.StringVar()
        self.student_var = tk.StringVar()
        self.search_var = tk.StringVar()

        ttk.Label(form, text="Item ID:").grid(
            row=0, column=0, padx=5, pady=5
        )
        ttk.Entry(form, textvariable=self.item_id_var, width=22).grid(
            row=0, column=1, padx=5, pady=5
        )

        ttk.Label(form, text="Item Name:").grid(
            row=0, column=2, padx=5, pady=5
        )
        ttk.Entry(form, textvariable=self.item_name_var, width=25).grid(
            row=0, column=3, padx=5, pady=5
        )

        ttk.Label(form, text="Quantity:").grid(
            row=1, column=0, padx=5, pady=5
        )
        ttk.Entry(form, textvariable=self.quantity_var, width=22).grid(
            row=1, column=1, padx=5, pady=5
        )

        ttk.Label(form, text="Student Name:").grid(
            row=1, column=2, padx=5, pady=5
        )
        ttk.Entry(form, textvariable=self.student_var, width=25).grid(
            row=1, column=3, padx=5, pady=5
        )

        actions = ttk.Frame(self.root)
        actions.pack(fill="x", padx=12, pady=5)

        ttk.Button(
            actions, text="Add Equipment",
            command=self.add_equipment
        ).pack(side="left", padx=4)

        ttk.Button(
            actions, text="Checkout",
            command=self.checkout_item
        ).pack(side="left", padx=4)

        ttk.Button(
            actions, text="Return",
            command=self.return_item
        ).pack(side="left", padx=4)

        ttk.Button(
            actions, text="Clear Fields",
            command=self.clear_fields
        ).pack(side="left", padx=4)

        search_frame = ttk.Frame(self.root)
        search_frame.pack(fill="x", padx=12, pady=8)

        ttk.Label(
            search_frame, text="Search by ID or name:"
        ).pack(side="left", padx=4)

        ttk.Entry(
            search_frame, textvariable=self.search_var, width=30
        ).pack(side="left", padx=4)

        ttk.Button(
            search_frame, text="Search",
            command=self.search_records
        ).pack(side="left", padx=4)

        ttk.Button(
            search_frame, text="Show All",
            command=self.refresh_table
        ).pack(side="left", padx=4)

        columns = (
            "item_id", "item_name", "quantity",
            "status", "student", "checkout_date"
        )

        self.tree = ttk.Treeview(
            self.root,
            columns=columns,
            show="headings",
            height=13
        )

        headings = {
            "item_id": "Item ID",
            "item_name": "Item Name",
            "quantity": "Quantity",
            "status": "Status",
            "student": "Student",
            "checkout_date": "Checkout Date"
        }

        widths = {
            "item_id": 100,
            "item_name": 190,
            "quantity": 80,
            "status": 100,
            "student": 170,
            "checkout_date": 120
        }

        for col in columns:
            self.tree.heading(col, text=headings[col])
            self.tree.column(
                col, width=widths[col], anchor="center"
            )

        self.tree.pack(
            fill="both", expand=True, padx=12, pady=6
        )

        self.status_var = tk.StringVar(value="Ready")

        ttk.Label(
            self.root,
            textvariable=self.status_var,
            relief="sunken",
            anchor="w"
        ).pack(fill="x", side="bottom")

    def load_records(self):
        if not os.path.exists(DATA_FILE):
            self.save_records()
            return

        try:
            with open(
                DATA_FILE, "r", newline="", encoding="utf-8"
            ) as file:
                reader = csv.DictReader(file)
                self.records = list(reader)

        except (OSError, csv.Error) as error:
            messagebox.showerror(
                "File Error", f"Could not read records:\n{error}"
            )
            self.records = []

    def save_records(self):
        try:
            with open(
                DATA_FILE, "w", newline="", encoding="utf-8"
            ) as file:
                writer = csv.DictWriter(
                    file, fieldnames=FIELDS
                )
                writer.writeheader()
                writer.writerows(self.records)

        except OSError as error:
            messagebox.showerror(
                "File Error", f"Could not save records:\n{error}"
            )

    def refresh_table(self, rows=None):
        for row in self.tree.get_children():
            self.tree.delete(row)

        display_rows = self.records if rows is None else rows

        for record in display_rows:
            values = tuple(
                record.get(field, "") for field in FIELDS
            )
            self.tree.insert("", "end", values=values)

        self.status_var.set(
            f"Total equipment records: {len(self.records)}"
        )

    def find_record(self, item_id):
        for record in self.records:
            if record["item_id"].lower() == item_id.lower():
                return record
        return None

    def add_equipment(self):
        item_id = self.item_id_var.get().strip()
        item_name = self.item_name_var.get().strip()
        quantity_text = self.quantity_var.get().strip()

        if not item_id or not item_name or not quantity_text:
            messagebox.showwarning(
                "Missing Details",
                "Enter item ID, item name, and quantity."
            )
            return

        try:
            quantity = int(quantity_text)
            if quantity <= 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning(
                "Invalid Quantity",
                "Quantity must be a positive whole number."
            )
            return

        if self.find_record(item_id):
            messagebox.showwarning(
                "Duplicate ID",
                "An item with this ID already exists."
            )
            return

        self.records.append({
            "item_id": item_id,
            "item_name": item_name,
            "quantity": str(quantity),
            "status": "Available",
            "student": "",
            "checkout_date": ""
        })

        self.save_records()
        self.refresh_table()
        self.clear_fields()

        messagebox.showinfo(
            "Success", "Equipment added successfully."
        )

    def checkout_item(self):
        item_id = self.item_id_var.get().strip()
        student = self.student_var.get().strip()

        if not item_id or not student:
            messagebox.showwarning(
                "Missing Details",
                "Enter the item ID and student name."
            )
            return

        record = self.find_record(item_id)

        if record is None:
            messagebox.showerror(
                "Not Found",
                "No equipment record matches this item ID."
            )
            return

        if record["status"] == "Issued":
            messagebox.showwarning(
                "Unavailable", "This item is already issued."
            )
            return

        record["status"] = "Issued"
        record["student"] = student
        record["checkout_date"] = date.today().isoformat()

        self.save_records()
        self.refresh_table()

        messagebox.showinfo(
            "Checkout Complete",
            f"{record['item_name']} issued to {student}."
        )

    def return_item(self):
        item_id = self.item_id_var.get().strip()

        if not item_id:
            messagebox.showwarning(
                "Missing ID", "Enter the item ID to return."
            )
            return

        record = self.find_record(item_id)

        if record is None:
            messagebox.showerror(
                "Not Found",
                "No equipment record matches this item ID."
            )
            return

        if record["status"] != "Issued":
            messagebox.showinfo(
                "Already Available",
                "This item is not currently issued."
            )
            return

        record["status"] = "Available"
        record["student"] = ""
        record["checkout_date"] = ""

        self.save_records()
        self.refresh_table()

        messagebox.showinfo(
            "Return Complete",
            "Equipment returned successfully."
        )

    def search_records(self):
        query = self.search_var.get().strip().lower()

        if not query:
            self.refresh_table()
            return

        matches = [
            record for record in self.records
            if query in record["item_id"].lower()
            or query in record["item_name"].lower()
        ]

        self.refresh_table(matches)
        self.status_var.set(
            f"Matching records: {len(matches)}"
        )

    def clear_fields(self):
        self.item_id_var.set("")
        self.item_name_var.set("")
        self.quantity_var.set("")
        self.student_var.set("")

if __name__ == "__main__":
    main_window = tk.Tk()
    app = LabEquipmentTracker(main_window)
    main_window.mainloop()