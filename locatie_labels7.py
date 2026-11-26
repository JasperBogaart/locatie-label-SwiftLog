import math
import tkinter as tk
from tkinter import ttk, messagebox
from reportlab.pdfgen import canvas
from reportlab.graphics.barcode import code128, qr
from reportlab.graphics.shapes import Drawing
from reportlab.lib.units import cm as CM
from reportlab.pdfbase import pdfmetrics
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
PORTRAIT_LABEL_WIDTH = 11 * CM
PORTRAIT_LABEL_HEIGHT = 29.7 * CM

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


def generate_portrait_labels():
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
    if loc_from > loc_to or hoogte_aantal < 1:
        messagebox.showerror("Fout", "Controleer het locatiebereik en het aantal hoogtes")
        return

    file_name = "locatie_labels_staand.pdf"
    c = canvas.Canvas(
        file_name,
        pagesize=(PORTRAIT_LABEL_WIDTH, PORTRAIT_LABEL_HEIGHT),
    )
    header_height = PORTRAIT_LABEL_HEIGHT * 0.27
    header_line_height = header_height / 2
    content_top = PORTRAIT_LABEL_HEIGHT - header_height
    bottom_margin = 0.4 * CM
    row_height = (content_top - bottom_margin) / hoogte_aantal
    code_max_width = PORTRAIT_LABEL_WIDTH * 0.60
    code_max_height = row_height * 0.65
    number_max_width = PORTRAIT_LABEL_WIDTH * 0.28
    qr_size = min(3.2 * CM, code_max_height, code_max_width)
    number_widths = []
    for hoogte in range(1, hoogte_aantal + 1):
        number = str(hoogte)
        number_size = min(
            60,
            row_height * 0.65,
            number_max_width / pdfmetrics.stringWidth(number, "Helvetica-Bold", 1),
        )
        number_widths.append(
            pdfmetrics.stringWidth(number, "Helvetica-Bold", number_size)
        )
    column_gap = 0.3 * CM
    number_column_width = max(number_widths)
    gang_width = (
        PORTRAIT_LABEL_WIDTH * 0.50 + number_column_width / 2 + qr_size / 2
    )
    gang_center_x = PORTRAIT_LABEL_WIDTH / 2

    for loc in range(loc_from, loc_to + 1):
        locatie = f"{loc:03d}"
        font_name = "Helvetica-Bold"
        font_size = min(
            120,
            header_line_height * 0.9,
            gang_width / pdfmetrics.stringWidth(gang, font_name, 1),
            PORTRAIT_LABEL_WIDTH * 0.9
            / pdfmetrics.stringWidth(locatie, font_name, 1),
        )

        for line_index, text in enumerate((gang, locatie)):
            center_y = PORTRAIT_LABEL_HEIGHT - header_line_height * (line_index + 0.5)
            c.setFont(font_name, font_size)
            c.drawCentredString(
                gang_center_x if line_index == 0 else PORTRAIT_LABEL_WIDTH / 2,
                center_y - font_size * 0.35,
                text,
            )

        for index in range(hoogte_aantal):
            hoogte = index + 1
            value = f"{gang}{locatie}{hoogte:02d}"
            center_y = content_top - row_height * (index + 0.5)

            if code_type == "Code128":
                bc = code128.Code128(
                    value,
                    barHeight=min(2 * CM, code_max_height),
                    barWidth=1,
                )
                angle_radians = math.radians(barcode_angle)
                cos_angle = abs(math.cos(angle_radians))
                sin_angle = abs(math.sin(angle_radians))
                rotated_width = cos_angle * bc.width + sin_angle * bc.height
                rotated_height = sin_angle * bc.width + cos_angle * bc.height
                scale = min(
                    1,
                    code_max_width / rotated_width,
                    code_max_height / rotated_height,
                )
                rendered_code_width = rotated_width * scale

            elif code_type == "QR-code":
                qr_widget = qr.QrCodeWidget(value)
                bounds = qr_widget.getBounds()
                width = bounds[2] - bounds[0]
                height = bounds[3] - bounds[1]
                drawing = Drawing(
                    qr_size,
                    qr_size,
                    transform=[qr_size / width, 0, 0, qr_size / height, 0, 0],
                )
                drawing.add(qr_widget)
                rendered_code_width = qr_size

            number = str(hoogte)
            number_font = "Helvetica-Bold"
            number_size = min(
                60,
                row_height * 0.65,
                number_max_width / pdfmetrics.stringWidth(number, number_font, 1),
            )
            number_width = pdfmetrics.stringWidth(number, number_font, number_size)
            group_width = number_width + column_gap + rendered_code_width
            group_left = (PORTRAIT_LABEL_WIDTH - group_width) / 2
            number_center_x = group_left + number_width / 2
            code_center_x = group_left + number_width + column_gap + rendered_code_width / 2
            c.setFont(number_font, number_size)
            c.drawCentredString(
                number_center_x,
                center_y - number_size * 0.35,
                number,
            )

            c.saveState()
            c.translate(code_center_x, center_y)
            c.rotate(barcode_angle)

            if code_type == "Code128":
                c.scale(scale, scale)
                bc.drawOn(c, -bc.width / 2, -bc.height / 2)

            elif code_type == "QR-code":
                drawing.drawOn(c, -qr_size / 2, -qr_size / 2)

            c.restoreState()

        c.showPage()

    c.save()
    messagebox.showinfo("Klaar", f"PDF aangemaakt:\n{os.path.abspath(file_name)}")


# ================= GUI =================
root = tk.Tk()
root.title("Locatie Label Generator v7")
root.geometry("440x400")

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
generate_btn = ttk.Button(
    frame,
    text="Genereer liggende PDF",
    command=generate_labels,
)
generate_btn.grid(row=2, column=0, pady=15, padx=(0, 5), sticky="ew", ipady=5)
generate_portrait_btn = ttk.Button(
    frame,
    text="Genereer staande PDF",
    command=generate_portrait_labels,
)
generate_portrait_btn.grid(row=2, column=1, pady=15, padx=(5, 0), sticky="ew", ipady=5)
frame.columnconfigure(0, weight=1)
frame.columnconfigure(1, weight=1)

root.mainloop()
