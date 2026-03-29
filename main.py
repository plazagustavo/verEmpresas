import tkinter as tk
from ui.app import EmpresaManager
from data.repositorio import RepositorioSupabase
from config import SUPABASE_URL, SUPABASE_KEY

def main():
    repo = RepositorioSupabase(SUPABASE_URL, SUPABASE_KEY)

    root = tk.Tk()
    EmpresaManager(root, repositorio=repo)
    root.mainloop()


if __name__ == "__main__":
    main()