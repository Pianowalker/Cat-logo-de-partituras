import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, scrolledtext
from biblioteca import Biblioteca, Bibliorato, Libro


class BibliotecaGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Biblioteca de Partituras")
        self.root.geometry("1000x700")
        
        # Cargar biblioteca
        self.biblio, msg = Biblioteca.cargar_json()
        if msg:
            messagebox.showinfo("Información", msg)
        
        self.biblio._dirty = False
        self.setup_ui()
        self.actualizar_vista()
        
        # Guardar al cerrar
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def setup_ui(self):
        # Frame principal
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        
        # Panel izquierdo - Biblioratos
        left_frame = ttk.LabelFrame(main_frame, text="Biblioratos", padding="10")
        left_frame.grid(row=0, column=0, rowspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 10))
        
        # Lista de biblioratos
        biblioratos_frame = ttk.Frame(left_frame)
        biblioratos_frame.pack(fill=tk.BOTH, expand=True)
        
        scrollbar_biblioratos = ttk.Scrollbar(biblioratos_frame)
        scrollbar_biblioratos.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.biblioratos_listbox = tk.Listbox(biblioratos_frame, yscrollcommand=scrollbar_biblioratos.set)
        self.biblioratos_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.biblioratos_listbox.bind('<<ListboxSelect>>', self.on_bibliorato_selected)
        scrollbar_biblioratos.config(command=self.biblioratos_listbox.yview)
        
        # Botones de biblioratos
        biblioratos_buttons = ttk.Frame(left_frame)
        biblioratos_buttons.pack(fill=tk.X, pady=(10, 0))
        
        ttk.Button(biblioratos_buttons, text="Agregar", command=self.agregar_bibliorato).pack(side=tk.LEFT, padx=2)
        ttk.Button(biblioratos_buttons, text="Renombrar", command=self.renombrar_bibliorato).pack(side=tk.LEFT, padx=2)
        ttk.Button(biblioratos_buttons, text="Eliminar", command=self.eliminar_bibliorato).pack(side=tk.LEFT, padx=2)
        
        # Panel central - Libros
        center_frame = ttk.LabelFrame(main_frame, text="Libros", padding="10")
        center_frame.grid(row=0, column=1, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 10))
        
        # Barra de búsqueda
        search_frame = ttk.Frame(center_frame)
        search_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(search_frame, text="Buscar:").pack(side=tk.LEFT, padx=(0, 5))
        self.search_var = tk.StringVar()
        self.search_var.trace('w', self.on_search_changed)
        search_entry = ttk.Entry(search_frame, textvariable=self.search_var, width=30)
        search_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        # Lista de libros
        libros_frame = ttk.Frame(center_frame)
        libros_frame.pack(fill=tk.BOTH, expand=True)
        
        scrollbar_libros = ttk.Scrollbar(libros_frame)
        scrollbar_libros.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.libros_listbox = tk.Listbox(libros_frame, yscrollcommand=scrollbar_libros.set)
        self.libros_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.libros_listbox.bind('<<ListboxSelect>>', self.on_libro_selected)
        scrollbar_libros.config(command=self.libros_listbox.yview)
        
        # Botones de libros
        libros_buttons = ttk.Frame(center_frame)
        libros_buttons.pack(fill=tk.X, pady=(10, 0))
        
        ttk.Button(libros_buttons, text="Agregar", command=self.agregar_libro).pack(side=tk.LEFT, padx=2)
        ttk.Button(libros_buttons, text="Editar", command=self.editar_libro).pack(side=tk.LEFT, padx=2)
        ttk.Button(libros_buttons, text="Eliminar", command=self.eliminar_libro).pack(side=tk.LEFT, padx=2)
        
        # Panel derecho - Detalles
        right_frame = ttk.LabelFrame(main_frame, text="Detalles", padding="10")
        right_frame.grid(row=0, column=2, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Área de detalles con scroll
        detalles_frame = ttk.Frame(right_frame)
        detalles_frame.pack(fill=tk.BOTH, expand=True)
        
        self.detalles_text = scrolledtext.ScrolledText(detalles_frame, wrap=tk.WORD, width=40, height=30)
        self.detalles_text.pack(fill=tk.BOTH, expand=True)
        self.detalles_text.config(state=tk.DISABLED)
        
        # Barra inferior - Acciones globales
        bottom_frame = ttk.Frame(main_frame)
        bottom_frame.grid(row=1, column=1, columnspan=2, sticky=(tk.W, tk.E), pady=(10, 0))
        
        ttk.Button(bottom_frame, text="Guardar Cambios", command=self.guardar_cambios).pack(side=tk.LEFT, padx=5)
        ttk.Label(bottom_frame, text="", foreground="red").pack(side=tk.LEFT, padx=10)
        self.status_label = ttk.Label(bottom_frame, text="", foreground="red")
        self.status_label.pack(side=tk.LEFT, padx=5)
        
        # Configurar pesos para redimensionamiento
        main_frame.columnconfigure(1, weight=1)
        main_frame.columnconfigure(2, weight=1)
        main_frame.rowconfigure(0, weight=1)
        left_frame.columnconfigure(0, weight=1)
        left_frame.rowconfigure(0, weight=1)
        center_frame.columnconfigure(0, weight=1)
        center_frame.rowconfigure(1, weight=1)
        right_frame.columnconfigure(0, weight=1)
        right_frame.rowconfigure(0, weight=1)
        
        # Variables de estado
        self.bibliorato_actual = None
        self.libro_actual = None
        self.modo_busqueda = False
        self.resultados_busqueda = []
    
    def actualizar_vista(self):
        # Actualizar lista de biblioratos ordenada alfabéticamente
        self.biblioratos_listbox.delete(0, tk.END)
        biblioratos_ordenados = sorted(self.biblio.biblioratos, key=lambda b: b.nombre.lower())
        for bibliorato in biblioratos_ordenados:
            self.biblioratos_listbox.insert(tk.END, bibliorato.nombre)
        
        # Actualizar estado de guardado
        if self.biblio._dirty:
            self.status_label.config(text="⚠ Cambios sin guardar")
        else:
            self.status_label.config(text="")
    
    def on_bibliorato_selected(self, event):
        selection = self.biblioratos_listbox.curselection()
        if not selection:
            return
        
        idx = selection[0]
        # Obtener el bibliorato de la lista ordenada
        biblioratos_ordenados = sorted(self.biblio.biblioratos, key=lambda b: b.nombre.lower())
        self.bibliorato_actual = biblioratos_ordenados[idx]
        self.modo_busqueda = False
        self.actualizar_lista_libros()
        self.limpiar_detalles()
    
    def actualizar_lista_libros(self):
        self.libros_listbox.delete(0, tk.END)
        
        if self.modo_busqueda:
            for i_b, i_l, nombre_b, libro in self.resultados_busqueda:
                self.libros_listbox.insert(tk.END, f"[{nombre_b}] {str(libro)}")
        elif self.bibliorato_actual:
            for libro in self.bibliorato_actual.libros:
                self.libros_listbox.insert(tk.END, str(libro))
    
    def on_libro_selected(self, event):
        selection = self.libros_listbox.curselection()
        if not selection:
            return
        
        idx = selection[0]
        
        if self.modo_busqueda:
            i_b, i_l, nombre_b, libro = self.resultados_busqueda[idx]
            self.libro_actual = libro
            self.mostrar_detalles(libro, nombre_b)
        elif self.bibliorato_actual:
            self.libro_actual = self.bibliorato_actual.libros[idx]
            self.mostrar_detalles(self.libro_actual, self.bibliorato_actual.nombre)
    
    def mostrar_detalles(self, libro, nombre_bibliorato):
        self.detalles_text.config(state=tk.NORMAL)
        self.detalles_text.delete(1.0, tk.END)
        detalles = libro.detalles_str(nombre_bibliorato)
        self.detalles_text.insert(1.0, detalles)
        self.detalles_text.config(state=tk.DISABLED)
    
    def limpiar_detalles(self):
        self.detalles_text.config(state=tk.NORMAL)
        self.detalles_text.delete(1.0, tk.END)
        self.detalles_text.config(state=tk.DISABLED)
    
    def on_search_changed(self, *args):
        query = self.search_var.get().strip()
        if not query:
            self.modo_busqueda = False
            if self.bibliorato_actual:
                self.actualizar_lista_libros()
            else:
                self.libros_listbox.delete(0, tk.END)
            self.limpiar_detalles()
            return
        
        self.resultados_busqueda = self.biblio.buscar_libros(query)
        self.modo_busqueda = True
        self.actualizar_lista_libros()
        self.limpiar_detalles()
    
    def agregar_bibliorato(self):
        nombre = simpledialog.askstring("Agregar Bibliorato", "Nombre del bibliorato:")
        if nombre and nombre.strip():
            nombre = nombre.strip()
            # Verificar duplicados
            if any(b.nombre.lower() == nombre.lower() for b in self.biblio.biblioratos):
                messagebox.showerror("Error", "Ya existe un bibliorato con ese nombre.")
                return
            
            bibliorato = Bibliorato(nombre)
            self.biblio.agregar_bibliorato(bibliorato)
            self.biblio._dirty = True
            self.actualizar_vista()
            messagebox.showinfo("Éxito", f"Bibliorato '{nombre}' agregado correctamente.")
    
    def renombrar_bibliorato(self):
        selection = self.biblioratos_listbox.curselection()
        if not selection:
            messagebox.showwarning("Advertencia", "Seleccione un bibliorato para renombrar.")
            return
        
        idx = selection[0]
        biblioratos_ordenados = sorted(self.biblio.biblioratos, key=lambda b: b.nombre.lower())
        bibliorato = biblioratos_ordenados[idx]
        
        nuevo_nombre = simpledialog.askstring("Renombrar Bibliorato", 
                                            f"Nuevo nombre para '{bibliorato.nombre}':",
                                            initialvalue=bibliorato.nombre)
        if nuevo_nombre and nuevo_nombre.strip():
            nuevo_nombre = nuevo_nombre.strip()
            # Verificar duplicados
            if any(b.nombre.lower() == nuevo_nombre.lower() and b != bibliorato 
                   for b in self.biblio.biblioratos):
                messagebox.showerror("Error", "Ya existe un bibliorato con ese nombre.")
                return
            
            bibliorato.cambiar_nombre(nuevo_nombre)
            self.biblio._dirty = True
            self.actualizar_vista()
            messagebox.showinfo("Éxito", f"Bibliorato renombrado a '{nuevo_nombre}'.")
    
    def eliminar_bibliorato(self):
        selection = self.biblioratos_listbox.curselection()
        if not selection:
            messagebox.showwarning("Advertencia", "Seleccione un bibliorato para eliminar.")
            return
        
        idx = selection[0]
        biblioratos_ordenados = sorted(self.biblio.biblioratos, key=lambda b: b.nombre.lower())
        bibliorato = biblioratos_ordenados[idx]
        
        # Obtener el índice real en la lista original
        indice_real = self.biblio.biblioratos.index(bibliorato) + 1
        
        if messagebox.askyesno("Confirmar", f"¿Eliminar el bibliorato '{bibliorato.nombre}'?"):
            if self.biblio.eliminar_bibliorato(indice_real):
                self.biblio._dirty = True
                self.bibliorato_actual = None
                self.actualizar_vista()
                self.libros_listbox.delete(0, tk.END)
                self.limpiar_detalles()
                messagebox.showinfo("Éxito", "Bibliorato eliminado correctamente.")
    
    def agregar_libro(self):
        if not self.biblio.biblioratos:
            messagebox.showwarning("Advertencia", "Primero debe crear un bibliorato.")
            return
        
        dialog = DialogoLibro(self.root, self.biblio, None)
        self.root.wait_window(dialog.dialog)
        
        if dialog.resultado:
            libro, bibliorato_idx = dialog.resultado
            bibliorato = self.biblio.biblioratos[bibliorato_idx]
            bibliorato.agregar_libro(libro)
            self.biblio._dirty = True
            self.actualizar_vista()
            
            # Seleccionar el bibliorato y mostrar el libro (usar índice de lista ordenada)
            biblioratos_ordenados = sorted(self.biblio.biblioratos, key=lambda b: b.nombre.lower())
            try:
                idx_ordenado = biblioratos_ordenados.index(bibliorato)
                self.biblioratos_listbox.selection_clear(0, tk.END)
                self.biblioratos_listbox.selection_set(idx_ordenado)
                self.biblioratos_listbox.see(idx_ordenado)
            except ValueError:
                pass
            self.on_bibliorato_selected(None)
            
            # Seleccionar el libro recién agregado
            self.libros_listbox.selection_clear(0, tk.END)
            self.libros_listbox.selection_set(tk.END)
            self.on_libro_selected(None)
            
            messagebox.showinfo("Éxito", "Libro agregado correctamente.")
    
    def editar_libro(self):
        selection = self.libros_listbox.curselection()
        if not selection:
            messagebox.showwarning("Advertencia", "Seleccione un libro para editar.")
            return
        
        idx = selection[0]
        
        if self.modo_busqueda:
            i_b, i_l, nombre_b, libro = self.resultados_busqueda[idx]
            bibliorato = self.biblio.biblioratos[i_b - 1]
            bibliorato_idx = i_b - 1
            libro_idx = i_l - 1
        elif self.bibliorato_actual:
            libro = self.bibliorato_actual.libros[idx]
            bibliorato = self.bibliorato_actual
            bibliorato_idx = self.biblio.biblioratos.index(bibliorato)
            libro_idx = idx
        else:
            return
        
        dialog = DialogoLibro(self.root, self.biblio, libro, bibliorato_idx)
        self.root.wait_window(dialog.dialog)
        
        if dialog.resultado:
            libro_editado, nuevo_bibliorato_idx = dialog.resultado
            
            # Si cambió de bibliorato
            if nuevo_bibliorato_idx != bibliorato_idx:
                bibliorato.libros.remove(libro)
                self.biblio.biblioratos[nuevo_bibliorato_idx].agregar_libro(libro_editado)
            else:
                # Actualizar el libro en su lugar
                bibliorato.libros[libro_idx] = libro_editado
            
            self.biblio._dirty = True
            self.actualizar_vista()
            
            # Actualizar selección (usar índice de lista ordenada)
            if nuevo_bibliorato_idx != bibliorato_idx:
                biblioratos_ordenados = sorted(self.biblio.biblioratos, key=lambda b: b.nombre.lower())
                try:
                    idx_ordenado = biblioratos_ordenados.index(self.biblio.biblioratos[nuevo_bibliorato_idx])
                    self.biblioratos_listbox.selection_clear(0, tk.END)
                    self.biblioratos_listbox.selection_set(idx_ordenado)
                    self.biblioratos_listbox.see(idx_ordenado)
                    self.on_bibliorato_selected(None)
                except ValueError:
                    pass
            
            self.actualizar_lista_libros()
            self.mostrar_detalles(libro_editado, self.biblio.biblioratos[nuevo_bibliorato_idx].nombre)
            
            messagebox.showinfo("Éxito", "Libro actualizado correctamente.")
    
    def eliminar_libro(self):
        selection = self.libros_listbox.curselection()
        if not selection:
            messagebox.showwarning("Advertencia", "Seleccione un libro para eliminar.")
            return
        
        idx = selection[0]
        
        if self.modo_busqueda:
            i_b, i_l, nombre_b, libro = self.resultados_busqueda[idx]
            bibliorato = self.biblio.biblioratos[i_b - 1]
            titulo = libro.titulo
        elif self.bibliorato_actual:
            libro = self.bibliorato_actual.libros[idx]
            bibliorato = self.bibliorato_actual
            titulo = libro.titulo
        else:
            return
        
        if messagebox.askyesno("Confirmar", f"¿Eliminar el libro '{titulo}'?"):
            if self.modo_busqueda:
                bibliorato.eliminar_libro_por_indice(i_l)
            else:
                bibliorato.eliminar_libro_por_indice(idx + 1)
            
            self.biblio._dirty = True
            self.actualizar_vista()
            self.actualizar_lista_libros()
            self.limpiar_detalles()
            messagebox.showinfo("Éxito", "Libro eliminado correctamente.")
    
    def guardar_cambios(self):
        try:
            self.biblio.guardar_json()
            self.biblio._dirty = False
            self.actualizar_vista()
            messagebox.showinfo("Éxito", "Cambios guardados correctamente.")
        except Exception as e:
            messagebox.showerror("Error", f"Error al guardar: {e}")
    
    def on_closing(self):
        if self.biblio._dirty:
            if messagebox.askyesno("Cambios sin guardar", 
                                  "Hay cambios sin guardar. ¿Desea guardarlos antes de salir?"):
                try:
                    self.biblio.guardar_json()
                except Exception as e:
                    messagebox.showerror("Error", f"Error al guardar: {e}")
                    return
        
        self.root.destroy()


class DialogoLibro:
    def __init__(self, parent, biblio, libro=None, bibliorato_idx=0):
        self.biblio = biblio
        self.libro = libro
        self.resultado = None
        
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Agregar Libro" if libro is None else "Editar Libro")
        self.dialog.geometry("500x600")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # Frame principal con scroll
        main_frame = ttk.Frame(self.dialog, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Título
        ttk.Label(main_frame, text="Título:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.titulo_var = tk.StringVar(value=libro.titulo if libro else "")
        ttk.Entry(main_frame, textvariable=self.titulo_var, width=50).grid(row=0, column=1, sticky=(tk.W, tk.E), pady=5)
        
        # Tipo
        ttk.Label(main_frame, text="Tipo:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.tipo_var = tk.StringVar(value=libro.tipo if libro else "partitura")
        tipo_combo = ttk.Combobox(main_frame, textvariable=self.tipo_var, 
                                 values=sorted(Libro.TIPOS_VALIDOS), state="readonly", width=47)
        tipo_combo.grid(row=1, column=1, sticky=(tk.W, tk.E), pady=5)
        
        # Autor
        ttk.Label(main_frame, text="Autor:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.autor_var = tk.StringVar(value=libro.autor if libro and libro.autor else "")
        ttk.Entry(main_frame, textvariable=self.autor_var, width=50).grid(row=2, column=1, sticky=(tk.W, tk.E), pady=5)
        
        # Instrumentos
        ttk.Label(main_frame, text="Instrumentos:").grid(row=3, column=0, sticky=tk.W, pady=5)
        ttk.Label(main_frame, text="(separados por coma)", font=("TkDefaultFont", 8)).grid(row=3, column=1, sticky=tk.W)
        instrumentos_text = ", ".join(libro.instrumentos) if libro and libro.instrumentos else ""
        self.instrumentos_var = tk.StringVar(value=instrumentos_text)
        ttk.Entry(main_frame, textvariable=self.instrumentos_var, width=50).grid(row=4, column=1, sticky=(tk.W, tk.E), pady=5)
        
        # Descripción
        ttk.Label(main_frame, text="Descripción:").grid(row=5, column=0, sticky=tk.W, pady=5)
        self.descripcion_text = scrolledtext.ScrolledText(main_frame, width=50, height=5, wrap=tk.WORD)
        self.descripcion_text.grid(row=5, column=1, sticky=(tk.W, tk.E), pady=5)
        if libro and libro.descripcion:
            self.descripcion_text.insert(1.0, libro.descripcion)
        
        # Piezas
        ttk.Label(main_frame, text="Piezas:").grid(row=6, column=0, sticky=tk.W, pady=5)
        ttk.Label(main_frame, text="(una por línea)", font=("TkDefaultFont", 8)).grid(row=6, column=1, sticky=tk.W)
        self.piezas_text = scrolledtext.ScrolledText(main_frame, width=50, height=8, wrap=tk.WORD)
        self.piezas_text.grid(row=7, column=1, sticky=(tk.W, tk.E), pady=5)
        if libro and libro.piezas:
            self.piezas_text.insert(1.0, "\n".join(libro.piezas))
        
        # Bibliorato
        ttk.Label(main_frame, text="Bibliorato:").grid(row=8, column=0, sticky=tk.W, pady=5)
        # Ordenar biblioratos alfabéticamente
        biblioratos_ordenados = sorted(self.biblio.biblioratos, key=lambda b: b.nombre.lower())
        biblioratos_nombres = [b.nombre for b in biblioratos_ordenados]
        self.bibliorato_var = tk.StringVar()
        bibliorato_combo = ttk.Combobox(main_frame, textvariable=self.bibliorato_var,
                                      values=biblioratos_nombres, state="readonly", width=47)
        bibliorato_combo.grid(row=8, column=1, sticky=(tk.W, tk.E), pady=5)
        
        if libro:
            # Encontrar el bibliorato actual del libro en la lista ordenada
            for i, b in enumerate(biblioratos_ordenados):
                if libro in b.libros:
                    bibliorato_combo.current(i)
                    break
        else:
            # Encontrar el índice en la lista ordenada
            if bibliorato_idx < len(self.biblio.biblioratos):
                bibliorato_original = self.biblio.biblioratos[bibliorato_idx]
                try:
                    idx_ordenado = biblioratos_ordenados.index(bibliorato_original)
                    bibliorato_combo.current(idx_ordenado)
                except ValueError:
                    bibliorato_combo.current(0)
            else:
                bibliorato_combo.current(0)
        
        # Botones
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=9, column=0, columnspan=2, pady=20)
        
        ttk.Button(button_frame, text="Guardar", command=self.guardar).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Cancelar", command=self.cancelar).pack(side=tk.LEFT, padx=5)
        
        # Configurar pesos
        main_frame.columnconfigure(1, weight=1)
        self.dialog.columnconfigure(0, weight=1)
        self.dialog.rowconfigure(0, weight=1)
    
    def guardar(self):
        # Validar título
        titulo = self.titulo_var.get().strip()
        if not titulo:
            messagebox.showerror("Error", "El título no puede estar vacío.")
            return
        
        # Validar tipo
        tipo = self.tipo_var.get()
        if tipo not in Libro.TIPOS_VALIDOS:
            messagebox.showerror("Error", f"Tipo inválido. Válidos: {sorted(Libro.TIPOS_VALIDOS)}")
            return
        
        # Validar bibliorato
        bibliorato_nombre = self.bibliorato_var.get()
        if not bibliorato_nombre:
            messagebox.showerror("Error", "Debe seleccionar un bibliorato.")
            return
        
        bibliorato_idx = None
        for i, b in enumerate(self.biblio.biblioratos):
            if b.nombre == bibliorato_nombre:
                bibliorato_idx = i
                break
        
        if bibliorato_idx is None:
            messagebox.showerror("Error", "Bibliorato no encontrado.")
            return
        
        # Procesar instrumentos
        instrumentos_text = self.instrumentos_var.get().strip()
        instrumentos = [s.strip() for s in instrumentos_text.split(",") if s.strip()] if instrumentos_text else None
        
        # Procesar descripción
        descripcion = self.descripcion_text.get(1.0, tk.END).strip() or None
        
        # Procesar piezas
        piezas_text = self.piezas_text.get(1.0, tk.END).strip()
        piezas = [p.strip() for p in piezas_text.split("\n") if p.strip()] if piezas_text else []
        
        # Procesar autor
        autor = self.autor_var.get().strip() or None
        
        # Crear libro
        libro = Libro(
            tipo=tipo,
            titulo=titulo,
            autor=autor,
            instrumentos=instrumentos,
            descripcion=descripcion,
            piezas=piezas
        )
        
        self.resultado = (libro, bibliorato_idx)
        self.dialog.destroy()
    
    def cancelar(self):
        self.dialog.destroy()


def main():
    root = tk.Tk()
    app = BibliotecaGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()

