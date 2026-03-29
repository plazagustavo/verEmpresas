"""
Clase principal de la UI.
Solo gestiona la interfaz gráfica y delega
toda la persistencia al repositorio inyectado.
"""

import copy
import os
import tkinter as tk
from datetime import datetime
from tkinter import filedialog, messagebox, ttk
from typing import List

from core.excel_parser import parse_excel_file
from core.exportar_pdf import exportar_empresas_pdf
from core.models import Config, Empresa
from data.repositorio import RepositorioBase
from ui.dialogs import (
    dialogo_actualizar_fecha,
    dialogo_columnas,
    dialogo_mes_fecha,
    dialogo_vista_previa,
)


class EmpresaManager:
    def __init__(self, root: tk.Tk, repositorio: RepositorioBase):
        self.root = root
        self.repo = repositorio
        self.root.title("Sistema de Gestión de Empresas")
        self.root.state("zoomed")
        self.root.minsize(1000, 600)
        self._centrar_ventana()

        # Estado en memoria
        self.empresas: List[Empresa] = []
        self.empresas_filtradas: List[tuple] = []   # [(original_idx, Empresa), ...]
        self.filtro_activo = False
        self.historial: List[List[Empresa]] = []
        self.max_historial = 20

        # Cargar datos y config desde el repositorio
        self.config: Config = self.repo.cargar_config()
        self.empresas = self.repo.cargar_empresas()

        self._crear_interfaz()

    # ─────────────────────────────────────────────────────────────────────────
    # Helpers UI
    # ─────────────────────────────────────────────────────────────────────────

    def _centrar_ventana(self):
        self.root.update_idletasks()
        w, h = 1200, 750
        x = (self.root.winfo_screenwidth()  // 2) - (w // 2)
        y = (self.root.winfo_screenheight() // 2) - (h // 2)
        self.root.geometry(f"{w}x{h}+{x}+{y}")

    @staticmethod
    def _darken(hex_color: str) -> str:
        hex_color = hex_color.lstrip("#")
        rgb = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
        d = tuple(max(0, int(c * 0.8)) for c in rgb)
        return f"#{d[0]:02x}{d[1]:02x}{d[2]:02x}"

    # ─────────────────────────────────────────────────────────────────────────
    # Construcción de la interfaz
    # ─────────────────────────────────────────────────────────────────────────

    def _crear_interfaz(self):
        C = {
            "primario":    "#0078D4",
            "secundario":  "#005A9E",
            "fondo":       "#F3F4F6",
            "exito":       "#107C10",
            "peligro":     "#D13438",
            "advertencia": "#FF8C00",
        }

        # ── Toolbar ──────────────────────────────────────────────────────────
        frame_toolbar = tk.Frame(self.root, bg=C["primario"])
        frame_toolbar.pack(fill=tk.X, side=tk.TOP)

        canvas_tb = tk.Canvas(frame_toolbar, bg=C["primario"], height=70, highlightthickness=0)
        canvas_tb.pack(fill=tk.X, expand=True)
        frame_btns = tk.Frame(canvas_tb, bg=C["primario"])
        canvas_tb.create_window((0, 0), window=frame_btns, anchor="nw")

        buttons = [
            ("Cargar Archivos",  self.cargar_excel,                    C["exito"]),
            ("Configurar Mes",   self.configurar_mes_fecha,             C["advertencia"]),
            ("Actualizar Fecha", self.actualizar_fecha_seleccionadas,   "#6B69D6"),
            ("Eliminar",         self.eliminar_seleccionadas,           C["peligro"]),
            ("Exportar PDF",     self.exportar_pdf,                     "#D97706"),
            ("Deshacer",         self.deshacer,                         "#6B7280"),
            ("Guardar",          self.guardar_datos,                    C["exito"]),
            ("Vista Previa",     self.mostrar_vista_previa,             "#059669"),
        ]

        for i, (text, cmd, bg) in enumerate(buttons):
            btn = tk.Button(frame_btns, text=text, command=cmd,
                            bg=bg, fg="white", font=("Segoe UI", 9, "bold"),
                            padx=20, pady=10, relief=tk.FLAT, cursor="hand2",
                            borderwidth=0,
                            activebackground=self._darken(bg), activeforeground="white")
            btn.grid(row=0, column=i, padx=4, pady=10, sticky="ew")
            frame_btns.grid_columnconfigure(i, weight=1, minsize=100)

        frame_btns.bind("<Configure>",
                        lambda e: canvas_tb.configure(scrollregion=canvas_tb.bbox("all")))
        ttk.Separator(frame_toolbar, orient=tk.HORIZONTAL).pack(side=tk.BOTTOM, fill=tk.X)

        # ── Info bar ─────────────────────────────────────────────────────────
        frame_info = tk.Frame(self.root, bg=C["fondo"])
        frame_info.pack(fill=tk.X)
        ic = tk.Frame(frame_info, bg=C["fondo"])
        ic.pack(fill=tk.X, padx=20, pady=10)

        def _card(parent, texto, side, fg="#374151"):
            f = tk.Frame(parent, bg="white", relief=tk.SOLID, bd=1)
            f.pack(side=side, padx=5)
            lbl = tk.Label(f, text=texto, font=("Segoe UI", 9),
                           bg="white", fg=fg, padx=12, pady=6)
            lbl.pack()
            return lbl

        il = tk.Frame(ic, bg=C["fondo"])
        il.pack(side=tk.LEFT)
        self.lbl_mes   = _card(il, "Mes: No configurado",          tk.LEFT)
        self.lbl_fecha = _card(il, "Vencimiento: No configurado",   tk.LEFT)

        ir = tk.Frame(ic, bg=C["fondo"])
        ir.pack(side=tk.RIGHT)
        self.lbl_seleccionadas = _card(ir, "Seleccionadas: 0", tk.RIGHT, fg="#0078D4")
        self.lbl_total         = _card(ir, "Total: 0 empresas", tk.RIGHT)

        # ── Buscador ─────────────────────────────────────────────────────────
        frame_bus = tk.Frame(self.root, bg=C["fondo"])
        frame_bus.pack(fill=tk.X)
        bus_wrap = tk.Frame(frame_bus, bg=C["fondo"])
        bus_wrap.pack(pady=10)
        bus_cont = tk.Frame(bus_wrap, bg="white", relief=tk.SOLID, bd=1)
        bus_cont.pack()

        tk.Label(bus_cont, text="🔍", font=("Segoe UI", 12),
                 bg="white", fg="#6B7280").pack(side=tk.LEFT, padx=(10, 5))

        self.entry_busqueda = tk.Entry(bus_cont, font=("Segoe UI", 10),
                                       relief=tk.FLAT, bg="white", fg="#374151",
                                       insertbackground=C["primario"], width=50)
        self.entry_busqueda.pack(side=tk.LEFT, padx=5, pady=8)
        self.entry_busqueda.insert(0, "Buscar empresa...")
        self.entry_busqueda.bind("<FocusIn>",
            lambda e: self.entry_busqueda.delete(0, tk.END)
            if self.entry_busqueda.get() == "Buscar empresa..." else None)
        self.entry_busqueda.bind("<KeyRelease>", self._filtrar_empresas)

        tk.Button(bus_cont, text="✕", command=self._limpiar_busqueda,
                  bg="white", fg="#6B7280", font=("Segoe UI", 10, "bold"),
                  padx=8, pady=2, relief=tk.FLAT, cursor="hand2",
                  borderwidth=0).pack(side=tk.LEFT, padx=(0, 10))

        self.lbl_resultados = tk.Label(bus_cont, text="",
                                       font=("Segoe UI", 8, "italic"),
                                       bg="white", fg="#9CA3AF")
        self.lbl_resultados.pack(side=tk.LEFT, padx=10)

        # ── Tabla principal ───────────────────────────────────────────────────
        frame_central = tk.Frame(self.root, bg=C["fondo"])
        frame_central.pack(fill=tk.BOTH, expand=True, padx=20, pady=(5, 10))

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview",
                        background="white", foreground="#1F2937",
                        rowheight=30, fieldbackground="white",
                        font=("Segoe UI", 9), borderwidth=1, relief=tk.SOLID)
        style.configure("Treeview.Heading",
                        font=("Segoe UI", 10, "bold"), background="#F9FAFB",
                        foreground="#374151", relief=tk.FLAT, borderwidth=1)
        style.map("Treeview",
                  background=[("selected", "#0078D4")],
                  foreground=[("selected", "white")])
        style.map("Treeview.Heading", background=[("active", "#E5E7EB")])

        scroll_y = tk.Scrollbar(frame_central, orient=tk.VERTICAL)
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        scroll_x = tk.Scrollbar(frame_central, orient=tk.HORIZONTAL)
        scroll_x.pack(side=tk.BOTTOM, fill=tk.X)

        cols = ("check", "empresa", "localidad", "mes", "vencimiento", "dias_restantes", "estado")
        self.tree = ttk.Treeview(frame_central, columns=cols, show="headings",
                                  yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set,
                                  selectmode="extended")

        self.tree.heading("check",          text="Estado")
        self.tree.heading("empresa",        text="Empresa",        command=lambda: self._ordenar_por("empresa"))
        self.tree.heading("localidad",      text="Localidad",      command=lambda: self._ordenar_por("localidad"))
        self.tree.heading("mes",            text="Mes Asignado")
        self.tree.heading("vencimiento",    text="Fecha Vencimiento")
        self.tree.heading("dias_restantes", text="Días Restantes",  command=lambda: self._ordenar_por("dias"))
        self.tree.heading("estado",         text="Estado",          command=lambda: self._ordenar_por("estado"))

        self.tree.column("check",          width=80,  anchor="center", stretch=False)
        self.tree.column("empresa",        width=300, anchor="w")
        self.tree.column("localidad",      width=180, anchor="w")
        self.tree.column("mes",            width=120, anchor="center")
        self.tree.column("vencimiento",    width=140, anchor="center")
        self.tree.column("dias_restantes", width=120, anchor="center")
        self.tree.column("estado",         width=130, anchor="center")

        self.tree.tag_configure("verde",     background="#D1FAE5", foreground="#065F46")
        self.tree.tag_configure("amarillo",  background="#FEF3C7", foreground="#92400E")
        self.tree.tag_configure("rojo",      background="#FEE2E2", foreground="#991B1B")
        self.tree.tag_configure("completado",background="#E5E7EB", foreground="#6B7280")

        self.tree.pack(fill=tk.BOTH, expand=True)
        scroll_y.config(command=self.tree.yview)
        scroll_x.config(command=self.tree.xview)

        self.tree.bind("<Double-1>",         self._toggle_completado)
        self.tree.bind("<<TreeviewSelect>>", self._actualizar_contador_seleccion)
        self.root.bind("<Control-z>",        lambda e: self.deshacer())
        self.root.bind("<Control-Z>",        lambda e: self.deshacer())
        self.tree.bind("<Delete>",           lambda e: self.eliminar_seleccionadas())

        # ── Footer ────────────────────────────────────────────────────────────
        frame_footer = tk.Frame(self.root, bg=C["fondo"])
        frame_footer.pack(fill=tk.X, side=tk.BOTTOM)

        leyenda = tk.Frame(frame_footer, bg="white", relief=tk.SOLID, bd=1)
        leyenda.pack(side=tk.LEFT, padx=20, pady=10)
        tk.Label(leyenda, text="Leyenda:", font=("Segoe UI", 9, "bold"),
                 bg="white", fg="#374151").grid(row=0, column=0, padx=(10, 8), pady=8)
        for col, (txt, bg, fg) in enumerate([
            ("  Más de 60 días  ", "#D1FAE5", "#065F46"),
            ("  30-60 días  ",     "#FEF3C7", "#92400E"),
            ("  Menos de 30  ",    "#FEE2E2", "#991B1B"),
            ("  Completado  ",     "#E5E7EB", "#6B7280"),
        ], start=1):
            tk.Label(leyenda, text=txt, bg=bg, fg=fg,
                     font=("Segoe UI", 8, "bold"), padx=8, pady=4,
                     relief=tk.SOLID, bd=1).grid(row=0, column=col, padx=3)

        tk.Frame(frame_footer, bg="white", relief=tk.SOLID, bd=1).pack(side=tk.RIGHT, padx=20, pady=10)
        tk.Label(frame_footer,
                 text="Doble clic: marcar | Click columnas: ordenar | Supr: eliminar | Ctrl+Z: deshacer",
                 font=("Segoe UI", 8), bg="white", fg="#6B7280",
                 padx=10, pady=8).pack(side=tk.RIGHT, padx=20, pady=10)

        # ── Menú ─────────────────────────────────────────────────────────────
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)

        m_arch = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Archivo", menu=m_arch)
        m_arch.add_command(label="Cargar Archivos Excel",      command=self.cargar_excel)
        m_arch.add_command(label="Exportar Seleccionadas PDF", command=self.exportar_pdf)
        m_arch.add_command(label="Guardar Cambios",            command=self.guardar_datos)
        m_arch.add_separator()
        m_arch.add_command(label="Salir", command=self.root.quit)

        m_ed = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Edición", menu=m_ed)
        m_ed.add_command(label="Deshacer (Ctrl+Z)",                 command=self.deshacer)
        m_ed.add_command(label="Eliminar Seleccionadas (Supr)",     command=self.eliminar_seleccionadas)
        m_ed.add_separator()
        m_ed.add_command(label="Actualizar Fecha de Seleccionadas", command=self.actualizar_fecha_seleccionadas)
        m_ed.add_separator()
        m_ed.add_command(label="Vista Previa",                      command=self.mostrar_vista_previa)
        m_ed.add_separator()
        m_ed.add_command(label="Limpiar Todo",                      command=self.limpiar_todo)

        m_cfg = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Configuración", menu=m_cfg)
        m_cfg.add_command(label="Mes y Fecha de Vencimiento", command=self.configurar_mes_fecha)
        m_cfg.add_command(label="Columnas de Excel",          command=self.cambiar_columnas)

        if self.empresas:
            self._actualizar_vista()

    # ─────────────────────────────────────────────────────────────────────────
    # Acciones de datos
    # ─────────────────────────────────────────────────────────────────────────

    def cargar_excel(self):
        archivos = filedialog.askopenfilenames(
            title="Seleccionar archivos Excel",
            filetypes=[("Archivos Excel", "*.xlsx *.xls"), ("Todos los archivos", "*.*")],
        )
        if not archivos:
            return

        total_cargadas = 0
        resumen_lineas = []
        empresas_existentes = {e.empresa.lower().strip() for e in self.empresas}

        for archivo in archivos:
            nombre = os.path.basename(archivo)
            try:
                nuevas, resumen = parse_excel_file(
                    filepath=archivo,
                    col_empresa=self.config.col_empresa,
                    col_localidad=self.config.col_localidad,
                    fila_inicio=self.config.fila_inicio,
                    empresas_existentes=empresas_existentes,
                    evitar_duplicados=self.config.evitar_duplicados,
                )
                for d in nuevas:
                    self.empresas.append(Empresa.from_dict(d))
                    empresas_existentes.add(d["empresa"].lower())

                total_cargadas += len(nuevas)
                resumen_lineas.append(f"{nombre}: {resumen}")
            except Exception as e:
                resumen_lineas.append(f"{nombre}: Error - {str(e)}")

        if total_cargadas > 0:
            self._guardar_historial()

        self._actualizar_vista()
        messagebox.showinfo("Carga Completa",
                            f"Total: {total_cargadas} empresas cargadas\n\n" +
                            "\n".join(resumen_lineas))

        if total_cargadas > 0:
            # Verificar si alguna de las nuevas empresas no tiene mes configurado
            nuevas_sin_mes = any(not e.mes for e in self.empresas[-total_cargadas:])
            if nuevas_sin_mes:
                self.root.after(500, self.configurar_mes_fecha)

    def guardar_datos(self):
        try:
            self.repo.guardar_empresas(self.empresas)
            messagebox.showinfo("Éxito", "Datos guardados correctamente")
        except Exception as e:
            messagebox.showerror("Error", f"Error al guardar:\n{str(e)}")

    def exportar_pdf(self):
        seleccionadas = self.tree.selection()
        if not seleccionadas:
            messagebox.showwarning("Exportar PDF", "Seleccione al menos una empresa")
            return

        empresas_exp = [self.empresas[int(iid)].to_dict() for iid in seleccionadas
                        if 0 <= int(iid) < len(self.empresas)]

        ruta = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf")],
            initialfile=f"empresas_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
        )
        if not ruta:
            return

        try:
            exportar_empresas_pdf(empresas_exp, ruta)
            messagebox.showinfo("Éxito", f"PDF generado:\n{ruta}")
        except Exception as e:
            messagebox.showerror("Error", f"Error al generar PDF:\n{str(e)}")

    # ─────────────────────────────────────────────────────────────────────────
    # Acciones sobre empresas
    # ─────────────────────────────────────────────────────────────────────────

    def configurar_mes_fecha(self):
        mes_actual = self.empresas[0].mes if self.empresas else None

        def on_aplicar(mes: str, fecha_str: str):
            count = 0
            for emp in self.empresas:
                if not emp.mes or not emp.fecha_vencimiento:
                    emp.mes = mes
                    emp.fecha_vencimiento = fecha_str
                    count += 1
            self._actualizar_vista()
            messagebox.showinfo("Éxito", f"Aplicado a {count} empresas")

        dialogo_mes_fecha(self.root, mes_actual, on_aplicar)

    def actualizar_fecha_seleccionadas(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Actualizar Fecha", "Seleccione empresas para actualizar")
            return

        def on_aplicar(mes: str, fecha_str: str):
            self._guardar_historial()
            count = 0
            for iid in sel:
                idx = int(iid)
                if 0 <= idx < len(self.empresas):
                    self.empresas[idx].mes = mes
                    self.empresas[idx].fecha_vencimiento = fecha_str
                    count += 1
            self._actualizar_vista()
            messagebox.showinfo("Éxito", f"Fecha actualizada en {count} empresa(s)")

        dialogo_actualizar_fecha(self.root, len(sel), on_aplicar)

    def eliminar_seleccionadas(self):
            sel = self.tree.selection()
            if not sel:
                messagebox.showwarning("Eliminar", "Seleccione empresas para eliminar")
                return
            
            if not messagebox.askyesno("Confirmar", f"¿Eliminar {len(sel)} empresa(s)?"):
                return

            self._guardar_historial()
            
            # 1. Identificar qué empresas borrar antes de alterar la lista
            indices_a_borrar = sorted([int(i) for i in sel], reverse=True)
            
            for idx in indices_a_borrar:
                if 0 <= idx < len(self.empresas):
                    empresa_a_eliminar = self.empresas[idx]
                    
                    # 🔥 CLAVE: Avisar al repositorio que borre de Supabase
                    try:
                        self.repo.eliminar_empresa(empresa_a_eliminar)
                        # 2. Si el borrado en la base fue exitoso (o no tiró error), borramos de memoria
                        del self.empresas[idx]
                    except Exception as e:
                        messagebox.showerror("Error", f"No se pudo eliminar de la base de datos: {e}")
                        break # Frenamos para evitar inconsistencias

            # 3. Limpiar y refrescar la UI
            if self.filtro_activo:
                self._limpiar_busqueda()
            self._actualizar_vista()

    def limpiar_todo(self):
        if not messagebox.askyesno("Confirmar", "¿Eliminar todas las empresas?"):
            return
        self._guardar_historial()
        self.empresas = []
        self._limpiar_busqueda()
        self._actualizar_vista()

    def deshacer(self):
        if not self.historial:
            messagebox.showinfo("Deshacer", "No hay acciones para deshacer")
            return
        self.empresas = self.historial.pop()
        self._actualizar_vista()

    def cambiar_columnas(self):
        def on_guardar(nuevo_config: dict):
            self.config.col_empresa       = nuevo_config["col_empresa"]
            self.config.col_localidad     = nuevo_config["col_localidad"]
            self.config.fila_inicio       = nuevo_config["fila_inicio"]
            self.config.evitar_duplicados = nuevo_config["evitar_duplicados"]
            self.repo.guardar_config(self.config)
            messagebox.showinfo("Éxito", "Configuración guardada")

        dialogo_columnas(self.root, self.config.to_dict(), on_guardar)

    def mostrar_vista_previa(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Vista Previa", "Seleccione una empresa")
            return
        if len(sel) > 1:
            messagebox.showwarning("Vista Previa", "Seleccione solo una empresa")
            return
        idx = int(sel[0])
        if idx < len(self.empresas):
            dialogo_vista_previa(self.root, self.empresas[idx].to_dict())

    # ─────────────────────────────────────────────────────────────────────────
    # Helpers internos de UI
    # ─────────────────────────────────────────────────────────────────────────

    def _guardar_historial(self):
        self.historial.append(copy.deepcopy(self.empresas))
        if len(self.historial) > self.max_historial:
            self.historial.pop(0)

    def _filtrar_empresas(self, event=None):
        texto = self.entry_busqueda.get().strip().lower()
        if not texto or texto == "buscar empresa...":
            self._limpiar_busqueda()
            return

        self.empresas_filtradas = [
            (i, emp) for i, emp in enumerate(self.empresas)
            if texto in emp.empresa.lower()
        ]
        self.filtro_activo = True
        self._actualizar_vista()

        if self.empresas_filtradas:
            self.lbl_resultados.config(text=f"{len(self.empresas_filtradas)} resultados", fg="#059669")
        else:
            self.lbl_resultados.config(text="Sin resultados", fg="#DC2626")

    def _limpiar_busqueda(self):
        self.entry_busqueda.delete(0, tk.END)
        self.entry_busqueda.insert(0, "Buscar empresa...")
        self.filtro_activo = False
        self.empresas_filtradas = []
        self.lbl_resultados.config(text="")
        self._actualizar_vista()

    def _actualizar_contador_seleccion(self, event=None):
        self.lbl_seleccionadas.config(text=f"Seleccionadas: {len(self.tree.selection())}")

    def _toggle_completado(self, event):
        sel = self.tree.selection()
        if sel:
            self._guardar_historial()
            idx = int(sel[0])
            self.empresas[idx].completado = not self.empresas[idx].completado
            self._actualizar_vista()

    def _ordenar_por(self, criterio: str):
        if not self.empresas:
            return

        if criterio == "empresa":
            self.empresas.sort(key=lambda x: x.empresa.lower())
        elif criterio == "localidad":
            self.empresas.sort(key=lambda x: x.localidad.lower())
        elif criterio == "dias":
            def get_dias(emp):
                if emp.fecha_vencimiento:
                    try:
                        return (datetime.strptime(emp.fecha_vencimiento, "%d/%m/%Y") - datetime.now()).days
                    except Exception:
                        return 999999
                return 999999
            self.empresas.sort(key=get_dias)
        elif criterio == "estado":
            def get_prio(emp):
                if emp.completado:
                    return 4
                if emp.fecha_vencimiento:
                    try:
                        dias = (datetime.strptime(emp.fecha_vencimiento, "%d/%m/%Y") - datetime.now()).days
                        if dias < 0:   return 0
                        if dias < 30:  return 1
                        if dias <= 60: return 2
                        return 3
                    except Exception:
                        return 5
                return 5
            self.empresas.sort(key=get_prio)

        self._actualizar_vista()

    def _actualizar_vista(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        mostrar = (
            self.empresas_filtradas if self.filtro_activo
            else [(i, emp) for i, emp in enumerate(self.empresas)]
        )

        if not mostrar:
            self.lbl_total.config(text="Total: 0 empresas")
            self.lbl_seleccionadas.config(text="Seleccionadas: 0")
            return

        if self.filtro_activo:
            self.lbl_total.config(text=f"Mostrando: {len(mostrar)} de {len(self.empresas)}")
        else:
            self.lbl_total.config(text=f"Total: {len(self.empresas)} empresas")

        if self.empresas and self.empresas[0].mes:
            self.lbl_mes.config(text=f"Mes: {self.empresas[0].mes}")
        if self.empresas and self.empresas[0].fecha_vencimiento:
            self.lbl_fecha.config(text=f"Vencimiento: {self.empresas[0].fecha_vencimiento}")

        for orig_idx, empresa in mostrar:
            check = "Completado" if empresa.completado else "Pendiente"
            dias_restantes = ""
            tag = ""
            estado = "Pendiente"

            if empresa.fecha_vencimiento:
                try:
                    fecha_lim = datetime.strptime(empresa.fecha_vencimiento, "%d/%m/%Y")
                    dias = (fecha_lim - datetime.now()).days
                    dias_restantes = "VENCIDA" if dias < 0 else str(dias)

                    if empresa.completado:
                        tag, estado = "completado", "Completado"
                    elif dias < 0:
                        tag, estado = "rojo", "VENCIDA"
                    elif dias > 60:
                        tag, estado = "verde", "A tiempo"
                    elif 30 <= dias <= 60:
                        tag, estado = "amarillo", "Alerta"
                    else:
                        tag, estado = "rojo", "Urgente"
                except Exception:
                    pass

            self.tree.insert("", "end", iid=str(orig_idx), values=(
                check, empresa.empresa, empresa.localidad,
                empresa.mes, empresa.fecha_vencimiento,
                dias_restantes, estado,
            ), tags=(tag,))
