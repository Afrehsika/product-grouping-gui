import pandas as pd
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import os

def upload_file():
    file_path = filedialog.askopenfilename(
        title="Select CSV file",
        filetypes=[("CSV Files", "*.csv")]
    )
    if file_path:
        file_entry.delete(0, tk.END)
        file_entry.insert(0, file_path)

def select_save_location():
    save_path = filedialog.askdirectory(
        title="Select folder to save output file"
    )
    if save_path:
        save_entry.delete(0, tk.END)
        save_entry.insert(0, save_path)

def process_file():
    file_path = file_entry.get()
    output_name = output_entry.get()
    save_location = save_entry.get()

    if not file_path or not output_name:
        messagebox.showwarning("Warning", "Please select a file and enter an output name.")
        return
    
    if not save_location:
        messagebox.showwarning("Warning", "Please select a save location.")
        return

    try:
        df = pd.read_csv(file_path)

        # Normalize column names
        df.columns = [c.lower().strip() for c in df.columns]

        if 'product' not in df.columns or 'qty' not in df.columns:
            messagebox.showerror("Error", "CSV must contain 'Product' and 'Qty' columns.")
            return

        # Group and sum
        grouped_df = df.groupby('product', as_index=False)['qty'].sum()

        # Save file to selected location
        output_file = os.path.join(save_location, f"{output_name}.csv")
        grouped_df.to_csv(output_file, index=False)

        # Show in GUI
        display_results(grouped_df)

        messagebox.showinfo("Success", f"File processed successfully!\nSaved as {output_file}")

    except Exception as e:
        messagebox.showerror("Error", f"An error occurred:\n{e}")

def display_results(grouped_df):
    # Clear previous results
    for widget in result_frame.winfo_children():
        widget.destroy()

    # Create treeview
    tree = ttk.Treeview(result_frame, columns=list(grouped_df.columns), show='headings', height=10)
    
    for col in grouped_df.columns:
        tree.heading(col, text=col.capitalize())
        tree.column(col, anchor='center', width=150)

    # Insert rows
    for _, row in grouped_df.iterrows():
        tree.insert('', 'end', values=list(row))

    # Scrollbars
    vsb = ttk.Scrollbar(result_frame, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=vsb.set)
    vsb.pack(side='right', fill='y')

    tree.pack(fill='both', expand=True, padx=5, pady=5)

# Create window
root = tk.Tk()
root.title("Product Quantity Grouper")
root.geometry("550x600")
root.resizable(False, False)

# Upload section
tk.Label(root, text="Select CSV File:", font=("Arial", 11)).pack(pady=5)
file_entry = tk.Entry(root, width=45)
file_entry.pack(pady=2)
tk.Button(root, text="Browse", command=upload_file, bg="#4CAF50", fg="white").pack(pady=5)

# Save location section
tk.Label(root, text="Select Save Location:", font=("Arial", 11)).pack(pady=5)
save_entry = tk.Entry(root, width=45)
save_entry.pack(pady=2)
tk.Button(root, text="Browse Folder", command=select_save_location, bg="#FF9800", fg="white").pack(pady=5)

# Output name
tk.Label(root, text="Enter Output File Name (no .csv):", font=("Arial", 11)).pack(pady=5)
output_entry = tk.Entry(root, width=45)
output_entry.pack(pady=2)

# Process button
tk.Button(root, text="Process File", command=process_file, bg="#2196F3", fg="white", font=("Arial", 11)).pack(pady=10)

# Frame to display results
result_frame = tk.Frame(root, relief=tk.SUNKEN, borderwidth=2)
result_frame.pack(fill='both', expand=True, padx=10, pady=10)

root.mainloop()
