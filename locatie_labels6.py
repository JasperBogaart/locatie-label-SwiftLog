import tkinter as tk
from tkinter import ttk, messagebox
from reportlab.pdfgen import canvas
from reportlab.graphics.barcode import code128, qr
from reportlab.graphics.shapes import Drawing
from reportlab.lib.units import cm as CM
import os
# Dummy imports voor PyInstaller om alle barcode-modules te bundelen
# Dummy imports voor PyInstaller
import reportlab.graphics.barcode.code128
import reportlab.graphics.barcode.code39
import reportlab.graphics.barcode.code93
import reportlab.graphics.barcode.common
import reportlab.graphics.barcode.eanbc
import reportlab.graphics.barcode.qr
import reportlab.graphics.barcode.usps
import reportlab.graphics.barcode.usps4s
import reportlab.graphics.barcode.widgets
import reportlab.graphics.barcode.dmtx
import reportlab.graphics.barcode.ecc200datamatrix
import reportlab.graphics.barcode.qrencoder



LABEL_WIDTH = 30 * CM
LABEL_HEIGHT = 13 * CM

def generate_labels():
    try:
        gang = gang_entry.get().strip()
        loc_from = int(loc_from_entry.get())
        loc_to = int(loc_to_entry.get())
        hoogte_aantal = int(hoogte_entry.get())
        barcode_angle = float(barcode_angle_entry.get())
        code_type = barcode_type_var.get()
    except ValueError:
        messagebox.showerror("Fout", "Controleer alle invoervelden")
        return

    if not gang:
        messagebox.showerror("Fout", "Gang mag niet leeg zijn")
        return

    file_name = "locatie_labels.pdf"
    c = canvas.Canvas(file_name, pagesize=(LABEL_WIDTH, LABEL_HEIGHT))

    for loc in range(loc_from, loc_to + 1):
        locatie = f"{loc:03d}"

        # Zones
        top_h = LABEL_HEIGHT * 0.50
        mid_h = LABEL_HEIGHT * 0.30
        bot_h = LABEL_HEIGHT * 0.20

        # ===== BOVENSTE ZONE =====
        c.setFont("Helvetica-Bold", 200)
        y_top_center = LABEL_HEIGHT - top_h / 1.5

        c.drawCentredString(LABEL_WIDTH * 0.25, y_top_center - 40, gang)
        c.drawCentredString(LABEL_WIDTH * 0.50, y_top_center - 40, "-")
        c.drawCentredString(LABEL_WIDTH * 0.75, y_top_center - 40, locatie)

        # ===== MIDDELSTE ZONE =====
        c.setFont("Helvetica-Bold", 60)
        col_width = LABEL_WIDTH / hoogte_aantal
        mid_y = bot_h + mid_h / 2

        for i in range(hoogte_aantal):
            x = col_width * i + col_width / 2
            c.drawCentredString(x, mid_y - 10, str(i + 1))

        # ===== ONDERSTE ZONE (codes) =====
        for i in range(hoogte_aantal):
            hoogte = i + 1
            value = f"{gang}{locatie}{hoogte:02d}"

            x = col_width * i + col_width / 2
            y = 1.2 * CM

            c.saveState()
            c.translate(x, y)
            c.rotate(barcode_angle)

            if code_type == "Code128":
                bc = code128.Code128(value, barHeight=2 * CM, barWidth=1)
                bc.drawOn(c, -bc.width / 2, 0)

            elif code_type == "QR-code":
                qr_widget = qr.QrCodeWidget(value)
                bounds = qr_widget.getBounds()
                size = 3 * CM
                width = bounds[2] - bounds[0]
                height = bounds[3] - bounds[1]
                d = Drawing(size, size, transform=[
                    size / width, 0, 0, size / height, 0, 0
                ])
                d.add(qr_widget)
                d.drawOn(c, -size / 2, 0)

            c.restoreState()

        c.showPage()

    c.save()
    messagebox.showinfo("Klaar", f"PDF aangemaakt:\n{os.path.abspath(file_name)}")


# ================= GUI =================
root = tk.Tk()
root.title("Locatie Label Generator")
root.geometry("400x400")

# Maak stijl voor consistente padding
style = ttk.Style()
style.configure("TLabel", padding=5)
style.configure("TEntry", padding=5)
style.configure("TButton", padding=5)

# ===== TITEL =====
ttk.Label(root, text="Locatie Label Generator", font=("Helvetica", 16, "bold")).pack(pady=10)

# ===== FRAME VOOR ALLE INPUTS =====
frame = ttk.Frame(root, padding=10)
frame.pack(fill="both", expand=True)

# ==== Locatie instellingen ====
loc_frame = ttk.LabelFrame(frame, text="Locatie instellingen", padding=10)
loc_frame.grid(row=0, column=0, columnspan=2, sticky="ew", pady=5)

ttk.Label(loc_frame, text="Gang (bv C22):").grid(row=0, column=0, sticky="w")
gang_entry = ttk.Entry(loc_frame)
gang_entry.grid(row=0, column=1, sticky="ew")
gang_entry.insert(0, "C22")  # standaardwaarde

ttk.Label(loc_frame, text="Locatie van:").grid(row=1, column=0, sticky="w")
loc_from_entry = ttk.Entry(loc_frame)
loc_from_entry.grid(row=1, column=1, sticky="ew")
loc_from_entry.insert(0, "001")

ttk.Label(loc_frame, text="Locatie tot:").grid(row=2, column=0, sticky="w")
loc_to_entry = ttk.Entry(loc_frame)
loc_to_entry.grid(row=2, column=1, sticky="ew")
loc_to_entry.insert(0, "200")

ttk.Label(loc_frame, text="Aantal hoog:").grid(row=3, column=0, sticky="w")
hoogte_entry = ttk.Entry(loc_frame)
hoogte_entry.grid(row=3, column=1, sticky="ew")
hoogte_entry.insert(0, "5")

# ==== Barcode instellingen ====
barcode_frame = ttk.LabelFrame(frame, text="Barcode instellingen", padding=10)
barcode_frame.grid(row=1, column=0, columnspan=2, sticky="ew", pady=5)

ttk.Label(barcode_frame, text="Barcode rotatie (°):").grid(row=0, column=0, sticky="w")
barcode_angle_entry = ttk.Entry(barcode_frame)
barcode_angle_entry.grid(row=0, column=1, sticky="ew")
barcode_angle_entry.insert(0, "0")

ttk.Label(barcode_frame, text="Code type:").grid(row=1, column=0, sticky="w")
barcode_type_var = tk.StringVar(value="Code128")
barcode_type_menu = ttk.Combobox(
    barcode_frame,
    textvariable=barcode_type_var,
    values=["Code128", "QR-code"],
    state="readonly"
)
barcode_type_menu.grid(row=1, column=1, sticky="ew")

# Zorg dat de tweede kolom uitrekt
loc_frame.columnconfigure(1, weight=1)
barcode_frame.columnconfigure(1, weight=1)

# ===== GENEREER BUTTON =====
generate_btn = ttk.Button(frame, text="Genereer labels (PDF)", command=generate_labels)
generate_btn.grid(row=2, column=0, columnspan=2, pady=15, ipadx=10, ipady=5)

root.mainloop()
