from platform import architecture
from tkinter import *
from tkinter import messagebox, filedialog
from tkinter import dialog

tk=Tk()

def infoAdicional():
    messagebox.showinfo("Programa de Matias", "Programa 2026")

def salirAplicacio ():
    valor = messagebox.askokcancel("Salir", "Seguro de salir?")
    if valor == True:
        tk.destroy()

def cerrarDocumento():
    valor=messagebox.askretrycancel("Reintentar", "No es posible cerrar el documento")
    if valor == False:
        tk.destroy()

def abreArchivo():
    archivo = filedialog.askopenfilename(title="Abrir", initialdir="\ ", filetypes=(("Archivos", "*.*"),))
    print(archivo)

barraMenu=Menu(tk)
tk.config(menu=barraMenu, width=300, height=300)

archivoMenu=Menu(barraMenu)
accionMenu=Menu(barraMenu)
herramientaMenu=Menu(barraMenu)
ayudaMenu=Menu(barraMenu)

archivoMenu=Menu(barraMenu, tearoff=0)
archivoMenu.add_command (label="Nuevo", command=infoAdicional)
archivoMenu.add_command (label="Abrir", command=abreArchivo)
archivoMenu.add_command(label="Guardar")
archivoMenu.add_command(label="Guardar como")
archivoMenu.add_separator()
archivoMenu.add_command(label="Cerrar", command=cerrarDocumento)
archivoMenu.add_command(label="Salir", command=salirAplicacio)

barraMenu.add_cascade(label="Archivo", menu=archivoMenu)
barraMenu.add_cascade(label="Edicion", menu=herramientaMenu)
barraMenu.add_cascade(label="Herramienta", menu=accionMenu)
barraMenu.add_cascade(label="Atuda", menu=ayudaMenu)



tk.mainloop()
