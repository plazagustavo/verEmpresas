"""
Ventanas emergentes (Toplevel) de la aplicación.
Cada función crea y gestiona su propio diálogo.
"""

import tkinter as tk
from tkinter import ttk
from datetime import datetime
from typing import Callable, Optional, Tuple


def _centrar_toplevel(win: tk.Toplevel, ancho: int, alto: int) -> None:
    win.update_idletasks()
    x = (win.winfo_screenwidth()  // 2) - (ancho // 2)
    y = (win.winfo_screenheight() // 2) - (alto  // 2)
    win.geometry(f"{ancho}x{alto}+{x}+{y}")


def dialogo_columnas(parent: tk.Tk, config: dict, on_guardar: Callable[[dict], None]) -> None:
    """
    Diálogo para configurar las columnas del Excel y fila de inicio.
    Llama on_guardar cuando el usuario confirma.
    """
    win = tk.Toplevel(parent)
    win.title("Configurar Columnas")
    win.resizable(False, False)
    win.transient(parent)
    win.grab_set()
    _centrar_toplevel(win, 450, 380)

    frame = tk.Frame(win, padx=25, pady=25, bg="#F9FAFB")
    frame.pack(fill=tk.BOTH, expand=True)

    tk.Label(frame, text="Configuración de Columnas",
             font=("Segoe UI", 13, "bold"), bg="#F9FAFB", fg="#1F2937").pack(pady=12)

    def _campo(label: str, valor: str) -> tk.Entry:
        tk.Label(frame, text=label, font=("Segoe UI", 9, "bold"),
                 bg="#F9FAFB", fg="#374151").pack(anchor="w", pady=(12, 3))
        e = tk.Entry(frame, font=("Segoe UI", 11), width=15, relief=tk.SOLID, bd=1)
        e.pack(pady=3)
        e.insert(0, valor)
        return e

    entry_empresa   = _campo("Columna de Empresa:",   config["col_empresa"])
    entry_localidad = _campo("Columna de Localidad:", config["col_localidad"])
    entry_fila      = _campo("Fila de inicio:",       str(config["fila_inicio"]))

    var_dup = tk.BooleanVar(value=config["evitar_duplicados"])
    tk.Checkbutton(frame, text="Evitar duplicados", variable=var_dup,
                   font=("Segoe UI", 9), bg="#F9FAFB", fg="#374151").pack(pady=12)

    def _guardar():
        try:
            nuevo = {
                "col_empresa":       entry_empresa.get().upper().strip(),
                "col_localidad":     entry_localidad.get().upper().strip(),
                "fila_inicio":       int(entry_fila.get()),
                "evitar_duplicados": var_dup.get(),
            }
            on_guardar(nuevo)
            win.destroy()
        except Exception as e:
            from tkinter import messagebox
            messagebox.showerror("Error", f"Error:\n{str(e)}", parent=win)

    btns = tk.Frame(frame, bg="#F9FAFB")
    btns.pack(pady=18)
    tk.Button(btns, text="Guardar",  command=_guardar,
              bg="#107C10", fg="white", font=("Segoe UI", 9, "bold"),
              padx=25, pady=8, relief=tk.FLAT, cursor="hand2").pack(side=tk.LEFT, padx=4)
    tk.Button(btns, text="Cancelar", command=win.destroy,
              bg="#6B7280", fg="white", font=("Segoe UI", 9, "bold"),
              padx=25, pady=8, relief=tk.FLAT, cursor="hand2").pack(side=tk.LEFT, padx=4)


def dialogo_mes_fecha(
    parent: tk.Tk,
    mes_actual: Optional[str],
    on_aplicar: Callable[[str, str], None],
) -> None:
    """
    Diálogo para configurar mes y fecha de vencimiento.
    Llama on_aplicar(mes, fecha_str) cuando el usuario confirma.
    """
    win = tk.Toplevel(parent)
    win.title("Configurar Mes y Fecha")
    win.resizable(False, False)
    win.transient(parent)
    win.grab_set()
    _centrar_toplevel(win, 480, 380)

    frame = tk.Frame(win, padx=25, pady=25, bg="#F9FAFB")
    frame.pack(fill=tk.BOTH, expand=True)

    tk.Label(frame, text="Configuración de Vencimiento",
             font=("Segoe UI", 13, "bold"), bg="#F9FAFB", fg="#1F2937").pack(pady=12)
    tk.Label(frame, text="Mes correspondiente:",
             font=("Segoe UI", 10, "bold"), bg="#F9FAFB", fg="#374151").pack(anchor="w", pady=(12, 3))

    MESES = ["Enero","Febrero","Marzo","Abril","Mayo","Junio",
             "Julio","Agosto","Septiembre","Octubre","Noviembre","Diciembre"]
    combo_mes = ttk.Combobox(frame, values=MESES, state="readonly",
                              font=("Segoe UI", 10), width=28)
    combo_mes.pack(pady=3)
    if mes_actual and mes_actual in MESES:
        combo_mes.current(MESES.index(mes_actual))
    else:
        combo_mes.current(datetime.now().month - 1)

    tk.Label(frame, text="Fecha de vencimiento:",
             font=("Segoe UI", 10, "bold"), bg="#F9FAFB", fg="#374151").pack(anchor="w", pady=(18, 3))

    frame_fecha = tk.Frame(frame, bg="#F9FAFB")
    frame_fecha.pack(pady=3)
    entry_fecha = tk.Entry(frame_fecha, font=("Segoe UI", 10), width=18, relief=tk.SOLID, bd=1)
    entry_fecha.pack(side=tk.LEFT, padx=3)
    entry_fecha.insert(0, datetime.now().strftime("%d/%m/%Y"))
    tk.Label(frame_fecha, text="(DD/MM/AAAA)",
             font=("Segoe UI", 8, "italic"), fg="#6B7280", bg="#F9FAFB").pack(side=tk.LEFT, padx=3)

    def _aplicar():
        try:
            mes = combo_mes.get()
            fecha_str = entry_fecha.get()
            datetime.strptime(fecha_str, "%d/%m/%Y")
            on_aplicar(mes, fecha_str)
            win.destroy()
        except ValueError:
            from tkinter import messagebox
            messagebox.showerror("Error", "Formato inválido.\nUse DD/MM/AAAA", parent=win)

    btns = tk.Frame(frame, bg="#F9FAFB")
    btns.pack(pady=25, fill=tk.X)
    tk.Button(btns, text="Aplicar",  command=_aplicar,
              bg="#0078D4", fg="white", font=("Segoe UI", 10, "bold"),
              padx=35, pady=10, relief=tk.FLAT, cursor="hand2").pack(side=tk.LEFT, padx=8, expand=True)
    tk.Button(btns, text="Cancelar", command=win.destroy,
              bg="#6B7280", fg="white", font=("Segoe UI", 10, "bold"),
              padx=35, pady=10, relief=tk.FLAT, cursor="hand2").pack(side=tk.LEFT, padx=8, expand=True)


def dialogo_actualizar_fecha(
    parent: tk.Tk,
    cantidad_seleccionadas: int,
    on_aplicar: Callable[[str, str], None],
) -> None:
    """
    Diálogo para actualizar fecha de vencimiento en empresas seleccionadas.
    Llama on_aplicar(mes, fecha_str) cuando el usuario confirma.
    """
    win = tk.Toplevel(parent)
    win.title("Actualizar Fecha de Vencimiento")
    win.resizable(False, False)
    win.transient(parent)
    win.grab_set()
    _centrar_toplevel(win, 500, 400)

    frame = tk.Frame(win, padx=25, pady=25, bg="#F9FAFB")
    frame.pack(fill=tk.BOTH, expand=True)

    tk.Label(frame, text="Actualizar Fecha de Vencimiento",
             font=("Segoe UI", 13, "bold"), bg="#F9FAFB", fg="#1F2937").pack(pady=12)
    tk.Label(frame, text=f"Empresas seleccionadas: {cantidad_seleccionadas}",
             font=("Segoe UI", 9), bg="#F9FAFB", fg="#6B7280").pack(pady=8)

    tk.Label(frame, text="Mes correspondiente:",
             font=("Segoe UI", 10, "bold"), bg="#F9FAFB", fg="#374151").pack(anchor="w", pady=(12, 3))

    MESES = ["Enero","Febrero","Marzo","Abril","Mayo","Junio",
             "Julio","Agosto","Septiembre","Octubre","Noviembre","Diciembre"]
    combo_mes = ttk.Combobox(frame, values=MESES, state="readonly",
                              font=("Segoe UI", 10), width=28)
    combo_mes.pack(pady=3)
    combo_mes.current(datetime.now().month - 1)

    tk.Label(frame, text="Nueva fecha de vencimiento:",
             font=("Segoe UI", 10, "bold"), bg="#F9FAFB", fg="#374151").pack(anchor="w", pady=(18, 3))

    frame_fecha = tk.Frame(frame, bg="#F9FAFB")
    frame_fecha.pack(pady=3)
    entry_fecha = tk.Entry(frame_fecha, font=("Segoe UI", 10), width=18, relief=tk.SOLID, bd=1)
    entry_fecha.pack(side=tk.LEFT, padx=3)
    entry_fecha.insert(0, datetime.now().strftime("%d/%m/%Y"))
    tk.Label(frame_fecha, text="(DD/MM/AAAA)",
             font=("Segoe UI", 8, "italic"), fg="#6B7280", bg="#F9FAFB").pack(side=tk.LEFT, padx=3)

    def _aplicar():
        try:
            mes = combo_mes.get()
            fecha_str = entry_fecha.get()
            datetime.strptime(fecha_str, "%d/%m/%Y")
            on_aplicar(mes, fecha_str)
            win.destroy()
        except ValueError:
            from tkinter import messagebox
            messagebox.showerror("Error", "Formato inválido.\nUse DD/MM/AAAA", parent=win)

    btns = tk.Frame(frame, bg="#F9FAFB")
    btns.pack(pady=25, fill=tk.X)
    tk.Button(btns, text="Actualizar", command=_aplicar,
              bg="#6B69D6", fg="white", font=("Segoe UI", 10, "bold"),
              padx=35, pady=10, relief=tk.FLAT, cursor="hand2").pack(side=tk.LEFT, padx=8, expand=True)
    tk.Button(btns, text="Cancelar", command=win.destroy,
              bg="#6B7280", fg="white", font=("Segoe UI", 10, "bold"),
              padx=35, pady=10, relief=tk.FLAT, cursor="hand2").pack(side=tk.LEFT, padx=8, expand=True)


def dialogo_vista_previa(parent: tk.Tk, empresa: dict) -> None:
    """Muestra la vista previa de detalle de una empresa."""

    def display_value(v) -> str:
        return str(v).strip() if v and str(v).strip() else "N/A"

    win = tk.Toplevel(parent)
    win.title(f"Vista Previa - {empresa['empresa']}")
    win.geometry("700x800")
    win.resizable(True, True)
    win.transient(parent)
    _centrar_toplevel(win, 700, 800)

    canvas = tk.Canvas(win, bg="white", highlightthickness=0)
    scrollbar = tk.Scrollbar(win, orient=tk.VERTICAL, command=canvas.yview)
    scrollable_frame = tk.Frame(canvas, bg="white")

    scrollable_frame.bind(
        "<Configure>",
        lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
    )
    canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)

    # ── Header ───────────────────────────────────────────────────────────────
    header = tk.Frame(scrollable_frame, bg="#0078D4", height=80)
    header.pack(fill=tk.X)
    header.pack_propagate(False)
    tk.Label(header, text=empresa["empresa"],
             font=("Segoe UI", 16, "bold"), bg="#0078D4", fg="white",
             wraplength=650).pack(pady=15, padx=20)

    content = tk.Frame(scrollable_frame, bg="white")
    content.pack(fill=tk.BOTH, expand=True, padx=25, pady=20)

    def _seccion(parent, bg, fg, titulo):
        sec = tk.Frame(parent, bg=bg, relief=tk.SOLID, bd=1)
        sec.pack(fill=tk.X, pady=(0, 15))
        tk.Label(sec, text=titulo, font=("Segoe UI", 11, "bold"),
                 bg=bg, fg=fg, anchor="w").pack(fill=tk.X, padx=15, pady=10)
        inner = tk.Frame(sec, bg="white")
        inner.pack(fill=tk.X, padx=15, pady=(0, 10))
        return inner

    def _fila(parent, label, valor, label_color="#374151", valor_color="#6B7280", bold=False):
        row = tk.Frame(parent, bg="white")
        row.pack(fill=tk.X, pady=4)
        tk.Label(row, text=label, font=("Segoe UI", 9, "bold"),
                 bg="white", fg=label_color, width=20, anchor="w").pack(side=tk.LEFT, padx=(10, 5))
        font = ("Segoe UI", 10, "bold") if bold else ("Segoe UI", 9)
        tk.Label(row, text=display_value(valor), font=font,
                 bg="white", fg=valor_color, wraplength=450, justify=tk.LEFT).pack(side=tk.LEFT, fill=tk.X, expand=True)

    # Info general
    info = _seccion(content, "#F0F8FF", "#0078D4", "📋 INFORMACIÓN GENERAL")
    _fila(info, "Razón Social:", empresa.get("empresa"),  label_color="#0078D4", valor_color="#1F2937", bold=True)
    _fila(info, "CUIT:",         empresa.get("cuit"))
    _fila(info, "Teléfono:",     empresa.get("telefono"))
    _fila(info, "Email:",        empresa.get("email"))

    # Ubicación
    ubic = _seccion(content, "#FFF8F0", "#D97706", "📍 UBICACIÓN")
    _fila(ubic, "Domicilio:", empresa.get("domicilio"), label_color="#D97706")
    _fila(ubic, "Localidad:", empresa.get("localidad"), label_color="#D97706")
    _fila(ubic, "Provincia:", empresa.get("provincia"), label_color="#D97706")

    # Estadísticas
    stats = _seccion(content, "#F0FFF4", "#107C10", "📊 ESTADÍSTICAS")
    sc = tk.Frame(stats, bg="white")
    sc.pack(fill=tk.X, pady=5)

    exams_summary = empresa.get("examenes", [])
    total_tipos = len(exams_summary)
    total_estudios = sum(c for c, _ in exams_summary)

    for label, valor, bg_card, fg_card in [
        ("👥 Total Empleados",  empresa.get("total_empleados", "N/A"), "#E8F5E9", "#1B5E20"),
        ("📋 Tipos de Estudios", total_tipos or "N/A",                "#E3F2FD", "#0D47A1"),
        ("🔬 Total Estudios",    total_estudios or "N/A",             "#FFF3E0", "#BF360C"),
    ]:
        card = tk.Frame(sc, bg=bg_card, relief=tk.SOLID, bd=1)
        card.pack(side=tk.LEFT, padx=10, pady=5, fill=tk.BOTH, expand=True)
        tk.Label(card, text=label, font=("Segoe UI", 9, "bold"),
                 bg=bg_card, fg=fg_card).pack(pady=(10, 5))
        tk.Label(card, text=str(valor), font=("Segoe UI", 20, "bold"),
                 bg=bg_card, fg=fg_card).pack(pady=(0, 10))

    # Exámenes detallados
    if exams_summary:
        exm = _seccion(content, "#FFF0F5", "#C2185B", "🔬 RESUMEN DETALLADO DE EXÁMENES")
        for count, exam_type in exams_summary:
            row = tk.Frame(exm, bg="white", relief=tk.SOLID, bd=1)
            row.pack(fill=tk.X, pady=2)
            badge = tk.Frame(row, bg="#E91E63", width=60)
            badge.pack(side=tk.LEFT, fill=tk.Y)
            badge.pack_propagate(False)
            tk.Label(badge, text=str(count), font=("Segoe UI", 11, "bold"),
                     bg="#E91E63", fg="white").pack(expand=True)
            tk.Label(row, text=exam_type, font=("Segoe UI", 9),
                     bg="white", fg="#374151", anchor="w", padx=15).pack(
                side=tk.LEFT, fill=tk.X, expand=True, pady=8)

    # Estado
    est = _seccion(content, "#F5F5F5", "#424242", "⏰ ESTADO Y VENCIMIENTO")
    _fila(est, "Mes Asignado:",      empresa.get("mes"))
    _fila(est, "Fecha Vencimiento:", empresa.get("fecha_vencimiento"))
    estado_text  = "✅ Completado" if empresa.get("completado") else "⏳ Pendiente"
    estado_color = "#107C10"       if empresa.get("completado") else "#D13438"
    _fila(est, "Estado:", estado_text, valor_color=estado_color, bold=True)

    canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    btn_frame = tk.Frame(win, bg="#F9FAFB")
    btn_frame.pack(fill=tk.X, padx=20, pady=15)
    tk.Button(btn_frame, text="Cerrar", command=win.destroy,
              bg="#6B7280", fg="white", font=("Segoe UI", 10, "bold"),
              padx=30, pady=10, relief=tk.FLAT, cursor="hand2").pack()
