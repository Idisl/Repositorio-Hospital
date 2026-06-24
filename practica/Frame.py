from tkinter import *

tk = Tk()

tk.title("Prueba de ventanas")
#tk.geometry("800x800")

miframe = Frame()
miframe.pack(fill="both", expand=True)
miframe.config(bg="red")
miframe.config(width="800", height="600")
miframe.config(bd=20)
miframe.config(relief="groove")
miframe.config(cursor="hand2")
miframe.pack(fill="both", expand=True)

tk.mainloop()
