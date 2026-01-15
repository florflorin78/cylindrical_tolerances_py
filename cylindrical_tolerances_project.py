import customtkinter as ctk

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class AplicatieTolerante(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Fereastra principala
        self.title("Proiect PI - Calcul Tolerante Forme Cilindrice")
        self.geometry("750x650")
        
        # Dictionar cu datele din Tabelul 4.2 din Anexa
        self.tabel_date = {
            "20-25": [0.6, 1, 1.6, 2.5, 4, 6, 10, 16, 25, 40, 60, 100],
            "25-40": [0.8, 1.2, 2, 3, 5, 8, 12, 20, 30, 50, 80, 120],
            "40-50": [1, 1.6, 2.5, 4, 6, 10, 16, 25, 40, 60, 100, 160]
        }
        self.clase_precizie = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII"]

        self.initializare_interfata()

    def initializare_interfata(self):
        """Metoda care construieste elementele grafice (Widget-urile)"""
        
        # Titlu
        self.label_titlu = ctk.CTkLabel(self, text="Calcul Tolerante - Clasa de Precizie (Tabel 4.2)", 
                                       font=("Arial", 20, "bold"))
        self.label_titlu.pack(pady=20)

        # Frame pt zona de input
        self.input_frame = ctk.CTkFrame(self)
        self.input_frame.pack(pady=10, padx=20, fill="x")

        # Variabile pt datele scrise de utilizator
        self.d_var = ctk.StringVar()
        self.c_var = ctk.StringVar()
        self.t_var = ctk.StringVar()

        # Trackere (observatori) pt a calcula la fiecare tasta apasata
        self.d_var.trace_add("write", self.ruleaza_logica_calcul)
        self.c_var.trace_add("write", self.ruleaza_logica_calcul)
        self.t_var.trace_add("write", self.ruleaza_logica_calcul)

        # Casute de intrare
        ctk.CTkLabel(self.input_frame, text="Dimensiune Nominala (mm):").grid(row=0, column=0, padx=20, pady=15, sticky="w")
        self.entry_dim = ctk.CTkEntry(self.input_frame, textvariable=self.d_var)
        self.entry_dim.grid(row=0, column=1, padx=20, pady=15)

        ctk.CTkLabel(self.input_frame, text="Clasa de Precizie (1-12):").grid(row=1, column=0, padx=20, pady=15, sticky="w")
        self.entry_clasa = ctk.CTkEntry(self.input_frame, textvariable=self.c_var)
        self.entry_clasa.grid(row=1, column=1, padx=20, pady=15)

        ctk.CTkLabel(self.input_frame, text="Toleranta de Forma (microni):").grid(row=2, column=0, padx=20, pady=15, sticky="w")
        self.entry_tol = ctk.CTkEntry(self.input_frame, textvariable=self.t_var)
        self.entry_tol.grid(row=2, column=1, padx=20, pady=15)

        # Buton Reset 
        self.buton_reset = ctk.CTkButton(self, text="Reseteaza Campuri", command=self.reseteaza_tot, 
                                        fg_color="#A30000", hover_color="#D10000")
        self.buton_reset.pack(pady=15)

        # Zona de rezultate (Consola)
        self.consola_output = ctk.CTkTextbox(self, width=680, height=250, font=("Courier New", 14))
        self.consola_output.pack(pady=10, padx=20)

    def reseteaza_tot(self):
        """
        Da clear la tot (consola si casute)
        """
        self.d_var.set("")
        self.c_var.set("")
        self.t_var.set("")
        self.consola_output.delete("1.0", "end")

    def determina_intervalul(self, d):
        """
        Returneaza lista de tolerante si numele intervalului pentru diametrul respectiv
        """
        if 20 <= d <= 25: 
            return self.tabel_date["20-25"], "20 - 25 mm"
        elif 25 < d <= 40: 
            return self.tabel_date["25-40"], "25 - 40 mm"
        elif 40 < d <= 50: 
            return self.tabel_date["40-50"], "40 - 50 mm"
        return None, None

    def ruleaza_logica_calcul(self, *args):
        """
        Logica principala
        """
        try:
            val_d = self.d_var.get().strip()
            if not val_d:
                self.consola_output.delete("1.0", "end")
                return

            diametru = float(val_d)
            valori_interval, nume_int = self.determina_intervalul(diametru)

            # Daca diametrul nu e in 20-50, nu face nmk
            if not valori_interval:
                self.consola_output.delete("1.0", "end")
                return

            # Unde se scrie acum, in care casuta
            focus = self.focus_get()

            # CAZ 1: Clasa -> Calculam Toleranta
            if self.c_var.get() and focus == self.entry_clasa._entry:
                idx_clasa = int(self.c_var.get()) - 1
                if 0 <= idx_clasa <= 11:
                    toleranta_gasita = valori_interval[idx_clasa]
                    self.t_var.set(str(toleranta_gasita))
                    self.afisare_rezultat(nume_int, self.clase_precizie[idx_clasa], toleranta_gasita)

            # CAZ 2: Toleranta -> Determinam Clasa
            elif self.t_var.get() and focus == self.entry_tol._entry:
                t_user = float(self.t_var.get())
                
                # Cautam valoarea fixa in tabel
                if t_user in valori_interval:
                    idx = valori_interval.index(t_user)
                    self.c_var.set(str(idx + 1))
                    self.afisare_rezultat(nume_int, self.clase_precizie[idx], t_user)
                else:
                    # Daca nu e de gasit valoarea atunci cautam pe cea mai apropiata si ii spunem clasa de precizie 
                    apropiata = min(valori_interval, key=lambda x: abs(x - t_user))
                    idx_apropiat = valori_interval.index(apropiata)
                    
                    self.c_var.set(str(idx_apropiat + 1))
                    output_msg = (f"INFO: Toleranta {t_user} microni nu exista in tabel.\n"
                                  f"Cea mai apropiata valoare: {apropiata} microni.\n"
                                  f"Clasa de precizie corespunzatoare: {self.clase_precizie[idx_apropiat]}\n"
                                  f"Interval calculat: {nume_int}")
                    self.consola_output.delete("1.0", "end")
                    self.consola_output.insert("end", output_msg)

        except (ValueError, IndexError):
            # Daca se scrie gresit ignoram si trecem mai departe - ( ca sa nu se inchida sau sa dea fail programu )
            pass

    def afisare_rezultat(self, interval, clasa, valoare):
        """Afiseaza frumos rezultatul in consola de text"""
        msg = f">>> REZULTAT PROIECT <<<\n"
        msg += f"------------------------\n"
        msg += f"Interval Nominal: {interval}\n"
        msg += f"Clasa Identificata: {clasa}\n"
        msg += f"Valoare Toleranta: {valoare} microni\n"
        msg += "------------------------"
        self.consola_output.delete("1.0", "end")
        self.consola_output.insert("end", msg)

if __name__ == "__main__":
    app = AplicatieTolerante()
    app.mainloop()