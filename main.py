from abc import ABC, abstractmethod
class Well(ABC):
    def __init__(self, well_id, name, depth, pressure, opex):
        self.__well_id = well_id
        self.__name = name
        self.__depth = depth
        self.__pressure = pressure
        self.__opex = opex

    def get_id(self):
        return self.__well_id

    def get_name(self):
        return self.__name

    def get_depth(self):
        return self.__depth

    def get_pressure(self):
        return self.__pressure

    def get_opex(self):
        return self.__opex

    @abstractmethod
    def calculate_boe(self):
        pass

    @abstractmethod
    def calculate_daily_profit(self, oil_price, gas_price):
        pass

    @abstractmethod
    def current_status(self):
        pass



class OilWell(Well):
    def __init__(self, well_id, name, depth, pressure, opex, daily_barrels, water_cut):
        super().__init__(well_id, name, depth, pressure, opex)
        self.daily_barrels = daily_barrels
        self.water_cut = water_cut

    def calculate_boe(self):
        return self.daily_barrels

    def calculate_daily_profit(self, oil_price, gas_price):
        revenue = self.daily_barrels * oil_price
        return revenue - self.get_opex()

    def current_status(self):
        p = self.get_pressure()
        if p >= 2500:
            return "DANGER: Critical Overpressure!"
        elif p >= 1500:
            return "Warning: High Pressure"
        elif p <= 500:
            return "Low Pressure - Needs Pump"
        elif self.water_cut >= 50:
            return "Warning: High Water Cut"
        elif 500 < p < 1500:
            return "Active - Optimal"
class GasWell(Well):
    def __init__(self, well_id, name, depth, pressure, opex, daily_mcf):
        super().__init__(well_id, name, depth, pressure, opex)
        self.daily_mcf = daily_mcf
    def calculate_boe(self):
        return round(self.daily_mcf / 6, 2)

    def calculate_daily_profit(self, oil_price, gas_price):
        revenue = self.daily_mcf * gas_price
        return revenue - self.get_opex()

    def current_status(self):
        p = self.get_pressure()
        if p >= 2500:
            return "DANGER: Critical Gas Overpressure!"
        elif p >= 1500:
            return "Warning: High Gas Pressure"
        elif p <= 800:
            return "Low Gas Pressure - Check"
        elif 800 < p < 1500:
            return "Active - Flowing"




class ForecastEngine:
    def __init__(self, decline_rate=0.05):
        self.decline_rate = decline_rate

    def forecast_production(self, well, months):
        current_boe = well.calculate_boe()
        forecast_list = []

        for month in range(1, months + 1):
            current_boe = current_boe * (1 - self.decline_rate)
            forecast_list.append((month, round(current_boe, 2)))

        return forecast_list
    def forecast_total_profit(self, well, months, oil_price, gas_price):
        total_profit = 0
        initial_boe = well.calculate_boe()
        initial_profit = well.calculate_daily_profit(oil_price, gas_price)

        if initial_boe == 0:
            return 0

        current_boe = initial_boe
        for month in range(1, months + 1):
            current_boe = current_boe * (1 - self.decline_rate)
            monthly_revenue = (current_boe / initial_boe) * (initial_profit + well.get_opex()) * 30
            monthly_opex = well.get_opex() * 30
            total_profit += (monthly_revenue - monthly_opex)

        return round(total_profit, 2)

    def calculate_break_even_price(self, well):
        boe = well.calculate_boe()
        if boe <= 0:
            return 0
        return round(well.get_opex() / boe, 2)

class FieldManager:
    def __init__(self, field_name):
        self.field_name = field_name
        self.wells = []
    def add_well(self, well):
        if self.search_well(well.get_id()) is not None:
            raise ValueError("Well ID already exists")
        self.wells.append(well)
    def search_well(self, query):
        query = str(query).strip().lower()
        for well in self.wells:
            if well.get_id().lower() == query or well.get_name().lower() == query:
                return well
        return None
    def delete_well(self, well_id):
        well = self.search_well(well_id)
        if well:
            self.wells.remove(well)
            return True
        return False

    def update_well(self, well_id, new_well):
        old_id_clean = str(well_id).strip().lower()
        new_id_clean = new_well.get_id().strip().lower()

       
        if new_id_clean != old_id_clean and self.search_well(new_id_clean) is not None:
            raise ValueError("New Well ID already exists")

        for i, well in enumerate(self.wells):
            if well.get_id().lower() == old_id_clean:
                self.wells[i] = new_well
                return True
        return False

    def get_total_boe(self):
        return round(sum(well.calculate_boe() for well in self.wells), 2)

    def get_total_profit(self, oil_price, gas_price):
        return round(sum(well.calculate_daily_profit(oil_price, gas_price) for well in self.wells), 2)

import tkinter as tk
from tkinter import ttk, messagebox


class PetroleumApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Petroleum Well & Field Management System")
        self.root.geometry("1150x680")
        self.root.configure(bg="#f4f6f9")

      
        self.manager = FieldManager("Gulf of Suez Concession")
        self.engine = ForecastEngine(decline_rate=0.05)

     
        self._load_sample_data()

        
        self._build_top_bar()
        self._build_form_section()
        self._build_search_and_actions()
        self._build_table()
        self.refresh_table()

    def _load_sample_data(self):
        self.manager.add_well(OilWell("W-101", "Belayim-1", 8500, 1100, 12000, 500, 20))
        self.manager.add_well(OilWell("W-102", "Morgan-4", 9200, 1800, 15000, 650, 35))
        self.manager.add_well(GasWell("W-201", "Zohr-North", 13500, 2600, 20000, 3000))

    def _build_top_bar(self):
        top_frame = tk.Frame(self.root, bg="#1e293b", pady=10, padx=15)
        top_frame.pack(fill="x")

        tk.Label(
            top_frame, text="Field: Gulf of Suez Concession",
            font=("Arial", 13, "bold"), fg="white", bg="#1e293b"
        ).pack(side="left")

        
        price_frame = tk.Frame(top_frame, bg="#1e293b")
        price_frame.pack(side="right")

        tk.Label(price_frame, text="Oil Price ($/bbl):", fg="white", bg="#1e293b").pack(side="left", padx=5)
        self.oil_price_var = tk.StringVar(value="75")
        tk.Entry(price_frame, textvariable=self.oil_price_var, width=8).pack(side="left", padx=5)

        tk.Label(price_frame, text="Gas Price ($/MCF):", fg="white", bg="#1e293b").pack(side="left", padx=5)
        self.gas_price_var = tk.StringVar(value="3")
        tk.Entry(price_frame, textvariable=self.gas_price_var, width=8).pack(side="left", padx=5)

        tk.Button(
            price_frame, text="Update Prices", bg="#0284c7", fg="white",
            command=self.refresh_table
        ).pack(side="left", padx=8)

    def _build_form_section(self):
        form_frame = tk.LabelFrame(
            self.root, text="Well Data Entry", font=("Arial", 10, "bold"),
            bg="#f4f6f9", padx=15, pady=10
        )
        form_frame.pack(fill="x", padx=15, pady=10)

        
        tk.Label(form_frame, text="Well Type:", bg="#f4f6f9").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.well_type_var = tk.StringVar(value="Oil")
        type_combo = ttk.Combobox(
            form_frame, textvariable=self.well_type_var,
            values=["Oil", "Gas"], state="readonly", width=15
        )
        type_combo.grid(row=0, column=1, padx=5, pady=5)
        type_combo.bind("<<ComboboxSelected>>", self._toggle_water_cut)


        self.id_var = tk.StringVar()
        self.name_var = tk.StringVar()
        self.depth_var = tk.StringVar()
        self.pressure_var = tk.StringVar()
        self.opex_var = tk.StringVar()
        self.prod_var = tk.StringVar()
        self.water_cut_var = tk.StringVar()

        fields = [
            ("Well ID:", self.id_var, 0, 2),
            ("Well Name:", self.name_var, 0, 4),
            ("Depth (ft):", self.depth_var, 0, 6),
            ("Pressure (psi):", self.pressure_var, 1, 0),
            ("Daily OPEX ($):", self.opex_var, 1, 2),
            ("Production (bbl/MCF):", self.prod_var, 1, 4),
        ]

        for label_text, var, r, c in fields:
            tk.Label(form_frame, text=label_text, bg="#f4f6f9").grid(row=r, column=c, sticky="w", padx=5, pady=5)
            tk.Entry(form_frame, textvariable=var, width=18).grid(row=r, column=c + 1, padx=5, pady=5)

        
        tk.Label(form_frame, text="Water Cut (%):", bg="#f4f6f9").grid(row=1, column=6, sticky="w", padx=5, pady=5)
        self.water_cut_entry = tk.Entry(form_frame, textvariable=self.water_cut_var, width=18)
        self.water_cut_entry.grid(row=1, column=7, padx=5, pady=5)

    def _toggle_water_cut(self, event=None):
        if self.well_type_var.get() == "Gas":
            self.water_cut_var.set("0")
            self.water_cut_entry.config(state="disabled")
        else:
            self.water_cut_entry.config(state="normal")

    def _build_search_and_actions(self):
        mid_frame = tk.Frame(self.root, bg="#f4f6f9", padx=15)
        mid_frame.pack(fill="x", pady=5)

      
        tk.Button(mid_frame, text="Add Well", bg="#16a34a", fg="white", width=13, command=self.add_well).pack(side="left", padx=4)
        tk.Button(mid_frame, text="Update Well", bg="#d97706", fg="white", width=13, command=self.update_well).pack(side="left", padx=4)
        tk.Button(mid_frame, text="Delete Well", bg="#dc2626", fg="white", width=13, command=self.delete_well).pack(side="left", padx=4)
        tk.Button(mid_frame, text="Clear Form", bg="#64748b", fg="white", width=11, command=self.clear_form).pack(side="left", padx=4)
        tk.Button(mid_frame, text="6-Month Forecast", bg="#7c3aed", fg="white", width=16, command=self.show_forecast).pack(side="left", padx=12)

   
        search_frame = tk.Frame(mid_frame, bg="#f4f6f9")
        search_frame.pack(side="right")

        self.search_var = tk.StringVar()
        tk.Entry(search_frame, textvariable=self.search_var, width=20).pack(side="left", padx=4)
        tk.Button(search_frame, text="Search", bg="#0f172a", fg="white", command=self.search_well).pack(side="left", padx=2)
        tk.Button(search_frame, text="Show All", command=self.refresh_table).pack(side="left", padx=2)

    def _build_table(self):
        table_frame = tk.Frame(self.root, padx=15, pady=10, bg="#f4f6f9")
        table_frame.pack(fill="both", expand=True)

        columns = ("id", "name", "type", "depth", "pressure", "opex", "boe", "profit", "status")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=14)

        headers = {
            "id": ("ID", 70),
            "name": ("Well Name", 120),
            "type": ("Type", 70),
            "depth": ("Depth (ft)", 90),
            "pressure": ("Pressure (psi)", 100),
            "opex": ("OPEX ($)", 95),
            "boe": ("Daily BOE", 95),
            "profit": ("Daily Profit ($)", 115),
            "status": ("Current Status", 220),
        }

        for col, (text, width) in headers.items():
            self.tree.heading(col, text=text)
            self.tree.column(col, width=width, anchor="center")

        self.tree.pack(side="left", fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self._on_row_select)

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side="right", fill="y")

       
        self.summary_label = tk.Label(
            self.root, text="", font=("Arial", 11, "bold"),
            bg="#e2e8f0", fg="#0f172a", pady=8
        )
        self.summary_label.pack(fill="x")

    def _get_prices(self):
        try:
            oil_p = float(self.oil_price_var.get())
            gas_p = float(self.gas_price_var.get())
            if oil_p < 0 or gas_p < 0:
                raise ValueError
            return oil_p, gas_p
        except ValueError:
            messagebox.showerror("Input Error", "Please enter valid non-negative numbers for Oil and Gas prices.")
            return None, None

    def _create_well_from_form(self):
        w_id = self.id_var.get().strip()
        name = self.name_var.get().strip()
        if not w_id or not name:
            raise ValueError("Well ID and Name are required.")

        depth = float(self.depth_var.get())
        pressure = float(self.pressure_var.get())
        opex = float(self.opex_var.get())
        prod = float(self.prod_var.get())

        if depth <= 0 or pressure < 0 or opex < 0 or prod < 0:
            raise ValueError("Depth must be > 0, and Pressure, OPEX, and Production cannot be negative.")

        if self.well_type_var.get() == "Oil":
            water_cut = float(self.water_cut_var.get())
            if not (0 <= water_cut <= 100):
                raise ValueError("Water Cut must be between 0% and 100%.")
            return OilWell(w_id, name, depth, pressure, opex, prod, water_cut)
        else:
            return GasWell(w_id, name, depth, pressure, opex, prod)

    def add_well(self):
        try:
            well = self._create_well_from_form()
            self.manager.add_well(well)
            self.refresh_table()
            self.clear_form()
            messagebox.showinfo("Success", f"Well {well.get_id()} added successfully.")
        except ValueError as e:
            messagebox.showerror("Error", str(e))

    def update_well(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Selection Required", "Select a well from the table to update.")
            return
        try:
            old_id = self.tree.item(selected[0])["values"][0]
            updated_well = self._create_well_from_form()
            if self.manager.update_well(old_id, updated_well):
                self.refresh_table()
                messagebox.showinfo("Updated", f"Well {old_id} updated successfully.")
        except ValueError as e:
            messagebox.showerror("Error", str(e))

    def delete_well(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Selection Required", "Select a well from the table to delete.")
            return
        w_id = self.tree.item(selected[0])["values"][0]
        if messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete well {w_id}?"):
            self.manager.delete_well(w_id)
            self.refresh_table()
            self.clear_form()

    def search_well(self):
        query = self.search_var.get().strip()
        if not query:
            self.refresh_table()
            return
        found = self.manager.search_well(query)
        if found:
            self.refresh_table(wells_list=[found])
        else:
            messagebox.showinfo("Not Found", f"No well found matching '{query}'.")

    def refresh_table(self, wells_list=None):
        oil_p, gas_p = self._get_prices()
        if oil_p is None:
            return

        for row in self.tree.get_children():
            self.tree.delete(row)

        target_wells = wells_list if wells_list is not None else self.manager.wells

        for w in target_wells:
            w_type = "Oil" if isinstance(w, OilWell) else "Gas"
            self.tree.insert("", "end", values=(
                w.get_id(),
                w.get_name(),
                w_type,
                w.get_depth(),
                w.get_pressure(),
                w.get_opex(),
                w.calculate_boe(),
                w.calculate_daily_profit(oil_p, gas_p),
                w.current_status()
            ))

        total_boe = self.manager.get_total_boe()
        total_profit = self.manager.get_total_profit(oil_p, gas_p)
        self.summary_label.config(
            text=f"Total Wells: {len(self.manager.wells)}   |   Total Field BOE: {total_boe} bbl/day   |   Total Daily Profit: ${total_profit:,.2f}"
        )

    def _on_row_select(self, event):
        selected = self.tree.selection()
        if not selected:
            return
        w_id = self.tree.item(selected[0])["values"][0]
        well = self.manager.search_well(w_id)
        if not well:
            return

        self.id_var.set(well.get_id())
        self.name_var.set(well.get_name())
        self.depth_var.set(well.get_depth())
        self.pressure_var.set(well.get_pressure())
        self.opex_var.set(well.get_opex())

        if isinstance(well, OilWell):
            self.well_type_var.set("Oil")
            self._toggle_water_cut()
            self.prod_var.set(well.daily_barrels)
            self.water_cut_var.set(well.water_cut)
        else:
            self.well_type_var.set("Gas")
            self._toggle_water_cut()
            self.prod_var.set(well.daily_mcf)

    def clear_form(self):
        for var in [self.id_var, self.name_var, self.depth_var, self.pressure_var,
                    self.opex_var, self.prod_var, self.water_cut_var]:
            var.set("")
        self.well_type_var.set("Oil")
        self._toggle_water_cut()

    def show_forecast(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Selection Required", "Select a well from the table to view its forecast.")
            return

        oil_p, gas_p = self._get_prices()
        if oil_p is None:
            return

        w_id = self.tree.item(selected[0])["values"][0]
        well = self.manager.search_well(w_id)

        monthly_boe = self.engine.forecast_production(well, months=6)
        six_month_profit = self.engine.forecast_total_profit(well, 6, oil_p, gas_p)
        break_even = self.engine.calculate_break_even_price(well)


        popup = tk.Toplevel(self.root)
        popup.title(f"6-Month Forecast - {well.get_name()} ({well.get_id()})")
        popup.geometry("420x360")
        popup.configure(bg="#ffffff", padx=20, pady=15)

        tk.Label(
            popup, text=f"Forecast Report: {well.get_name()}",
            font=("Arial", 12, "bold"), bg="#ffffff", fg="#1e293b"
        ).pack(pady=(0, 10))

        tk.Label(
            popup,
            text=f"Break-Even Price: ${break_even} / BOE\nEstimated 6-Month Cumulative Profit: ${six_month_profit:,.2f}",
            font=("Arial", 10, "bold"), bg="#f1f5f9", fg="#0f172a", padx=10, pady=8
        ).pack(fill="x", pady=5)

        tk.Label(
            popup, text="Monthly Production Decline (5% / month):",
            font=("Arial", 10, "bold"), bg="#ffffff"
        ).pack(anchor="w", pady=(10, 5))

        for month, boe in monthly_boe:
            tk.Label(
                popup, text=f"Month {month}:   {boe} BOE / day",
                font=("Arial", 10), bg="#ffffff"
            ).pack(anchor="w", padx=15)


if __name__ == "__main__":
    root = tk.Tk()
    app = PetroleumApp(root)
    root.mainloop()
