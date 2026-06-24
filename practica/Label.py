from tkinter import *

tk = Tk()

miFrame = Frame(tk, width=400, height=400)
miFrame.pack()

miLabel = Label(miFrame, text="Prueba de ventanas", fg="red").place(x=100, y=100)

tk.mainloop()