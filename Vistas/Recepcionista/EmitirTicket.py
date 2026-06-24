import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import tkinter as tk
from tkinter import ttk, messagebox
from ConexionBD.conexion import get_db_connection
from datetime import datetime
from reportlab.pdfgen import canvas
import os


def generar_ticket_pdf(id_venta, items, total_venta):
    """
    Genera un ticket con múltiples líneas de productos/servicios.
    items: lista de diccionarios con {'nombre': str, 'cantidad': int, 'precio': float}
    """
    nombre_archivo = f"ticket_{id_venta}.pdf"
    c = canvas.Canvas(nombre_archivo, pagesize=(350, 600))
    width, height = (350, 600)

    # --- ENCABEZADO ---
    c.setFont("Helvetica-Bold", 14)
    c.drawCentredString(width / 2, height - 30, "FARMACIA DE LA CLÍNICA")

    c.setFont("Helvetica", 10)
    c.drawCentredString(width / 2, height - 45, f"Ticket de Venta No: {id_venta}")
    c.drawCentredString(width / 2, height - 60, f"Fecha: {datetime.now().strftime('%d/%m/%Y %H:%M')}")

    c.line(20, height - 75, 330, height - 75)

    # --- ENCABEZADOS DE COLUMNA ---
    y = height - 95
    c.setFont("Helvetica-Bold", 9)
    c.drawString(20, y, "Cant.")
    c.drawString(55, y, "Descripción")
    c.drawString(190, y, "P. Unit")
    c.drawRightString(330, y, "Subtotal")

    c.line(20, y - 5, 330, y - 5)

    # --- DETALLE (múltiples líneas) ---
    y -= 20
    c.setFont("Helvetica", 9)
    
    for item in items:
        nombre_display = (item['nombre'][:20] + '..') if len(item['nombre']) > 22 else item['nombre']
        subtotal = item['cantidad'] * item['precio']
        c.drawString(25, y, str(item['cantidad']))
        c.drawString(55, y, nombre_display)
        c.drawString(195, y, f"${item['precio']:.2f}")
        c.drawRightString(330, y, f"${subtotal:.2f}")
        y -= 15
        
        if y < 50:  # Si no hay más espacio, crear nueva página
            c.showPage()
            y = height - 50

    # --- TOTALES ---
    y -= 30
    c.line(20, y, 330, y)
    y -= 25
    c.setFont("Helvetica-Bold", 12)
    c.drawRightString(330, y, f"TOTAL A PAGAR: ${total_venta:.2f}")

    # --- PIE DE PÁGINA ---
    y -= 50
    c.setFont("Helvetica-Oblique", 8)
    c.drawCentredString(width / 2, y, "Este ticket no tiene validez fiscal.")
    c.drawCentredString(width / 2, y - 12, "¡Gracias por confiar en nosotros!")

    c.save()
    return nombre_archivo


# ------------------ DB ------------------

def cargar_productos(tree, filtro=""):
    """
    Carga Medicamentos y ServiciosExtra de la BD Clinica en el Treeview.
    """
    tree.delete(*tree.get_children())
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        query = """
        SELECT Id, Nombre, Precio, Stock, Tipo FROM (
            SELECT Id_Medicamento AS Id, Nombre, Precio_Actual AS Precio, Stock, 'Medicamento' AS Tipo
            FROM Medicamentos
            UNION ALL
            SELECT Id_Servicio AS Id, Nombre, Precio, NULL AS Stock, 'Servicio' AS Tipo
            FROM ServiciosExtra
        ) AS Productos
        WHERE Nombre LIKE ?
        ORDER BY Nombre
        """
        cursor.execute(query, (f"%{filtro}%",))
        for r in cursor.fetchall():
            stock = r[3] if r[3] is not None else "N/A"
            tree.insert("", "end", values=(r[0], r[4], r[1], f"${r[2]:.2f}", stock))
        conn.close()
    except Exception as e:
        messagebox.showerror("Error de DB", f"No se pudo cargar productos: {e}")


# ------------------ UI ------------------

def ventana_venta(Recepcionista, callback=None):
    # Carrito de compras
    carrito = []  # Lista de diccionarios: {'id': int, 'tipo': str, 'nombre': str, 'precio': float, 'cantidad': int}
    
    # Variable para controlar el producto seleccionado actualmente
    producto_seleccionado = {"id": None, "tipo": None, "nombre": None, "precio": None, "stock": None}

    def limpiar_seleccion():
        producto_seleccionado.update({"id": None, "tipo": None, "nombre": None, "precio": None, "stock": None})
        spin_cantidad.delete(0, "end")
        spin_cantidad.insert(0, "1")
        btn_agregar.config(state="disabled")
        tree_prod.selection_remove(tree_prod.selection())

    def actualizar_total_carrito():
        total = sum(item['precio'] * item['cantidad'] for item in carrito)
        lbl_total.config(text=f"TOTAL: ${total:.2f}")
        actualizar_resumen_carrito()

    def actualizar_resumen_carrito():
        """Actualiza el Treeview del carrito"""
        tree_carrito.delete(*tree_carrito.get_children())
        for idx, item in enumerate(carrito):
            subtotal = item['precio'] * item['cantidad']
            tree_carrito.insert("", "end", values=(
                idx + 1,
                item['tipo'],
                item['nombre'],
                item['cantidad'],
                f"${item['precio']:.2f}",
                f"${subtotal:.2f}"
            ))
        # Actualizar total
        total = sum(item['precio'] * item['cantidad'] for item in carrito)
        lbl_total.config(text=f"TOTAL: ${total:.2f}")
        
        # Habilitar/deshabilitar botón cobrar
        btn_cobrar.config(state="normal" if carrito else "disabled")

    def actualizar_preview_total(*_):
        """Actualiza el total del preview del producto seleccionado"""
        if producto_seleccionado["precio"] is None:
            return
        try:
            cantidad = int(spin_cantidad.get())
        except (ValueError, tk.TclError):
            cantidad = 1
        total = producto_seleccionado["precio"] * cantidad
        lbl_preview_total.config(text=f"Subtotal: ${total:.2f}")

    def filtrar(event=None):
        cargar_productos(tree_prod, entry_buscar.get())
        limpiar_seleccion()

    def seleccionar_producto(event=None):
        item = tree_prod.selection()
        if not item:
            btn_agregar.config(state="disabled")
            return

        valores = tree_prod.item(item)["values"]
        id_prod, tipo, nombre, precio_str, stock_str = valores
        precio = float(str(precio_str).replace("$", ""))

        producto_seleccionado["id"] = id_prod
        producto_seleccionado["tipo"] = tipo
        producto_seleccionado["nombre"] = nombre
        producto_seleccionado["precio"] = precio
        producto_seleccionado["stock"] = None if stock_str == "N/A" else int(stock_str)

        # Tope del spinner de cantidad según stock disponible
        if tipo == "Medicamento":
            if producto_seleccionado["stock"] is None or producto_seleccionado["stock"] <= 0:
                messagebox.showwarning("Sin stock", "No hay unidades disponibles en inventario.")
                btn_agregar.config(state="disabled")
                return
            spin_cantidad.config(to=producto_seleccionado["stock"])
        else:
            spin_cantidad.config(to=999)

        spin_cantidad.delete(0, "end")
        spin_cantidad.insert(0, "1")
        actualizar_preview_total()
        btn_agregar.config(state="normal")

    def agregar_al_carrito():
        """Agrega el producto seleccionado al carrito"""
        if producto_seleccionado["nombre"] is None:
            messagebox.showwarning("Atención", "Seleccione un producto o servicio.")
            return

        try:
            cantidad = int(spin_cantidad.get())
            if cantidad <= 0:
                raise ValueError
        except (ValueError, tk.TclError):
            messagebox.showerror("Cantidad inválida", "Ingrese una cantidad válida.")
            return

        # Verificar stock para medicamentos
        if producto_seleccionado["tipo"] == "Medicamento":
            # Calcular cantidad total en carrito para este medicamento
            cantidad_en_carrito = sum(
                item['cantidad'] for item in carrito 
                if item['id'] == producto_seleccionado["id"] and item['tipo'] == "Medicamento"
            )
            if (cantidad_en_carrito + cantidad) > producto_seleccionado["stock"]:
                messagebox.showerror(
                    "Stock insuficiente",
                    f"Stock disponible: {producto_seleccionado['stock']}\n"
                    f"Ya tienes {cantidad_en_carrito} en el carrito.\n"
                    f"No puedes agregar {cantidad} más."
                )
                return

        # Verificar si el producto ya está en el carrito
        for item in carrito:
            if item['id'] == producto_seleccionado["id"] and item['tipo'] == producto_seleccionado["tipo"]:
                item['cantidad'] += cantidad
                actualizar_total_carrito()
                messagebox.showinfo("Actualizado", f"Se actualizó la cantidad de {producto_seleccionado['nombre']}")
                limpiar_seleccion()
                return

        # Agregar nuevo producto al carrito
        carrito.append({
            'id': producto_seleccionado["id"],
            'tipo': producto_seleccionado["tipo"],
            'nombre': producto_seleccionado["nombre"],
            'precio': producto_seleccionado["precio"],
            'cantidad': cantidad
        })
        
        actualizar_total_carrito()
        messagebox.showinfo("Agregado", f"{producto_seleccionado['nombre']} agregado al carrito.")
        limpiar_seleccion()

    def eliminar_del_carrito():
        """Elimina el producto seleccionado del carrito"""
        item = tree_carrito.selection()
        if not item:
            messagebox.showwarning("Atención", "Seleccione un producto del carrito para eliminar.")
            return
        
        idx = int(tree_carrito.item(item)["values"][0]) - 1
        if 0 <= idx < len(carrito):
            nombre = carrito[idx]['nombre']
            if messagebox.askyesno("Confirmar", f"¿Eliminar '{nombre}' del carrito?"):
                del carrito[idx]
                actualizar_total_carrito()
                messagebox.showinfo("Eliminado", f"'{nombre}' eliminado del carrito.")

    def modificar_cantidad_carrito(delta):
        """Modifica la cantidad de un producto en el carrito"""
        item = tree_carrito.selection()
        if not item:
            messagebox.showwarning("Atención", "Seleccione un producto del carrito.")
            return
        
        idx = int(tree_carrito.item(item)["values"][0]) - 1
        if 0 <= idx < len(carrito):
            nueva_cantidad = carrito[idx]['cantidad'] + delta
            if nueva_cantidad <= 0:
                # Si la cantidad es 0, eliminar el producto
                if messagebox.askyesno("Confirmar", f"¿Eliminar '{carrito[idx]['nombre']}' del carrito?"):
                    del carrito[idx]
                    actualizar_total_carrito()
                return
            
            # Verificar stock para medicamentos
            if carrito[idx]['tipo'] == "Medicamento":
                # Calcular stock disponible (considerando otros items del mismo producto en carrito)
                stock_disponible = producto_seleccionado["stock"] if producto_seleccionado["id"] == carrito[idx]['id'] else 999
                # Obtener stock real de la base de datos
                try:
                    conn = get_db_connection()
                    cursor = conn.cursor()
                    cursor.execute("SELECT Stock FROM Medicamentos WHERE Id_Medicamento = ?", (carrito[idx]['id'],))
                    stock_real = cursor.fetchone()[0]
                    conn.close()
                    
                    # Calcular cantidad total de este producto en carrito (excluyendo el item actual)
                    total_en_carrito = sum(
                        item['cantidad'] for item in carrito 
                        if item['id'] == carrito[idx]['id'] and item['tipo'] == "Medicamento"
                    ) - carrito[idx]['cantidad']
                    
                    if (total_en_carrito + nueva_cantidad) > stock_real:
                        messagebox.showerror(
                            "Stock insuficiente",
                            f"Stock disponible: {stock_real}\n"
                            f"Ya tienes {total_en_carrito} en el carrito.\n"
                            f"No puedes tener más de {stock_real - total_en_carrito}."
                        )
                        return
                except Exception as e:
                    messagebox.showerror("Error", f"No se pudo verificar stock: {e}")
                    return
            
            carrito[idx]['cantidad'] = nueva_cantidad
            actualizar_total_carrito()

    def cobrar_venta():
        if not carrito:
            messagebox.showwarning("Atención", "El carrito está vacío.")
            return

        total_venta = sum(item['precio'] * item['cantidad'] for item in carrito)
        conn = None

        try:
            conn = get_db_connection()
            cursor = conn.cursor()

            # DEBUG: confirmar a qué base se conectó Python
            cursor.execute("SELECT DB_NAME()")
            bd = cursor.fetchone()[0]

            cursor.execute("""
                SELECT Id_Recepcionista, Id_Empleado
                FROM Recepcionista
            """)
            recepcionistas = cursor.fetchall()

            messagebox.showinfo(
                "DEBUG",
                f"Base conectada: {bd}\n"
                f"Valor recibido desde menú: {Recepcionista}\n"
                f"Recepcionistas en esta BD: {recepcionistas}"
            )

            # Buscar Id_Recepcionista usando el Id_Empleado recibido
            cursor.execute("""
                SELECT Id_Recepcionista
                FROM Recepcionista
                WHERE Id_Empleado = ?
            """, (Recepcionista,))

            fila = cursor.fetchone()

            if not fila:
                raise Exception(
                    f"El empleado {Recepcionista} no está registrado en Recepcionista "
                    f"en la base '{bd}'."
                )

            id_recepcionista = fila[0]

            fecha_transaccion = datetime.now()

            cursor.execute("""
                INSERT INTO Venta (
                    Id_Recepcionista,
                    Fecha_Hora,
                    Monto
                )
                OUTPUT INSERTED.Id_Venta
                VALUES (?, ?, ?)
            """, (
                id_recepcionista,
                fecha_transaccion,
                total_venta
            ))

            venta_id = cursor.fetchone()[0]

            items_ticket = []

            for item in carrito:
                if item['tipo'] == "Medicamento":
                    cursor.execute("""
                        SELECT Stock
                        FROM Medicamentos
                        WHERE Id_Medicamento = ?
                    """, (item['id'],))

                    fila_stock = cursor.fetchone()

                    if not fila_stock:
                        raise Exception(f"No existe el medicamento {item['nombre']}.")

                    stock_real = fila_stock[0]

                    if stock_real < item['cantidad']:
                        raise Exception(
                            f"Stock insuficiente para {item['nombre']}.\n"
                            f"Disponible: {stock_real}"
                        )

                    cursor.execute("""
                        INSERT INTO DetalleVenta (
                            Id_Venta,
                            Id_Medicamento,
                            Precio,
                            Cantidad
                        )
                        VALUES (?, ?, ?, ?)
                    """, (
                        venta_id,
                        item['id'],
                        item['precio'],
                        item['cantidad']
                    ))

                    cursor.execute("""
                        UPDATE Medicamentos
                        SET Stock = Stock - ?
                        WHERE Id_Medicamento = ?
                    """, (
                        item['cantidad'],
                        item['id']
                    ))

                elif item['tipo'] == "Servicio":
                    cursor.execute("""
                        INSERT INTO DetalleVentaServicio (
                            Id_Venta,
                            Id_Servicio,
                            Cantidad
                        )
                        VALUES (?, ?, ?)
                    """, (
                        venta_id,
                        item['id'],
                        item['cantidad']
                    ))

                items_ticket.append({
                    'nombre': item['nombre'],
                    'cantidad': item['cantidad'],
                    'precio': item['precio']
                })

            conn.commit()

            archivo_pdf = generar_ticket_pdf(
                venta_id,
                items_ticket,
                total_venta
            )

            messagebox.showinfo(
                "Éxito",
                f"Venta registrada correctamente.\n"
                f"Ticket generado: {archivo_pdf}\n"
                f"Total: ${total_venta:.2f}"
            )

            carrito.clear()
            actualizar_total_carrito()
            cargar_productos(tree_prod, entry_buscar.get())

        except Exception as e:
            if conn:
                conn.rollback()

            messagebox.showerror(
                "ERROR",
                f"No se pudo completar la venta:\n{e}"
            )

        finally:
            if conn:
                conn.close()
    # --- UI Layout ---
    root = tk.Toplevel()
    root.grab_set()
    root.title("Venta de Mostrador - Farmacia Clínica (Carrito)")
    root.geometry("900x700")
    root.minsize(800, 600)
    root.configure(bg="#000000")

    ruta_cruz = os.path.join(
        os.path.dirname(__file__),
        "cruz.png"
    )

    root.logo_imagen = tk.PhotoImage(file=ruta_cruz)
    root.iconphoto(False, root.logo_imagen)

    def finalizar_y_volver():
        root.destroy()
        if callback:
            callback()

    root.protocol("WM_DELETE_WINDOW", finalizar_y_volver)

    # Frame principal con paneles izquierdo y derecho
    main_frame = ttk.Frame(root, padding=10)
    main_frame.pack(fill="both", expand=True)

    # Panel izquierdo: Productos disponibles
    left_frame = ttk.Frame(main_frame)
    left_frame.pack(side="left", fill="both", expand=True, padx=(0, 5))

    ttk.Label(left_frame, text="Productos y Servicios", font=("Arial", 10, "bold")).pack(anchor="w")
    entry_buscar = ttk.Entry(left_frame)
    entry_buscar.pack(fill="x", pady=5)
    entry_buscar.bind("<KeyRelease>", filtrar)

    tree_frame = ttk.Frame(left_frame)
    tree_frame.pack(fill="both", expand=True)

    tree_prod = ttk.Treeview(tree_frame, columns=("ID", "Tipo", "Nombre", "Precio", "Stock"), show="headings")
    tree_prod.column("ID", width=0, stretch=False)  # Ocultar ID
    tree_prod.column("Tipo", width=90, anchor="center")
    tree_prod.column("Nombre", width=200, anchor="w")
    tree_prod.column("Precio", width=80, anchor="center")
    tree_prod.column("Stock", width=60, anchor="center")
    for col in ("Tipo", "Nombre", "Precio", "Stock"):
        tree_prod.heading(col, text=col)

    scroll = ttk.Scrollbar(tree_frame, orient="vertical", command=tree_prod.yview)
    tree_prod.configure(yscrollcommand=scroll.set)
    tree_prod.pack(side="left", fill="both", expand=True)
    scroll.pack(side="right", fill="y")

    tree_prod.bind("<<TreeviewSelect>>", seleccionar_producto)

    # Panel de agregar producto
    add_frame = ttk.Frame(left_frame, padding=(0, 10, 0, 0))
    add_frame.pack(fill="x")

    ttk.Label(add_frame, text="Cantidad:").grid(row=0, column=0, sticky="w")
    spin_cantidad = tk.Spinbox(add_frame, from_=1, to=999, width=10)
    spin_cantidad.grid(row=0, column=1, sticky="w", padx=5)
    spin_cantidad.bind("<KeyRelease>", actualizar_preview_total)

    lbl_preview_total = ttk.Label(add_frame, text="Subtotal: $0.00", font=("Arial", 10, "bold"), foreground="#0078d7")
    lbl_preview_total.grid(row=0, column=2, padx=10)

    btn_agregar = ttk.Button(add_frame, text="Agregar →", command=agregar_al_carrito, state="disabled")
    btn_agregar.grid(row=0, column=3, padx=5)

    # Panel derecho: Carrito
    right_frame = ttk.Frame(main_frame)
    right_frame.pack(side="right", fill="both", expand=True, padx=(5, 0))

    ttk.Label(right_frame, text="Detalles de Compras", font=("Arial", 10, "bold")).pack(anchor="w")

    # Treeview del carrito
    carrito_frame = ttk.Frame(right_frame)
    carrito_frame.pack(fill="both", expand=True)

    tree_carrito = ttk.Treeview(carrito_frame, columns=("#", "Tipo", "Producto", "Cantidad", "Precio", "Subtotal"), 
                                show="headings", height=8)
    tree_carrito.column("#", width=30, anchor="center")
    tree_carrito.column("Tipo", width=80, anchor="center")
    tree_carrito.column("Producto", width=150, anchor="w")
    tree_carrito.column("Cantidad", width=60, anchor="center")
    tree_carrito.column("Precio", width=80, anchor="center")
    tree_carrito.column("Subtotal", width=90, anchor="center")
    for col in ("#", "Tipo", "Producto", "Cantidad", "Precio", "Subtotal"):
        tree_carrito.heading(col, text=col)

    scroll_carrito = ttk.Scrollbar(carrito_frame, orient="vertical", command=tree_carrito.yview)
    tree_carrito.configure(yscrollcommand=scroll_carrito.set)
    tree_carrito.pack(side="left", fill="both", expand=True)
    scroll_carrito.pack(side="right", fill="y")

    # Botones del carrito
    carrito_btn_frame = ttk.Frame(right_frame)
    carrito_btn_frame.pack(fill="x", pady=5)

    ttk.Button(carrito_btn_frame, text="-", width=3, command=lambda: modificar_cantidad_carrito(-1)).pack(side="left", padx=2)
    ttk.Button(carrito_btn_frame, text="+", width=3, command=lambda: modificar_cantidad_carrito(1)).pack(side="left", padx=2)
    ttk.Button(carrito_btn_frame, text="Eliminar", command=eliminar_del_carrito).pack(side="left", padx=5)
    ttk.Button(carrito_btn_frame, text="Vaciar", command=lambda: [carrito.clear(), actualizar_total_carrito()]).pack(side="left", padx=5)

    # Total y botón cobrar
    total_frame = ttk.Frame(right_frame, padding=(0, 10, 0, 0))
    total_frame.pack(fill="x")

    lbl_total = ttk.Label(total_frame, text="TOTAL: $0.00", font=("Arial", 16, "bold"), foreground="#0078d7")
    lbl_total.pack(side="left")

    btn_cobrar = ttk.Button(total_frame, text="Cobrar y Emitir Ticket", command=cobrar_venta, state="disabled")
    btn_cobrar.pack(side="right", padx=5)

    # Carga inicial
    cargar_productos(tree_prod)

    # Ocultar columna ID
    tree_prod.column("ID", width=0, stretch=False)


if __name__ == "__main__":
    # El parámetro representa Id_Recepcionista.
    ventana_venta(1)