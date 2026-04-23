import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import requests
import json
from datetime import datetime

BASE_URL = "http://localhost:8080/api"

# --- FUNCIÓN PARA ESCRIBIR EN LA PANTALLA DERECHA ---
def log_consola(mensaje, tipo="INFO"):
    consola.config(state=tk.NORMAL)
    hora = datetime.now().strftime("%H:%M:%S")
    
    if tipo == "ERROR":
        prefijo = "[ERROR]"
    elif tipo == "EXITO":
        prefijo = "[ÉXITO]"
    elif tipo == "AVISO":
        prefijo = "[AVISO]"
    else:
        prefijo = "[INFO]"

    consola.insert(tk.END, f"[{hora}] {prefijo}: {mensaje}\n")
    consola.insert(tk.END, "-"*50 + "\n")
    consola.see(tk.END)
    consola.config(state=tk.DISABLED)

# --- CARGAR INVENTARIO EN LA TABLA ---
def cargar_inventario():
    try:
        log_consola("Descargando inventario de la nube...", "INFO")
        response = requests.get(f"{BASE_URL}/productos")
        
        if response.status_code == 200:
            productos = response.json()
            
            # 1. Limpiar la tabla actual (para no duplicar datos al actualizar)
            for row in tabla_productos.get_children():
                tabla_productos.delete(row)
            
            # 2. Llenar la tabla con los datos de la base de datos
            for p in productos:
                # Extraemos los datos basándonos en los getters de Java
                p_id = p.get("id", "-")
                p_nombre = p.get("name", "Sin nombre")
                p_stock = p.get("stock", 0)
                p_precio = p.get("price", 0.0)
                
                # Insertar la fila en la tabla de Tkinter
                tabla_productos.insert("", "end", values=(p_id, p_nombre, p_stock, f"${p_precio}"))
                
            log_consola(f"Inventario actualizado: {len(productos)} productos cargados.", "EXITO")
        else:
            log_consola(f"Error al cargar inventario. Código: {response.status_code}", "ERROR")
    except requests.exceptions.ConnectionError:
        log_consola("Error de conexión. Asegúrate de que Java esté en 'Run'.", "ERROR")

# --- FUNCIONES DE LA API ---
def buscar_cliente():
    cliente_id = entry_cliente.get().strip().upper()
    if not cliente_id:
        messagebox.showwarning("Aviso", "Ingrese un código de cliente.")
        return

    try:
        log_consola(f"Buscando cliente '{cliente_id}'...", "INFO")
        response = requests.get(f"{BASE_URL}/clientes/{cliente_id}")
        
        if response.status_code == 200:
            datos = response.json()
            texto_formateado = json.dumps(datos, indent=4, ensure_ascii=False)
            log_consola(f"Cliente encontrado:\n{texto_formateado}", "EXITO")
        elif response.status_code == 404:
            log_consola(f"El cliente '{cliente_id}' no existe.", "ERROR")
        else:
            log_consola(f"Error del servidor: {response.text}", "ERROR")
    except requests.exceptions.ConnectionError:
        log_consola("No se pudo conectar al Middleware Java.", "ERROR")

def crear_producto():
    nombre = entry_nombre_prod.get().strip()
    try:
        precio = float(entry_precio_prod.get())
        stock = int(entry_stock_prod.get())
    except ValueError:
        messagebox.showerror("Error", "El precio debe ser decimal y el stock entero.")
        return

    payload = {"name": nombre, "price": precio, "stock": stock}

    try:
        response = requests.post(f"{BASE_URL}/productos", json=payload)
        if response.status_code == 201:
            datos = response.json()
            log_consola(f"Producto '{nombre}' creado en la BD:\n{json.dumps(datos, indent=4, ensure_ascii=False)}", "EXITO")
            entry_nombre_prod.delete(0, tk.END)
            entry_precio_prod.delete(0, tk.END)
            entry_stock_prod.delete(0, tk.END)
            # ¡Actualizamos la tabla automáticamente!
            cargar_inventario()
        else:
            log_consola(f"Error al crear: {response.text}", "ERROR")
    except requests.exceptions.ConnectionError:
        log_consola("No se pudo conectar al Middleware Java.", "ERROR")

def actualizar_stock_manual():
    try:
        producto_id = int(entry_id_act.get())
        nuevo_stock = int(entry_stock_act.get())
    except ValueError:
        messagebox.showerror("Error", "El ID y el Stock deben ser números enteros.")
        return

    try:
        # Hacemos la petición PUT a la nueva puerta de Java
        response = requests.put(f"{BASE_URL}/productos/{producto_id}/stock?nuevoStock={nuevo_stock}")
        if response.status_code == 200:
            log_consola(f"Stock del producto ID {producto_id} actualizado a {nuevo_stock}.", "EXITO")
            entry_id_act.delete(0, tk.END)
            entry_stock_act.delete(0, tk.END)
            cargar_inventario() # Actualiza la tabla automáticamente
        else:
            log_consola(f"No se pudo actualizar: {response.text}", "ERROR")
    except requests.exceptions.ConnectionError:
        log_consola("No se pudo conectar al Middleware Java.", "ERROR")

def registrar_pedido():
    try:
        producto_id = int(entry_id_producto.get())
        cantidad = int(entry_cantidad.get())
    except ValueError:
        messagebox.showerror("Error", "ID Producto y Cantidad deben ser números enteros.")
        return

    payload = {"productId": producto_id, "quantity": cantidad}

    try:
        response = requests.post(f"{BASE_URL}/pedidos", json=payload)
        if response.status_code == 201:
            datos = response.json()
            log_consola(f"¡Pedido registrado con éxito!\n{json.dumps(datos, indent=4, ensure_ascii=False)}", "EXITO")
            # ¡Actualizamos la tabla automáticamente para ver el stock reducido!
            cargar_inventario()
        elif response.status_code == 400:
            log_consola(f"Transacción rechazada (ACID):\n{response.text}", "AVISO")
        else:
            log_consola(f"Error del servidor: {response.text}", "ERROR")
    except requests.exceptions.ConnectionError:
        log_consola("No se pudo conectar al Middleware Java.", "ERROR")

# --- DISEÑO DE LA INTERFAZ ---
root = tk.Tk()
root.title("ERP Neptuno - Dashboard Distribuido")
root.geometry("1150x650") # Ventana aún más ancha para las 3 columnas
root.configure(bg="#ecf0f1")

fuente_titulo = ("Segoe UI", 11, "bold")
fuente_normal = ("Segoe UI", 10)

# ================= COLUMNA 1: INVENTARIO =================
panel_inventario = tk.Frame(root, bg="#ecf0f1", width=350)
panel_inventario.pack(side=tk.LEFT, fill=tk.Y, padx=15, pady=20)

lbl_inv = tk.Label(panel_inventario, text="📋 INVENTARIO EN VIVO", bg="#ecf0f1", fg="#2c3e50", font=("Segoe UI", 12, "bold"))
lbl_inv.pack(pady=(0, 10))

# Crear la tabla (Treeview)
columnas = ("ID", "Nombre", "Stock", "Precio")
tabla_productos = ttk.Treeview(panel_inventario, columns=columnas, show="headings", height=25)

# Configurar cabeceras y anchos de columna
tabla_productos.heading("ID", text="ID")
tabla_productos.column("ID", width=40, anchor="center")

tabla_productos.heading("Nombre", text="Producto")
tabla_productos.column("Nombre", width=160, anchor="w")

tabla_productos.heading("Stock", text="Stock")
tabla_productos.column("Stock", width=60, anchor="center")

tabla_productos.heading("Precio", text="Precio")
tabla_productos.column("Precio", width=70, anchor="center")

tabla_productos.pack(fill=tk.BOTH, expand=True)

btn_actualizar = tk.Button(panel_inventario, text="🔄 Actualizar Manual", bg="#34495e", fg="white", command=cargar_inventario)
btn_actualizar.pack(pady=10, fill=tk.X)

# ================= COLUMNA 2: FORMULARIOS =================
panel_central = tk.Frame(root, bg="#ecf0f1", width=350)
panel_central.pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=20)

# Formulario Cliente
frame_cliente = tk.LabelFrame(panel_central, text=" 🔍 Buscar Cliente ", font=fuente_titulo, bg="white")
frame_cliente.pack(fill="x", pady=5, ipadx=5, ipady=10)
tk.Label(frame_cliente, text="Cód Cliente:", bg="white", font=fuente_normal).grid(row=0, column=0, padx=5, pady=5)
entry_cliente = ttk.Entry(frame_cliente, width=15, font=fuente_normal)
entry_cliente.grid(row=0, column=1, padx=5)
tk.Button(frame_cliente, text="Buscar", bg="#3498db", fg="white", command=buscar_cliente).grid(row=0, column=2, padx=5)

# Formulario Producto
frame_producto = tk.LabelFrame(panel_central, text=" 🛒 Nuevo Producto ", font=fuente_titulo, bg="white")
frame_producto.pack(fill="x", pady=15, ipadx=5, ipady=10)
tk.Label(frame_producto, text="Nombre:", bg="white", font=fuente_normal).grid(row=0, column=0, sticky="w", padx=5, pady=5)
entry_nombre_prod = ttk.Entry(frame_producto, width=22, font=fuente_normal)
entry_nombre_prod.grid(row=0, column=1, padx=5)
tk.Label(frame_producto, text="Precio:", bg="white", font=fuente_normal).grid(row=1, column=0, sticky="w", padx=5, pady=5)
entry_precio_prod = ttk.Entry(frame_producto, width=22, font=fuente_normal)
entry_precio_prod.grid(row=1, column=1, padx=5)
tk.Label(frame_producto, text="Stock:", bg="white", font=fuente_normal).grid(row=2, column=0, sticky="w", padx=5, pady=5)
entry_stock_prod = ttk.Entry(frame_producto, width=22, font=fuente_normal)
entry_stock_prod.grid(row=2, column=1, padx=5)
tk.Button(frame_producto, text="Guardar Producto", bg="#2ecc71", fg="white", command=crear_producto).grid(row=3, columnspan=2, pady=10, ipadx=20)

# Formulario Actualizar Stock
frame_actualizar = tk.LabelFrame(panel_central, text=" ✏️ Actualizar Stock Manual ", font=fuente_titulo, bg="white")
frame_actualizar.pack(fill="x", pady=10, ipadx=5, ipady=10)
tk.Label(frame_actualizar, text="ID Prod:", bg="white", font=fuente_normal).grid(row=0, column=0, sticky="w", padx=5, pady=5)
entry_id_act = ttk.Entry(frame_actualizar, width=10, font=fuente_normal)
entry_id_act.grid(row=0, column=1, padx=5)
tk.Label(frame_actualizar, text="Nuevo Stock:", bg="white", font=fuente_normal).grid(row=0, column=2, sticky="w", padx=5)
entry_stock_act = ttk.Entry(frame_actualizar, width=10, font=fuente_normal)
entry_stock_act.grid(row=0, column=3, padx=5)
tk.Button(frame_actualizar, text="Actualizar", bg="#9b59b6", fg="white", command=actualizar_stock_manual).grid(row=1, columnspan=4, pady=10, ipadx=20)


# Formulario Pedido
frame_pedido = tk.LabelFrame(panel_central, text=" 📦 Orden de Compra ", font=fuente_titulo, bg="white")
frame_pedido.pack(fill="x", pady=5, ipadx=5, ipady=10)
tk.Label(frame_pedido, text="ID Prod:", bg="white", font=fuente_normal).grid(row=0, column=0, sticky="w", padx=5, pady=5)
entry_id_producto = ttk.Entry(frame_pedido, width=22, font=fuente_normal)
entry_id_producto.grid(row=0, column=1, padx=5)
tk.Label(frame_pedido, text="Cantidad:", bg="white", font=fuente_normal).grid(row=1, column=0, sticky="w", padx=5, pady=5)
entry_cantidad = ttk.Entry(frame_pedido, width=22, font=fuente_normal)
entry_cantidad.grid(row=1, column=1, padx=5)
tk.Button(frame_pedido, text="Generar Pedido", bg="#e67e22", fg="white", command=registrar_pedido).grid(row=2, columnspan=2, pady=10, ipadx=20)


# ================= COLUMNA 3: CONSOLA =================
panel_derecho = tk.Frame(root, bg="#2c3e50")
panel_derecho.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=15, pady=20)

lbl_consola = tk.Label(panel_derecho, text="🖥️ TERMINAL DE EVENTOS", bg="#2c3e50", fg="white", font=("Segoe UI", 12, "bold"))
lbl_consola.pack(pady=(10, 0))

consola = scrolledtext.ScrolledText(panel_derecho, bg="#1e272e", fg="#00d2d3", font=("Consolas", 10), wrap=tk.WORD)
consola.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
consola.insert(tk.END, ">>> Sistema Inicializado...\n")
consola.insert(tk.END, "-"*50 + "\n")
consola.config(state=tk.DISABLED)

# Cargar inventario automáticamente al abrir el programa
root.after(1000, cargar_inventario)

root.mainloop()