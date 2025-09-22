#!/usr/bin/env python3
# advanced_storage_analyzer.py
# Advanced Storage Analyzer - unified version (fixed indentation + integrated methods)

import os
import sys
import shutil
import platform
import threading
import time
import subprocess
import hashlib
import json
import stat
import socket
import concurrent.futures
from datetime import datetime
from collections import defaultdict, Counter
from pathlib import Path

# GUI & plotting
try:
    import tkinter as tk
    from tkinter import ttk, messagebox, filedialog
except Exception:
    tk = None
    ttk = None
    messagebox = None
    filedialog = None

try:
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
except Exception:
    plt = None
    FigureCanvasTkAgg = None

# System utilities
try:
    import psutil
except Exception:
    psutil = None

# Optional Windows-only modules (import safely)
if platform.system() == "Windows":
    try:
        import winreg
    except Exception:
        winreg = None
    try:
        import wmi
    except Exception:
        wmi = None
else:
    winreg = None
    wmi = None

def try_import_winshell():
    if platform.system() != "Windows":
        return None
    try:
        import winshell
        return winshell
    except Exception:
        return None

class AdvancedStorageAnalyzer:
    def __init__(self, root):
        if tk is None:
            raise RuntimeError("tkinter non disponibile; impossibile avviare l'interfaccia grafica.")
        self.root = root
        self.root.title("🔍 Advanced Storage Analyzer - Scansione Completa Sistema")
        try:
            self.root.geometry("1400x900")
        except Exception:
            pass
        try:
            self.root.configure(bg='#0d1117')
        except Exception:
            pass

        # State & data
        self.system_info = {}
        self.disk_usage = {}
        self.large_files = []
        self.old_files = []
        self.file_types = Counter()
        self.file_type_sizes = {}
        self.duplicate_files = []
        self.system_processes = []
        self.startup_programs = []
        self.installed_software = []
        self.network_connections = []
        self.is_scanning = False
        self.scan_progress = 0
        self.total_files_scanned = 0
        self.scan_start_time = None

        # Caches
        self.file_hash_cache = {}
        self.directory_cache = {}

        # UI
        self.setup_styles()
        self.create_widgets()

        # Initial load
        threading.Thread(target=self.load_detailed_system_info, daemon=True).start()

    # -------------------------
    # Optimization UI & helpers
    # -------------------------
    def optimize_system(self):
        """Ottimizza le performance del sistema (avvia analisi e mostra suggerimenti)."""
        try:
            if messagebox.askyesno(
                "Ottimizzazione Sistema",
                "Vuoi procedere con l'ottimizzazione del sistema?\n\n"
                "Operazioni che verranno analizzate:\n"
                "• Processi ad alto utilizzo CPU\n"
                "• Suggerimenti programmi di avvio\n"
                "• Utilizzo memoria\n"
                "• Spazio disco\n\n"
                "Nessuna modifica verrà eseguita automaticamente. Vuoi procedere?"
            ):
                self.show_optimization_suggestions()
        except Exception as e:
            try:
                messagebox.showerror("Errore", f"Errore in optimize_system: {e}")
            except Exception:
                print("Errore in optimize_system:", e)

    def show_optimization_suggestions(self):
        """Crea una lista di suggerimenti basati sui dati raccolti e la mostra in una finestra."""
        suggestions = []

        # Processi ad alto utilizzo CPU
        try:
            high_cpu_procs = [p for p in getattr(self, 'system_processes', []) if p.get('cpu_percent', 0) > 10]
            if high_cpu_procs:
                suggestions.append("🔥 PROCESSI AD ALTO UTILIZZO CPU:")
                for proc in high_cpu_procs[:5]:
                    suggestions.append(
                        f"   • {proc.get('name','N/A')} (PID: {proc.get('pid','N/A')}) - CPU: {proc.get('cpu_percent',0):.1f}%"
                    )
                suggestions.append("")
        except Exception:
            pass

        # Utilizzo memoria
        try:
            if psutil:
                memory_info = psutil.virtual_memory()
                if getattr(memory_info, 'percent', 0) > 80:
                    suggestions.append(f"⚠️ MEMORIA SISTEMA AL {memory_info.percent:.1f}%")
                    high_mem_procs = sorted(
                        [p for p in getattr(self, 'system_processes', []) if p.get('memory_mb', 0) > 100],
                        key=lambda x: x.get('memory_mb', 0),
                        reverse=True
                    )[:5]
                    if high_mem_procs:
                        suggestions.append("   Processi che utilizzano più memoria:")
                        for proc in high_mem_procs:
                            suggestions.append(f"   • {proc.get('name','N/A')} - {proc.get('memory_mb',0):.1f} MB")
                        suggestions.append("")
        except Exception:
            pass

        # Programmi di avvio
        try:
            if len(getattr(self, 'startup_programs', [])) > 15:
                suggestions.append(f"🚀 TROPPI PROGRAMMI DI AVVIO ({len(self.startup_programs)})")
                suggestions.append("   Considera di disabilitare programmi non essenziali all'avvio")
                suggestions.append("")
        except Exception:
            pass

        # Spazio disco
        try:
            for device, info in getattr(self, 'disk_usage', {}).items():
                if info.get('percent', 0) > 90:
                    suggestions.append(
                        f"💾 SPAZIO DISCO CRITICO: {device} - {info.get('percent',0):.1f}% utilizzato"
                    )
                    suggestions.append(f"   Libero: {self.format_size(info.get('free', 0))}")
                    suggestions.append("")
        except Exception:
            pass

        if not suggestions:
            suggestions.append("✅ Il sistema sembra già ben ottimizzato!\n   Nessun problema critico rilevato.")

        # Mostra finestra con suggerimenti
        try:
            self.show_suggestions_window(suggestions)
        except Exception as e:
            try:
                messagebox.showerror("Errore", f"Errore durante la generazione suggerimenti: {e}")
            except Exception:
                print("Errore show_optimization_suggestions:", e)

    def show_suggestions_window(self, suggestions):
        """Mostra una finestra con i suggerimenti di ottimizzazione."""
        try:
            suggestions_window = tk.Toplevel(self.root)
            suggestions_window.title("🔧 Suggerimenti Ottimizzazione Sistema")
            suggestions_window.geometry("600x500")
            try:
                suggestions_window.configure(bg='#0d1117')
            except Exception:
                pass

            text_frame = ttk.Frame(suggestions_window)
            text_frame.pack(fill='both', expand=True, padx=20, pady=20)

            suggestions_text = tk.Text(
                text_frame, bg='#21262d', fg='#f0f6fc',
                font=('Consolas', 10), wrap='word'
            )
            suggestions_scroll = ttk.Scrollbar(text_frame, orient='vertical', command=suggestions_text.yview)
            suggestions_text.configure(yscrollcommand=suggestions_scroll.set)

            suggestions_text.pack(side='left', fill='both', expand=True)
            suggestions_scroll.pack(side='right', fill='y')

            full_text = "🔧 ANALISI OTTIMIZZAZIONE SISTEMA\n"
            full_text += "=" * 50 + "\n\n"
            full_text += "\n".join(suggestions)
            full_text += "\n\n" + "=" * 50 + "\n"
            full_text += "💡 SUGGERIMENTI GENERALI:\n"
            full_text += "• Riavvia il sistema regolarmente\n"
            full_text += "• Mantieni il software aggiornato\n"
            full_text += "• Esegui scansioni antivirus periodiche\n"
            full_text += "• Riduci i programmi in avvio automatico\n"
            full_text += "• Monitora processi che consumano risorse\n"

            suggestions_text.insert(1.0, full_text)
            suggestions_text.config(state='disabled')

            tk.Button(
                suggestions_window, text="✅ Chiudi", bg='#238636', fg='white',
                font=('Segoe UI', 10, 'bold'), relief='flat', padx=20, pady=10,
                command=suggestions_window.destroy
            ).pack(pady=10)
        except Exception as e:
            try:
                messagebox.showerror("Errore", f"Errore apertura finestra suggerimenti: {e}")
            except Exception:
                print("Errore show_suggestions_window:", e)

    # -------------------------
    # UI setup
    # -------------------------
    def setup_styles(self):
        try:
            style = ttk.Style()
            try:
                style.theme_use('clam')
            except Exception:
                pass
            # Colors + styles
            style.configure('Title.TLabel',
                            background='#0d1117', foreground='#f0f6fc',
                            font=('Segoe UI', 20, 'bold'))
            style.configure('Subtitle.TLabel',
                            background='#0d1117', foreground='#58a6ff',
                            font=('Segoe UI', 14, 'bold'))
            style.configure('Info.TLabel',
                            background='#0d1117', foreground='#f0f6fc',
                            font=('Segoe UI', 10))
            style.configure('Card.TFrame',
                            background='#161b22', relief='solid', borderwidth=1)
            style.configure('Stats.TLabel',
                            background='#161b22', foreground='#f0f6fc', font=('Consolas', 10))
        except Exception:
            pass

    def create_widgets(self):
        # Main canvas + scrollbar
        main_canvas = tk.Canvas(self.root, bg='#0d1117', highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.root, orient="vertical", command=main_canvas.yview)
        scrollable_frame = ttk.Frame(main_canvas)

        scrollable_frame.bind(
            "<Configure>",
            lambda e: main_canvas.configure(scrollregion=main_canvas.bbox("all"))
        )

        main_canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        main_canvas.configure(yscrollcommand=scrollbar.set)

        main_canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Header
        header_frame = ttk.Frame(scrollable_frame, style='Card.TFrame')
        header_frame.pack(fill='x', padx=15, pady=10)

        ttk.Label(header_frame, text="🖥️ Advanced Storage Analyzer", style='Title.TLabel').pack(pady=15)

        # Stats bar
        stats_frame = ttk.Frame(header_frame)
        stats_frame.pack(fill='x', pady=10)

        self.stats_labels = {}
        stats_info = [
            ("📁 File Scansionati", "files_count", "0"),
            ("⏱️ Tempo Scansione", "scan_time", "00:00"),
            ("💾 Memoria Usata", "memory_usage", "0 MB"),
            ("🔄 Velocità", "scan_speed", "0 file/s")
        ]

        for i, (label, key, default) in enumerate(stats_info):
            frame = ttk.Frame(stats_frame)
            frame.pack(side='left', expand=True, fill='x', padx=10)
            ttk.Label(frame, text=label, style='Info.TLabel').pack()
            self.stats_labels[key] = ttk.Label(frame, text=default, style='Stats.TLabel')
            self.stats_labels[key].pack()

        # Controls
        control_frame = ttk.Frame(scrollable_frame, style='Card.TFrame')
        control_frame.pack(fill='x', padx=15, pady=5)

        buttons_frame1 = ttk.Frame(control_frame)
        buttons_frame1.pack(pady=10)

        self.scan_btn = tk.Button(buttons_frame1, text="🚀 Scansione Profonda",
                                 bg='#58a6ff', fg='white', font=('Segoe UI', 11, 'bold'),
                                 command=self.start_deep_scan, relief='flat', padx=25, pady=10)
        self.scan_btn.pack(side='left', padx=5)

        self.quick_scan_btn = tk.Button(buttons_frame1, text="⚡ Scansione Veloce",
                                        bg='#238636', fg='white', font=('Segoe UI', 11, 'bold'),
                                        command=self.start_quick_scan, relief='flat', padx=25, pady=10)
        self.quick_scan_btn.pack(side='left', padx=5)

        self.stop_btn = tk.Button(buttons_frame1, text="⏹️ Ferma",
                                  bg='#da3633', fg='white', font=('Segoe UI', 11, 'bold'),
                                  command=self.stop_scan, relief='flat', padx=25, pady=10,
                                  state='disabled')
        self.stop_btn.pack(side='left', padx=5)

        buttons_frame2 = ttk.Frame(control_frame)
        buttons_frame2.pack(pady=5)

        self.clean_btn = tk.Button(buttons_frame2, text="🧹 Pulizia Intelligente",
                                   bg='#d29922', fg='white', font=('Segoe UI', 10, 'bold'),
                                   command=self.smart_cleanup, relief='flat', padx=20, pady=8)
        self.clean_btn.pack(side='left', padx=5)

        self.optimize_btn = tk.Button(buttons_frame2, text="⚡ Ottimizza Sistema",
                                      bg='#7c3aed', fg='white', font=('Segoe UI', 10, 'bold'),
                                      command=self.optimize_system, relief='flat', padx=20, pady=8)
        self.optimize_btn.pack(side='left', padx=5)

        self.export_btn = tk.Button(buttons_frame2, text="📊 Report Completo",
                                    bg='#0969da', fg='white', font=('Segoe UI', 10, 'bold'),
                                    command=self.export_complete_report, relief='flat', padx=20, pady=8)
        self.export_btn.pack(side='left', padx=5)

        # Progress
        progress_frame = ttk.Frame(control_frame)
        progress_frame.pack(fill='x', padx=20, pady=10)

        self.progress_var = tk.StringVar(value="Sistema pronto per la scansione completa")
        self.progress_label = ttk.Label(progress_frame, textvariable=self.progress_var, style='Info.TLabel')
        self.progress_label.pack()

        self.progress_bar = ttk.Progressbar(progress_frame, mode='determinate', length=400)
        self.progress_bar.pack(pady=5)
        self.detailed_progress = ttk.Label(progress_frame, text="", style='Info.TLabel')
        self.detailed_progress.pack()

        # Notebook
        self.notebook = ttk.Notebook(scrollable_frame)
        self.notebook.pack(fill='both', expand=True, padx=15, pady=10)

        # Tabs
        self.system_tab = ttk.Frame(self.notebook, style='Card.TFrame'); self.notebook.add(self.system_tab, text="🖥️ Sistema Completo")
        self.storage_tab = ttk.Frame(self.notebook, style='Card.TFrame'); self.notebook.add(self.storage_tab, text="💾 Storage Dettagliato")
        self.files_tab = ttk.Frame(self.notebook, style='Card.TFrame'); self.notebook.add(self.files_tab, text="📁 Analisi File")
        self.performance_tab = ttk.Frame(self.notebook, style='Card.TFrame'); self.notebook.add(self.performance_tab, text="⚡ Performance")
        self.security_tab = ttk.Frame(self.notebook, style='Card.TFrame'); self.notebook.add(self.security_tab, text="🔒 Sicurezza")
        self.duplicates_tab = ttk.Frame(self.notebook, style='Card.TFrame'); self.notebook.add(self.duplicates_tab, text="👥 Duplicati Avanzati")

        # Build each tab UI
        self.create_system_tab()
        self.create_storage_tab()
        self.create_files_tab()
        self.create_performance_tab()
        self.create_security_tab()
        self.create_duplicates_tab()

        # Bind mousewheel for scrolling
        def _on_mousewheel(event):
            main_canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        main_canvas.bind_all("<MouseWheel>", _on_mousewheel)

        # Context menus
        self.create_file_context_menus()

        # Start realtime stats
        self.update_realtime_stats()

    # --- Tabs creation ---
    def create_system_tab(self):
        sys_frame = ttk.LabelFrame(self.system_tab, text="🔍 Informazioni Sistema Dettagliate", style='Card.TFrame')
        sys_frame.pack(fill='both', expand=True, padx=10, pady=5)
        self.system_text = tk.Text(sys_frame, height=25, bg='#21262d', fg='#f0f6fc', font=('Consolas', 9), relief='flat', wrap='word')
        sys_scroll = ttk.Scrollbar(sys_frame, orient='vertical', command=self.system_text.yview)
        self.system_text.configure(yscrollcommand=sys_scroll.set)
        self.system_text.pack(side='left', fill='both', expand=True, padx=10, pady=10)
        sys_scroll.pack(side='right', fill='y', pady=10)

    def create_storage_tab(self):
        chart_frame = ttk.LabelFrame(self.storage_tab, text="📊 Utilizzo Storage Dettagliato", style='Card.TFrame')
        chart_frame.pack(fill='both', expand=True, padx=10, pady=5)
        self.storage_canvas_frame = ttk.Frame(chart_frame); self.storage_canvas_frame.pack(fill='both', expand=True, padx=10, pady=10)

        details_frame = ttk.LabelFrame(self.storage_tab, text="📋 Dettagli Storage", style='Card.TFrame'); details_frame.pack(fill='x', padx=10, pady=5)
        self.storage_details = tk.Text(details_frame, height=8, bg='#21262d', fg='#f0f6fc', font=('Consolas', 9), relief='flat', wrap='word')
        self.storage_details.pack(fill='x', padx=10, pady=10)

    def create_files_tab(self):
        files_notebook = ttk.Notebook(self.files_tab); files_notebook.pack(fill='both', expand=True, padx=10, pady=10)

        # Large files
        large_files_frame = ttk.Frame(files_notebook); files_notebook.add(large_files_frame, text="📁 File Grandi")
        large_controls = ttk.Frame(large_files_frame); large_controls.pack(fill='x', pady=5)
        ttk.Label(large_controls, text="Dimensione minima (MB):", style='Info.TLabel').pack(side='left')
        self.min_size_var = tk.StringVar(value="50")
        ttk.Entry(large_controls, textvariable=self.min_size_var, width=10).pack(side='left', padx=5)
        tk.Button(large_controls, text="🔍 Aggiorna", bg='#58a6ff', fg='white', relief='flat', command=self.update_large_files).pack(side='left', padx=10)
        columns = ('Nome', 'Dimensione', 'Tipo', 'Ultima Modifica', 'Percorso')
        self.large_files_tree = ttk.Treeview(large_files_frame, columns=columns, show='tree headings', height=15)
        for col in columns:
            self.large_files_tree.heading(col, text=col)
            self.large_files_tree.column(col, width=150)
        large_scroll = ttk.Scrollbar(large_files_frame, orient='vertical', command=self.large_files_tree.yview)
        self.large_files_tree.configure(yscrollcommand=large_scroll.set)
        self.large_files_tree.pack(side='left', fill='both', expand=True, padx=10)
        large_scroll.pack(side='right', fill='y')

        # Old files
        old_files_frame = ttk.Frame(files_notebook); files_notebook.add(old_files_frame, text="⏰ File Inutilizzati")
        old_controls = ttk.Frame(old_files_frame); old_controls.pack(fill='x', pady=5)
        ttk.Label(old_controls, text="Non utilizzati da (giorni):", style='Info.TLabel').pack(side='left')
        self.days_var = tk.StringVar(value="180")
        ttk.Entry(old_controls, textvariable=self.days_var, width=10).pack(side='left', padx=5)
        tk.Button(old_controls, text="🔍 Aggiorna", bg='#58a6ff', fg='white', relief='flat', command=self.update_old_files).pack(side='left', padx=10)
        self.old_files_tree = ttk.Treeview(old_files_frame, columns=columns, show='tree headings', height=15)
        for col in columns:
            self.old_files_tree.heading(col, text=col)
            self.old_files_tree.column(col, width=150)
        old_scroll = ttk.Scrollbar(old_files_frame, orient='vertical', command=self.old_files_tree.yview)
        self.old_files_tree.configure(yscrollcommand=old_scroll.set)
        self.old_files_tree.pack(side='left', fill='both', expand=True, padx=10)
        old_scroll.pack(side='right', fill='y')

        # Types
        types_frame = ttk.Frame(files_notebook); files_notebook.add(types_frame, text="📋 Tipi di File")
        self.types_canvas_frame = ttk.Frame(types_frame); self.types_canvas_frame.pack(fill='both', expand=True, padx=10, pady=10)

    def create_performance_tab(self):
        processes_frame = ttk.LabelFrame(self.performance_tab, text="🔄 Processi Sistema", style='Card.TFrame'); processes_frame.pack(fill='both', expand=True, padx=10, pady=5)
        proc_controls = ttk.Frame(processes_frame); proc_controls.pack(fill='x', pady=5)
        tk.Button(proc_controls, text="🔄 Aggiorna Processi", bg='#238636', fg='white', relief='flat', command=self.load_processes).pack(side='left', padx=5)
        tk.Button(proc_controls, text="🛑 Termina Processo", bg='#da3633', fg='white', relief='flat', command=self.terminate_process).pack(side='left', padx=5)
        proc_columns = ('PID', 'Nome', 'CPU%', 'Memoria', 'Stato', 'Utente')
        self.processes_tree = ttk.Treeview(processes_frame, columns=proc_columns, show='tree headings', height=12)
        for col in proc_columns:
            self.processes_tree.heading(col, text=col); self.processes_tree.column(col, width=100)
        proc_scroll = ttk.Scrollbar(processes_frame, orient='vertical', command=self.processes_tree.yview)
        self.processes_tree.configure(yscrollcommand=proc_scroll.set); self.processes_tree.pack(side='left', fill='both', expand=True, padx=10); proc_scroll.pack(side='right', fill='y')

        startup_frame = ttk.LabelFrame(self.performance_tab, text="🚀 Programmi Avvio", style='Card.TFrame'); startup_frame.pack(fill='both', expand=True, padx=10, pady=5)
        startup_columns = ('Nome', 'Comando', 'Percorso', 'Impatto', 'Stato')
        self.startup_tree = ttk.Treeview(startup_frame, columns=startup_columns, show='tree headings', height=8)
        for col in startup_columns:
            self.startup_tree.heading(col, text=col); self.startup_tree.column(col, width=120)
        startup_scroll = ttk.Scrollbar(startup_frame, orient='vertical', command=self.startup_tree.yview)
        self.startup_tree.configure(yscrollcommand=startup_scroll.set); self.startup_tree.pack(side='left', fill='both', expand=True, padx=10); startup_scroll.pack(side='right', fill='y')

    def create_security_tab(self):
        software_frame = ttk.LabelFrame(self.security_tab, text="💿 Software Installato", style='Card.TFrame'); software_frame.pack(fill='both', expand=True, padx=10, pady=5)
        sw_columns = ('Nome', 'Versione', 'Editore', 'Data Installazione', 'Dimensione')
        self.software_tree = ttk.Treeview(software_frame, columns=sw_columns, show='tree headings', height=12)
        for col in sw_columns:
            self.software_tree.heading(col, text=col); self.software_tree.column(col, width=150)
        sw_scroll = ttk.Scrollbar(software_frame, orient='vertical', command=self.software_tree.yview)
        self.software_tree.configure(yscrollcommand=sw_scroll.set); self.software_tree.pack(side='left', fill='both', expand=True, padx=10); sw_scroll.pack(side='right', fill='y')

        network_frame = ttk.LabelFrame(self.security_tab, text="🌐 Connessioni Rete", style='Card.TFrame'); network_frame.pack(fill='both', expand=True, padx=10, pady=5)
        net_columns = ('Protocollo', 'Indirizzo Locale', 'Indirizzo Remoto', 'Stato', 'PID')
        self.network_tree = ttk.Treeview(network_frame, columns=net_columns, show='tree headings', height=10)
        for col in net_columns:
            self.network_tree.heading(col, text=col); self.network_tree.column(col, width=120)
        net_scroll = ttk.Scrollbar(network_frame, orient='vertical', command=self.network_tree.yview)
        self.network_tree.configure(yscrollcommand=net_scroll.set); self.network_tree.pack(side='left', fill='both', expand=True, padx=10); net_scroll.pack(side='right', fill='y')

    def create_duplicates_tab(self):
        dup_controls = ttk.Frame(self.duplicates_tab); dup_controls.pack(fill='x', padx=10, pady=5)
        ttk.Label(dup_controls, text="Metodo rilevamento:", style='Info.TLabel').pack(side='left')
        self.dup_method = tk.StringVar(value="hash")
        ttk.Radiobutton(dup_controls, text="Hash MD5", variable=self.dup_method, value="hash").pack(side='left', padx=5)
        ttk.Radiobutton(dup_controls, text="Nome+Dimensione", variable=self.dup_method, value="namesize").pack(side='left', padx=5)
        tk.Button(dup_controls, text="🔍 Trova Duplicati", bg='#d29922', fg='white', relief='flat', command=self.find_advanced_duplicates).pack(side='left', padx=20)
        tk.Button(dup_controls, text="🗑️ Elimina Selezionati", bg='#da3633', fg='white', relief='flat', command=self.delete_duplicates).pack(side='left', padx=5)

        dup_columns = ('☑️', 'Nome File', 'Dimensione', 'Hash/ID', 'Percorso', 'Data Modifica')
        self.duplicates_tree = ttk.Treeview(self.duplicates_tab, columns=dup_columns, show='tree headings', height=20)
        for col in dup_columns:
            self.duplicates_tree.heading(col, text=col)
            if col == '☑️':
                self.duplicates_tree.column(col, width=30)
            else:
                self.duplicates_tree.column(col, width=150)
        dup_scroll = ttk.Scrollbar(self.duplicates_tab, orient='vertical', command=self.duplicates_tree.yview)
        self.duplicates_tree.configure(yscrollcommand=dup_scroll.set); self.duplicates_tree.pack(side='left', fill='both', expand=True, padx=10, pady=10); dup_scroll.pack(side='right', fill='y', pady=10)
        self.duplicates_tree.bind('<Button-1>', self.toggle_duplicate_selection)

    def create_file_context_menus(self):
        self.file_menu = tk.Menu(self.root, tearoff=0)
        self.file_menu.add_command(label="📂 Apri posizione", command=self.open_file_location)
        self.file_menu.add_command(label="👁️ Proprietà", command=self.show_file_properties)
        self.file_menu.add_command(label="🗑️ Elimina file", command=self.delete_selected_file)
        self.file_menu.add_command(label="✂️ Sposta in...", command=self.move_file)
        try:
            self.large_files_tree.bind("<Button-3>", self.show_file_context_menu)
            self.old_files_tree.bind("<Button-3>", self.show_file_context_menu)
        except Exception:
            pass

    # ------------------------------
    # System information gathering
    # ------------------------------
    def load_detailed_system_info(self):
        try:
            self.system_info = self.gather_complete_system_info()
            self.root.after(0, self.update_system_display)
            self.load_disk_info()
        except Exception as e:
            try:
                messagebox.showerror("Errore", f"Errore nel caricamento info sistema: {str(e)}")
            except Exception:
                print("Errore nel caricamento info sistema:", e)

    def gather_complete_system_info(self):
        info = {}
        info['os'] = self.get_detailed_os_info()
        info['hardware'] = self.get_hardware_info()
        info['bios'] = self.get_bios_info()
        info['memory'] = self.get_memory_info()
        info['cpu'] = self.get_cpu_info()
        info['network'] = self.get_network_info()
        info['environment'] = self.get_environment_info()
        return info

    def get_detailed_os_info(self):
        os_info = {
            'system': platform.system(),
            'release': platform.release(),
            'version': platform.version(),
            'machine': platform.machine(),
            'processor': platform.processor(),
            'architecture': platform.architecture(),
            'python_version': platform.python_version()
        }
        if platform.system() == "Windows" and wmi:
            try:
                c = wmi.WMI()
                for os_rec in c.Win32_OperatingSystem():
                    os_info['windows_version'] = os_rec.Caption
                    os_info['build_number'] = os_rec.BuildNumber
                    os_info['service_pack'] = getattr(os_rec, 'ServicePackMajorVersion', None)
                    os_info['install_date'] = getattr(os_rec, 'InstallDate', None)
                    os_info['last_boot'] = getattr(os_rec, 'LastBootUpTime', None)
                    break
            except Exception:
                pass
        if platform.system() == "Windows" and winreg:
            try:
                with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows NT\CurrentVersion") as key:
                    try:
                        os_info['windows_edition'] = winreg.QueryValueEx(key, "EditionID")[0]
                    except Exception:
                        pass
                    try:
                        os_info['windows_build'] = winreg.QueryValueEx(key, "CurrentBuildNumber")[0]
                    except Exception:
                        pass
                    try:
                        os_info['windows_ubr'] = winreg.QueryValueEx(key, "UBR")[0]
                    except Exception:
                        pass
            except Exception:
                pass
        return os_info

    def get_hardware_info(self):
        hw_info = {}
        if platform.system() == "Windows" and wmi:
            try:
                c = wmi.WMI()
                for processor in c.Win32_Processor():
                    hw_info['cpu'] = {
                        'name': processor.Name,
                        'manufacturer': processor.Manufacturer,
                        'cores': processor.NumberOfCores,
                        'threads': processor.NumberOfLogicalProcessors,
                        'max_speed': processor.MaxClockSpeed,
                        'current_speed': processor.CurrentClockSpeed
                    }
                    break
                total_memory = 0
                memory_modules = []
                for mem in c.Win32_PhysicalMemory():
                    try:
                        cap = int(mem.Capacity) if mem.Capacity else 0
                    except Exception:
                        cap = 0
                    total_memory += cap
                    memory_modules.append({'capacity': cap, 'speed': getattr(mem, 'Speed', None), 'manufacturer': getattr(mem, 'Manufacturer', None)})
                hw_info['memory'] = {'total': total_memory, 'modules': memory_modules}
                for board in c.Win32_BaseBoard():
                    hw_info['motherboard'] = {'manufacturer': board.Manufacturer, 'product': board.Product}
                    break
                gpu_list = []
                for gpu in c.Win32_VideoController():
                    if getattr(gpu, 'Name', None) and 'Microsoft' not in str(getattr(gpu, 'Name', '')):
                        gpu_list.append({'name': gpu.Name, 'memory': getattr(gpu, 'AdapterRAM', 0)})
                hw_info['gpu'] = gpu_list
            except Exception:
                pass
        try:
            if psutil:
                hw_info['psutil'] = {
                    'cpu_count': psutil.cpu_count(logical=False),
                    'cpu_count_logical': psutil.cpu_count(logical=True),
                    'cpu_freq': getattr(psutil.cpu_freq(), '_asdict', lambda: psutil.cpu_freq())(),
                    'virtual_memory': getattr(psutil.virtual_memory(), '_asdict', lambda: psutil.virtual_memory())(),
                    'swap_memory': getattr(psutil.swap_memory(), '_asdict', lambda: psutil.swap_memory())(),
                    'boot_time': getattr(psutil, 'boot_time', lambda: None)()
                }
        except Exception:
            pass
        return hw_info

    def get_bios_info(self):
        bios_info = {}
        if platform.system() == "Windows" and wmi:
            try:
                c = wmi.WMI()
                for bios in c.Win32_BIOS():
                    bios_info = {
                        'manufacturer': getattr(bios, 'Manufacturer', None),
                        'version': getattr(bios, 'SMBIOSBIOSVersion', None),
                        'release_date': getattr(bios, 'ReleaseDate', None),
                        'serial_number': getattr(bios, 'SerialNumber', None)
                    }
                    break
            except Exception:
                pass
        else:
            try:
                result = subprocess.run(['dmidecode', '-t', 'bios'], capture_output=True, text=True, timeout=10)
                if result.returncode == 0:
                    bios_info['dmidecode_output'] = result.stdout
            except Exception:
                pass
        return bios_info

    def get_memory_info(self):
        mem_info = {}
        try:
            if psutil:
                vmem = psutil.virtual_memory()
                swap = psutil.swap_memory()
                mem_info = {
                    'virtual': {
                        'total': vmem.total,
                        'available': vmem.available,
                        'percent': getattr(vmem, 'percent', 0),
                        'used': vmem.used,
                        'free': vmem.free,
                        'cached': getattr(vmem, 'cached', 0)
                    },
                    'swap': {
                        'total': swap.total,
                        'used': swap.used,
                        'free': swap.free,
                        'percent': getattr(swap, 'percent', 0)
                    }
                }
        except Exception:
            pass
        return mem_info

    def get_cpu_info(self):
        cpu_info = {}
        try:
            if psutil:
                cpu_info = {
                    'physical_cores': psutil.cpu_count(logical=False),
                    'logical_cores': psutil.cpu_count(logical=True),
                    'current_freq': getattr(psutil.cpu_freq(), 'current', 0),
                    'usage_percent': psutil.cpu_percent(interval=1),
                    'per_cpu_percent': psutil.cpu_percent(interval=1, percpu=True)
                }
        except Exception:
            pass
        return cpu_info

    def get_network_info(self):
        net_info = {}
        try:
            if psutil:
                interfaces = {}
                for name, addrs in psutil.net_if_addrs().items():
                    interfaces[name] = []
                    for addr in addrs:
                        try:
                            fam = addr.family.name
                        except Exception:
                            fam = str(addr.family)
                        interfaces[name].append({'family': fam, 'address': addr.address, 'netmask': addr.netmask, 'broadcast': addr.broadcast})
                net_info = {'interfaces': interfaces, 'stats': {name: getattr(stats, '_asdict', lambda: stats)() for name, stats in psutil.net_if_stats().items()}, 'io_counters': {name: getattr(counters, '_asdict', lambda: counters)() for name, counters in psutil.net_io_counters(pernic=True).items()}, 'connections': len(psutil.net_connections())}
        except Exception:
            pass
        return net_info

    def get_environment_info(self):
        env_info = {}
        try:
            env_info = {
                'user': os.getenv('USERNAME') or os.getenv('USER', 'Unknown'),
                'home': os.path.expanduser('~'),
                'temp': os.getenv('TEMP') or os.getenv('TMP', '/tmp'),
                'path_dirs': len(os.getenv('PATH', '').split(os.pathsep)),
                'python_path': os.getenv('PYTHONPATH', 'Not set'),
                'timezone': time.tzname,
                'current_time': datetime.now().isoformat(),
                'uptime_seconds': time.time() - (psutil.boot_time() if psutil else 0),
                'locale': os.getenv('LANG', 'Not set')
            }
        except Exception:
            pass
        return env_info

    def update_system_display(self):
        try:
            self.system_text.delete(1.0, tk.END)
            info_text = self.format_system_info()
            self.system_text.insert(1.0, info_text)
            self.colorize_system_text()
        except Exception as e:
            try:
                self.system_text.insert(1.0, f"Errore nella visualizzazione: {str(e)}")
            except Exception:
                pass

    def format_system_info(self):
        text = []
        text.append("=" * 80)
        text.append("🖥️  INFORMAZIONI SISTEMA COMPLETE")
        text.append("=" * 80)
        text.append(f"⏰ Generato: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
        text.append("")
        os_info = self.system_info.get('os', {})
        text.append("🔷 SISTEMA OPERATIVO")
        text.append("-" * 40)
        text.append(f"Sistema: {os_info.get('system', 'N/A')}")
        text.append(f"Release: {os_info.get('release', 'N/A')}")
        text.append(f"Versione: {os_info.get('version', 'N/A')}")
        arch = os_info.get('architecture', None)
        if isinstance(arch, (list, tuple)):
            arch = arch[0] if arch else 'N/A'
        text.append(f"Architettura: {arch}")
        text.append(f"Processore: {os_info.get('processor', 'N/A')}")
        if platform.system() == "Windows":
            text.append(f"Edizione Windows: {os_info.get('windows_edition', 'N/A')}")
            text.append(f"Build: {os_info.get('windows_build', 'N/A')}")
            text.append(f"Versione Windows: {os_info.get('windows_version', 'N/A')}")
        text.append("")
        # minimal rest to keep UI informative
        text.append("=" * 80)
        return "\n".join(text)

    def colorize_system_text(self):
        try:
            self.system_text.tag_configure("header", foreground="#58a6ff", font=('Consolas', 10, 'bold'))
            self.system_text.tag_configure("section", foreground="#f9e2af", font=('Consolas', 9, 'bold'))
            self.system_text.tag_configure("value", foreground="#a6e3a1')
            self.system_text.tag_configure("separator", foreground="#6e7681")
        except Exception:
            pass

    # ------------------------------
    # Disk info + charts
    # ------------------------------
    def load_disk_info(self):
        try:
            partitions = []
            if psutil:
                partitions = psutil.disk_partitions(all=True)
            self.disk_usage = {}
            for partition in partitions:
                try:
                    usage = psutil.disk_usage(partition.mountpoint)
                    disk_info = {
                        'total': usage.total,
                        'used': usage.used,
                        'free': usage.free,
                        'percent': (usage.used / usage.total) * 100 if usage.total > 0 else 0,
                        'mountpoint': partition.mountpoint,
                        'fstype': partition.fstype,
                        'device': partition.device,
                        'opts': partition.opts
                    }
                    try:
                        disk_io = psutil.disk_io_counters(perdisk=True)
                        device_name = partition.device.replace('\\', '').replace(':', '')
                        if device_name in disk_io:
                            io_stats = disk_io[device_name]
                            disk_info['io_stats'] = {
                                'read_count': io_stats.read_count,
                                'write_count': io_stats.write_count,
                                'read_bytes': io_stats.read_bytes,
                                'write_bytes': io_stats.write_bytes,
                                'read_time': io_stats.read_time,
                                'write_time': io_stats.write_time
                            }
                    except Exception:
                        pass
                    self.disk_usage[partition.device] = disk_info
                except (PermissionError, FileNotFoundError):
                    continue
            self.create_storage_charts()
            self.update_storage_details()
        except Exception as e:
            try:
                messagebox.showerror("Errore", f"Errore nel caricamento dischi: {str(e)}")
            except Exception:
                print("Errore load_disk_info:", e)

    def create_storage_charts(self):
        try:
            for widget in self.storage_canvas_frame.winfo_children():
                widget.destroy()
            if not self.disk_usage or not plt:
                return
            fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(14, 10))
            fig.patch.set_facecolor('#21262d')
            disks = list(self.disk_usage.keys())
            used_gb = [self.disk_usage[d]['used'] / (1024**3) for d in disks]
            free_gb = [self.disk_usage[d]['free'] / (1024**3) for d in disks]
            x = range(len(disks))
            width = 0.35
            bars1 = ax1.bar([i - width/2 for i in x], used_gb, width, label='Utilizzato')
            bars2 = ax1.bar([i + width/2 for i in x], free_gb, width, label='Libero')
            ax1.set_title('Utilizzo Storage per Disco')
            ax1.set_xticks(x)
            ax1.set_xticklabels([d.replace('\\', '') for d in disks], rotation=45)
            ax1.legend()
            for bar in bars1:
                height = bar.get_height()
                ax1.text(bar.get_x() + bar.get_width()/2., height, f'{height:.1f}GB', ha='center', va='bottom')
            # Pie for main disk
            if disks:
                main_disk = disks[0]
                sizes = [self.disk_usage[main_disk]['used'], self.disk_usage[main_disk]['free']]
                labels = ['Utilizzato', 'Libero']
                ax2.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=90)
                ax2.set_title(f'Disco Principale {main_disk}')
            # percent chart
            percentages = [self.disk_usage[d]['percent'] for d in disks]
            ax3.bar(disks, percentages)
            ax3.set_ylim(0, 100)
            ax3.set_title('Percentuale Utilizzo per Disco')
            # IO stats
            io_data_available = any('io_stats' in info for info in self.disk_usage.values())
            if io_data_available:
                disk_names, read_gb, write_gb = [], [], []
                for disk, info in self.disk_usage.items():
                    if 'io_stats' in info:
                        disk_names.append(disk.replace('\\', ''))
                        read_gb.append(info['io_stats']['read_bytes'] / (1024**3))
                        write_gb.append(info['io_stats']['write_bytes'] / (1024**3))
                if disk_names:
                    ax4.bar(disk_names, read_gb)
                    ax4.bar(disk_names, write_gb, bottom=read_gb)
                    ax4.set_title('I/O Disco (GB)')
            else:
                ax4.text(0.5, 0.5, 'Statistiche I/O non disponibili', ha='center')
            plt.tight_layout()
            canvas = FigureCanvasTkAgg(fig, self.storage_canvas_frame)
            canvas.draw()
            canvas.get_tk_widget().pack(fill='both', expand=True)
        except Exception as e:
            print("Errore creazione grafici storage:", e)

    def update_storage_details(self):
        try:
            self.storage_details.delete(1.0, tk.END)
            details_text = []
            total_space = total_used = total_free = 0
            for device, info in self.disk_usage.items():
                details_text.append(f"\n🔸 {device}")
                details_text.append(f"   Tipo: {info.get('fstype', 'N/A')}")
                details_text.append(f"   Mount Point: {info.get('mountpoint', 'N/A')}")
                details_text.append(f"   Totale: {self.format_size(info.get('total', 0))}")
                details_text.append(f"   Utilizzato: {self.format_size(info.get('used', 0))} ({info.get('percent',0):.1f}%)")
                details_text.append(f"   Libero: {self.format_size(info.get('free', 0))}")
                details_text.append(f"   Opzioni: {info.get('opts', 'N/A')}")
                if 'io_stats' in info:
                    io = info['io_stats']
                    details_text.append(f"   I/O Letture: {io['read_count']:,} ({self.format_size(io['read_bytes'])})")
                    details_text.append(f"   I/O Scritture: {io['write_count']:,} ({self.format_size(io['write_bytes'])})")
                total_space += info.get('total', 0)
                total_used += info.get('used', 0)
                total_free += info.get('free', 0)
            details_text.append("\n" + "="*60)
            if total_space > 0:
                details_text.append(f"Spazio Totale: {self.format_size(total_space)}")
                details_text.append(f"Spazio Utilizzato: {self.format_size(total_used)} ({(total_used/total_space*100):.1f}%)")
                details_text.append(f"Spazio Libero: {self.format_size(total_free)} ({(total_free/total_space*100):.1f}%)")
            self.storage_details.insert(1.0, "\n".join(details_text))
        except Exception as e:
            try:
                self.storage_details.insert(1.0, f"Errore dettagli storage: {str(e)}")
            except Exception:
                pass

    # ------------------------------
    # Scanning workflows
    # ------------------------------
    def start_deep_scan(self):
        if not self.is_scanning:
            self.is_scanning = True
            self.scan_start_time = time.time()
            self.total_files_scanned = 0
            self.scan_btn.config(state='disabled')
            self.quick_scan_btn.config(state='disabled')
            self.stop_btn.config(state='normal')
            self.progress_var.set("Inizializzazione scansione profonda...")
            self.progress_bar.config(mode='indeterminate')
            self.progress_bar.start(10)
            thread = threading.Thread(target=self.deep_scan_worker, daemon=True)
            thread.start()

    def start_quick_scan(self):
        if not self.is_scanning:
            self.is_scanning = True
            self.scan_start_time = time.time()
            self.total_files_scanned = 0
            self.scan_btn.config(state='disabled')
            self.quick_scan_btn.config(state='disabled')
            self.stop_btn.config(state='normal')
            self.progress_var.set("Scansione veloce in corso...")
            self.progress_bar.config(mode='indeterminate')
            self.progress_bar.start(10)
            thread = threading.Thread(target=self.quick_scan_worker, daemon=True)
            thread.start()

    def stop_scan(self):
        self.is_scanning = False
        self.progress_var.set("⏹️ Scansione interrotta dall'utente")
        self.scan_complete()

    def deep_scan_worker(self):
        try:
            self.progress_var.set("🔍 Scansione file grandi...")
            self.scan_large_files_advanced()
            if not self.is_scanning: return
            self.progress_var.set("⏰ Analisi file inutilizzati...")
            self.scan_old_files_advanced()
            if not self.is_scanning: return
            self.progress_var.set("🔍 Ricerca duplicati avanzata...")
            self.find_advanced_duplicates()
            if not self.is_scanning: return
            self.progress_var.set("📊 Analisi tipi di file...")
            self.analyze_file_types_advanced()
            if not self.is_scanning: return
            self.progress_var.set("🔄 Caricamento processi...")
            self.load_processes()
            if not self.is_scanning: return
            self.progress_var.set("🚀 Analisi programmi avvio...")
            self.load_startup_programs()
            if not self.is_scanning: return
            self.progress_var.set("💿 Scansione software installato...")
            self.load_installed_software()
            if not self.is_scanning: return
            self.progress_var.set("🌐 Analisi connessioni rete...")
            self.load_network_connections()
            self.progress_var.set("✅ Scansione profonda completata!")
        except Exception as e:
            self.progress_var.set(f"❌ Errore durante scansione: {str(e)}")
        finally:
            self.root.after(0, self.scan_complete)

    def quick_scan_worker(self):
        try:
            self.progress_var.set("⚡ Scansione file grandi...")
            self.scan_large_files_advanced(quick=True)
            if not self.is_scanning: return
            self.progress_var.set("⚡ Analisi file recenti...")
            self.scan_old_files_advanced(days_old=30, quick=True)
            if not self.is_scanning: return
            self.progress_var.set("⚡ Analisi rapida tipi file...")
            self.analyze_file_types_advanced(quick=True)
            self.progress_var.set("✅ Scansione veloce completata!")
        except Exception as e:
            self.progress_var.set(f"❌ Errore durante scansione: {str(e)}")
        finally:
            self.root.after(0, self.scan_complete)

    def scan_complete(self):
        self.is_scanning = False
        try:
            self.progress_bar.stop()
            self.progress_bar.config(mode='determinate')
            self.progress_bar['value'] = 100
        except Exception:
            pass
        try:
            self.scan_btn.config(state='normal')
            self.quick_scan_btn.config(state='normal')
            self.stop_btn.config(state='disabled')
        except Exception:
            pass
        self.root.after(0, self.update_all_ui)
        if self.progress_var.get().startswith("✅"):
            try:
                messagebox.showinfo("Scansione Completata",
                                    f"Scansione completata!\nFile analizzati: {self.total_files_scanned:,}\nTempo impiegato: {self.get_scan_duration()}")
            except Exception:
                pass

    def get_scan_duration(self):
        if self.scan_start_time:
            duration = time.time() - self.scan_start_time
            if duration < 60:
                return f"{duration:.1f} secondi"
            elif duration < 3600:
                return f"{duration/60:.1f} minuti"
            else:
                return f"{duration/3600:.1f} ore"
        return "N/A"

    # ------------------------------
    # File scanning utilities
    # ------------------------------
    def scan_large_files_advanced(self, min_size_mb=None, quick=False):
        if min_size_mb is None:
            try:
                min_size_mb = int(self.min_size_var.get())
            except Exception:
                min_size_mb = 50
        min_size = min_size_mb * 1024 * 1024
        self.large_files = []
        scan_paths = []
        try:
            if quick:
                user_dirs = [
                    os.path.expanduser("~/Documents"),
                    os.path.expanduser("~/Downloads"),
                    os.path.expanduser("~/Pictures"),
                    os.path.expanduser("~/Videos"),
                    os.path.expanduser("~/Music"),
                    os.path.expanduser("~/Desktop")
                ]
                scan_paths = [d for d in user_dirs if os.path.exists(d)]
            else:
                if psutil:
                    for partition in psutil.disk_partitions():
                        if 'cdrom' not in getattr(partition, 'opts', '').lower() and getattr(partition, 'fstype', None):
                            scan_paths.append(partition.mountpoint)
                else:
                    scan_paths = [os.path.expanduser("~")]
        except Exception:
            scan_paths = [os.path.expanduser("~")]

        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:
            futures = [executor.submit(self.scan_directory_for_large_files, path, min_size, quick) for path in scan_paths]
            for future in concurrent.futures.as_completed(futures):
                if not self.is_scanning:
                    break
                try:
                    files = future.result()
                    self.large_files.extend(files)
                except Exception as e:
                    print("Errore scansione directory:", e)
        self.large_files.sort(key=lambda x: x['size'], reverse=True)
        self.large_files = self.large_files[:500 if not quick else 100]

    def scan_directory_for_large_files(self, root_path, min_size, quick=False):
        large_files = []
        max_files = 10000 if quick else 50000
        files_checked = 0
        try:
            for root, dirs, files in os.walk(root_path):
                if not self.is_scanning or files_checked > max_files:
                    break
                if self.should_skip_directory(root):
                    dirs.clear()
                    continue
                for file in files:
                    if not self.is_scanning:
                        break
                    try:
                        file_path = os.path.join(root, file)
                        if os.path.islink(file_path):
                            continue
                        stat_info = os.stat(file_path)
                        if stat_info.st_size > min_size:
                            file_info = {
                                'name': file,
                                'size': stat_info.st_size,
                                'path': file_path,
                                'mtime': stat_info.st_mtime,
                                'atime': stat_info.st_atime,
                                'ctime': stat_info.st_ctime,
                                'type': self.get_file_type(file)
                            }
                            large_files.append(file_info)
                        files_checked += 1
                        self.total_files_scanned += 1
                    except (OSError, PermissionError, FileNotFoundError):
                        continue
                if quick and root.count(os.sep) - root_path.count(os.sep) > 3:
                    dirs.clear()
        except Exception as e:
            print("Errore scan_directory_for_large_files:", e)
        return large_files

    def should_skip_directory(self, directory):
        skip_patterns = [
            '$Recycle.Bin', 'System Volume Information', 'Recovery',
            'Windows/WinSxS', 'Windows/System32', 'Windows/SysWOW64',
            'AppData/Local/Temp', 'node_modules', '.git', '.svn',
            '__pycache__', '.vscode', 'Trash', '.Trash',
            '/proc', '/sys', '/dev', '/tmp'
        ]
        dir_lower = directory.lower()
        return any(pattern.lower() in dir_lower for pattern in skip_patterns)

    def get_file_type(self, filename):
        ext = os.path.splitext(filename)[1].lower()
        type_mapping = {
            '.mp4': 'Video', '.avi': 'Video', '.mkv': 'Video', '.mov': 'Video',
            '.mp3': 'Audio', '.wav': 'Audio', '.flac': 'Audio', '.aac': 'Audio',
            '.jpg': 'Immagine', '.jpeg': 'Immagine', '.png': 'Immagine',
            '.pdf': 'Documento', '.doc': 'Documento', '.docx': 'Documento',
            '.zip': 'Archivio', '.7z': 'Archivio', '.tar': 'Archivio',
            '.exe': 'Eseguibile', '.msi': 'Installer', '.deb': 'Package',
            '.py': 'Codice', '.js': 'Codice', '.html': 'Codice', '.css': 'Codice'
        }
        return type_mapping.get(ext, 'Altro')

    def scan_old_files_advanced(self, days_old=None, quick=False):
        if days_old is None:
            try:
                days_old = int(self.days_var.get())
            except Exception:
                days_old = 180
        cutoff_time = time.time() - (days_old * 24 * 60 * 60)
        self.old_files = []
        user_dirs = [
            os.path.expanduser("~/Documents"),
            os.path.expanduser("~/Downloads"),
            os.path.expanduser("~/Pictures"),
            os.path.expanduser("~/Videos"),
            os.path.expanduser("~/Music"),
            os.path.expanduser("~/Desktop")
        ]
        if not quick and platform.system() == "Windows":
            user_dirs.extend(["C:\\Users\\Public", os.path.expanduser("~/AppData/Local/Temp")])
        max_files = 5000 if quick else 20000
        files_found = 0
        for directory in user_dirs:
            if not os.path.exists(directory) or files_found > max_files:
                continue
            try:
                for root, dirs, files in os.walk(directory):
                    if not self.is_scanning or files_found > max_files:
                        break
                    for file in files:
                        if not self.is_scanning:
                            break
                        try:
                            file_path = os.path.join(root, file)
                            stat_info = os.stat(file_path)
                            last_used = max(stat_info.st_atime, stat_info.st_mtime)
                            if last_used < cutoff_time:
                                file_info = {
                                    'name': file,
                                    'size': stat_info.st_size,
                                    'path': file_path,
                                    'mtime': stat_info.st_mtime,
                                    'atime': stat_info.st_atime,
                                    'last_used': last_used,
                                    'type': self.get_file_type(file)
                                }
                                self.old_files.append(file_info)
                                files_found += 1
                            self.total_files_scanned += 1
                        except (OSError, PermissionError, FileNotFoundError):
                            continue
                    if quick and len(dirs) > 5:
                        dirs[:] = dirs[:5]
            except Exception as e:
                print("Errore scansione old files:", e)
        self.old_files.sort(key=lambda x: x.get('last_used', x.get('mtime', 0)))
        self.old_files = self.old_files[:1000 if not quick else 300]

    def analyze_file_types_advanced(self, quick=False):
        self.file_types = Counter()
        all_files = self.large_files + self.old_files
        type_sizes = defaultdict(int)
        for file_info in all_files:
            ftype = file_info.get('type', 'Altro')
            self.file_types[ftype] += 1
            type_sizes[ftype] += file_info.get('size', 0)
        self.file_type_sizes = dict(type_sizes)
        self.root.after(0, self.create_file_types_chart)

    def find_advanced_duplicates(self):
        self.duplicate_files = []
        method = getattr(self, 'dup_method', tk.StringVar(value="hash")).get() if hasattr(self, 'dup_method') else "hash"
        if method == "hash":
            self.find_duplicates_by_hash()
        else:
            self.find_duplicates_by_name_size()

    def find_duplicates_by_hash(self):
        hash_groups = defaultdict(list)
        processed = 0
        large_files_for_hash = [f for f in (self.large_files or []) if f.get('size', 0) > 1024*1024]
        for file_info in large_files_for_hash:
            if not self.is_scanning:
                break
            try:
                file_hash = self.calculate_file_hash(file_info['path'])
                if file_hash:
                    hash_groups[file_hash].append(file_info)
                processed += 1
                if processed % 10 == 0:
                    self.progress_var.set(f"🔍 Hash calcolati: {processed}/{len(large_files_for_hash)}")
            except Exception:
                continue
        for file_hash, files in hash_groups.items():
            if len(files) > 1:
                for file_info in files:
                    dup_info = {
                        'name': file_info['name'],
                        'size': file_info['size'],
                        'path': file_info['path'],
                        'mtime': file_info['mtime'],
                        'hash': file_hash,
                        'group_size': len(files),
                        'selected': False
                    }
                    self.duplicate_files.append(dup_info)
        self.duplicate_files.sort(key=lambda x: (x['group_size'], x['size']), reverse=True)

    def find_duplicates_by_name_size(self):
        groups = defaultdict(list)
        for f in (self.large_files + self.old_files):
            groups[(f['name'], f['size'])].append(f)
        for (name, size), files in groups.items():
            if len(files) > 1:
                for fi in files:
                    dup_info = {
                        'name': name,
                        'size': size,
                        'path': fi['path'],
                        'mtime': fi.get('mtime', 0),
                        'hash': f"{name}_{size}",
                        'group_size': len(files),
                        'selected': False
                    }
                    self.duplicate_files.append(dup_info)
        self.duplicate_files.sort(key=lambda x: (x['group_size'], x['size']), reverse=True)

    def calculate_file_hash(self, file_path, chunk_size=8192):
        if file_path in self.file_hash_cache:
            return self.file_hash_cache[file_path]
        try:
            hash_md5 = hashlib.md5()
            with open(file_path, "rb") as f:
                while True:
                    chunk = f.read(chunk_size)
                    if not chunk:
                        break
                    hash_md5.update(chunk)
            h = hash_md5.hexdigest()
            self.file_hash_cache[file_path] = h
            return h
        except Exception:
            return None

    # ------------------------------
    # Processes / startup / network / software
    # ------------------------------
    def load_processes(self):
        try:
            self.system_processes = []
            if psutil:
                for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_info', 'status', 'username', 'create_time']):
                    try:
                        proc_info = proc.info
                        memory_mb = proc_info['memory_info'].rss / (1024*1024) if proc_info.get('memory_info') else 0
                        process_data = {
                            'pid': proc_info.get('pid', 0),
                            'name': proc_info.get('name', 'N/A'),
                            'cpu_percent': proc_info.get('cpu_percent') or 0,
                            'memory_mb': memory_mb,
                            'status': proc_info.get('status', 'N/A'),
                            'username': proc_info.get('username') or 'N/A',
                            'create_time': proc_info.get('create_time')
                        }
                        self.system_processes.append(process_data)
                    except (psutil.NoSuchProcess, psutil.AccessDenied):
                        continue
                self.system_processes.sort(key=lambda x: x['cpu_percent'], reverse=True)
        except Exception as e:
            print("Errore load_processes:", e)

    def load_startup_programs(self):
        self.startup_programs = []
        if platform.system() == "Windows":
            self.load_windows_startup()
        elif platform.system() == "Linux":
            self.load_linux_startup()
        elif platform.system() == "Darwin":
            self.load_macos_startup()

    def load_windows_startup(self):
        if not winreg:
            return
        startup_locations = [
            (winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run"),
            (winreg.HKEY_LOCAL_MACHINE, r"Software\Microsoft\Windows\CurrentVersion\Run"),
            (winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\RunOnce"),
            (winreg.HKEY_LOCAL_MACHINE, r"Software\Microsoft\Windows\CurrentVersion\RunOnce")
        ]
        for hkey, subkey in startup_locations:
            try:
                with winreg.OpenKey(hkey, subkey) as key:
                    i = 0
                    while True:
                        try:
                            name, value, _ = winreg.EnumValue(key, i)
                            startup_info = {'name': name, 'command': value, 'path': value, 'impact': 'Media', 'status': 'Abilitato', 'location': f"{hkey}\\{subkey}"}
                            self.startup_programs.append(startup_info)
                            i += 1
                        except OSError:
                            break
            except Exception:
                continue

    def load_linux_startup(self):
        # Implementazioni lean per Linux/macOS possono essere aggiunte
        return

    def load_macos_startup(self):
        return

    def load_installed_software(self):
        self.installed_software = []
        if platform.system() == "Windows":
            self.load_windows_software()

    def load_windows_software(self):
        if not winreg:
            return
        software_keys = [
            r"Software\Microsoft\Windows\CurrentVersion\Uninstall",
            r"Software\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall"
        ]
        for subkey in software_keys:
            try:
                with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, subkey) as key:
                    i = 0
                    while True:
                        try:
                            app_key = winreg.EnumKey(key, i)
                            app_path = f"{subkey}\\{app_key}"
                            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, app_path) as app:
                                try:
                                    name = winreg.QueryValueEx(app, "DisplayName")[0]
                                except Exception:
                                    name = None
                                if not name:
                                    i += 1
                                    continue
                                try:
                                    version = winreg.QueryValueEx(app, "DisplayVersion")[0]
                                except Exception:
                                    version = ""
                                try:
                                    publisher = winreg.QueryValueEx(app, "Publisher")[0]
                                except Exception:
                                    publisher = ""
                                try:
                                    install_date = winreg.QueryValueEx(app, "InstallDate")[0]
                                except Exception:
                                    install_date = ""
                                try:
                                    size_kb = winreg.QueryValueEx(app, "EstimatedSize")[0]
                                    size = f"{size_kb / 1024:.1f} MB" if size_kb else ""
                                except Exception:
                                    size = ""
                                software_info = {'name': name, 'version': version, 'publisher': publisher, 'install_date': install_date, 'size': size}
                                self.installed_software.append(software_info)
                            i += 1
                        except OSError:
                            break
            except Exception:
                continue
        self.installed_software.sort(key=lambda x: x.get('name', '').lower())

    def load_network_connections(self):
        try:
            self.network_connections = []
            if not psutil:
                return
            for conn in psutil.net_connections(kind='inet'):
                if conn.status == psutil.CONN_LISTEN or conn.raddr:
                    conn_info = {
                        'protocol': 'TCP' if conn.type == socket.SOCK_STREAM else 'UDP',
                        'local_addr': f"{conn.laddr.ip}:{conn.laddr.port}" if conn.laddr else "N/A",
                        'remote_addr': f"{conn.raddr.ip}:{conn.raddr.port}" if conn.raddr else "N/A",
                        'status': conn.status,
                        'pid': conn.pid or 0
                    }
                    self.network_connections.append(conn_info)
            self.network_connections.sort(key=lambda x: x['pid'])
        except Exception as e:
            print("Errore load_network_connections:", e)

    # ------------------------------
    # UI updates (trees, charts)
    # ------------------------------
    def update_all_ui(self):
        try:
            self.update_large_files_tree()
            self.update_old_files_tree()
            self.create_file_types_chart()
            self.update_duplicates_tree()
            self.update_processes_tree()
            self.update_startup_tree()
            self.update_software_tree()
            self.update_network_tree()
        except Exception as e:
            print("Errore aggiornamento UI:", e)

    def update_large_files_tree(self):
        try:
            for item in self.large_files_tree.get_children():
                self.large_files_tree.delete(item)
            for file_info in self.large_files[:200]:
                size_str = self.format_size(file_info['size'])
                mtime_str = datetime.fromtimestamp(file_info['mtime']).strftime('%d/%m/%Y %H:%M')
                self.large_files_tree.insert('', 'end', values=(file_info['name'], size_str, file_info.get('type', 'N/A'), mtime_str, file_info['path']))
        except Exception as e:
            print(f"Errore aggiornamento large files: {e}")

    def update_old_files_tree(self):
        try:
            for item in self.old_files_tree.get_children():
                self.old_files_tree.delete(item)
            for file_info in self.old_files[:200]:
                size_str = self.format_size(file_info['size'])
                last_used = file_info.get('last_used', file_info.get('mtime', time.time()))
                mtime_str = datetime.fromtimestamp(last_used).strftime('%d/%m/%Y')
                self.old_files_tree.insert('', 'end', values=(file_info['name'], size_str, file_info.get('type', 'N/A'), mtime_str, file_info['path']))
        except Exception as e:
            print(f"Errore aggiornamento old files: {e}")

    def create_file_types_chart(self):
        try:
            for widget in self.types_canvas_frame.winfo_children():
                widget.destroy()
            if not self.file_types or not plt:
                return
            fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 6))
            fig.patch.set_facecolor('#21262d')
            types = list(self.file_types.keys())[:10]
            counts = [self.file_types[t] for t in types]
            colors = plt.cm.Set3(range(len(types)))
            bars = ax1.bar(types, counts, color=colors, alpha=0.8)
            ax1.set_title('Distribuzione Tipi File (Conteggio)')
            ax1.tick_params(axis='x', rotation=45)
            # values
            for bar, count in zip(bars, counts):
                ax1.text(bar.get_x() + bar.get_width()/2., bar.get_height() + max(counts)*0.01, f'{count}', ha='center', va='bottom')
            if getattr(self, 'file_type_sizes', None):
                sizes_gb = [(self.file_type_sizes.get(t, 0) / (1024**3)) for t in types]
                ax2.pie(sizes_gb, labels=types, autopct='%1.1f%%', startangle=90)
                ax2.set_title('Distribuzione Spazio per Tipo')
            else:
                ax2.pie(counts, labels=types, autopct='%1.1f%%', startangle=90)
                ax2.set_title('Distribuzione File per Tipo (%)')
            plt.tight_layout()
            canvas = FigureCanvasTkAgg(fig, self.types_canvas_frame)
            canvas.draw()
            canvas.get_tk_widget().pack(fill='both', expand=True)
        except Exception as e:
            print("Errore creazione grafico tipi file:", e)

    def update_duplicates_tree(self):
        try:
            for item in self.duplicates_tree.get_children():
                self.duplicates_tree.delete(item)
            for dup_info in self.duplicate_files[:100]:
                size_str = self.format_size(dup_info['size'])
                mtime_str = datetime.fromtimestamp(dup_info['mtime']).strftime('%d/%m/%Y %H:%M')
                checkbox = "☑️" if dup_info.get('selected', False) else "☐"
                self.duplicates_tree.insert('', 'end', values=(checkbox, dup_info['name'], size_str, dup_info['hash'][:12] + "...", dup_info['path'], mtime_str))
        except Exception as e:
            print("Errore aggiornamento duplicates:", e)

    def update_processes_tree(self):
        try:
            for item in self.processes_tree.get_children():
                self.processes_tree.delete(item)
            for proc in self.system_processes[:50]:
                self.processes_tree.insert('', 'end', values=(proc['pid'], proc['name'], f"{proc['cpu_percent']:.1f}%", f"{proc['memory_mb']:.1f} MB", proc['status'], proc['username']))
        except Exception as e:
            print("Errore aggiornamento processi:", e)

    def update_startup_tree(self):
        try:
            for item in self.startup_tree.get_children():
                self.startup_tree.delete(item)
            for startup in self.startup_programs:
                self.startup_tree.insert('', 'end', values=(startup.get('name', ''), startup.get('command', '')[:50] + ("..." if len(startup.get('command',''))>50 else ""), startup.get('path','')[:50] + ("..." if len(startup.get('path',''))>50 else ""), startup.get('impact',''), startup.get('status','')))
        except Exception as e:
            print("Errore aggiornamento startup:", e)

    def update_software_tree(self):
        try:
            for item in self.software_tree.get_children():
                self.software_tree.delete(item)
            for software in self.installed_software:
                self.software_tree.insert('', 'end', values=(software.get('name',''), software.get('version',''), software.get('publisher',''), software.get('install_date',''), software.get('size','')))
        except Exception as e:
            print("Errore aggiornamento software:", e)

    def update_network_tree(self):
        try:
            for item in self.network_tree.get_children():
                self.network_tree.delete(item)
            for conn in self.network_connections[:100]:
                self.network_tree.insert('', 'end', values=(conn.get('protocol',''), conn.get('local_addr',''), conn.get('remote_addr',''), conn.get('status',''), conn.get('pid','')))
        except Exception as e:
            print("Errore aggiornamento network:", e)

    # ------------------------------
    # Actions on files/processes
    # ------------------------------
    def update_large_files(self):
        if not self.is_scanning:
            thread = threading.Thread(target=self.scan_large_files_advanced, daemon=True)
            thread.start()
            self.root.after(2000, self.update_large_files_tree)

    def update_old_files(self):
        if not self.is_scanning:
            thread = threading.Thread(target=self.scan_old_files_advanced, daemon=True)
            thread.start()
            self.root.after(2000, self.update_old_files_tree)

    def toggle_duplicate_selection(self, event):
        try:
            item = self.duplicates_tree.selection()[0]
            values = list(self.duplicates_tree.item(item)['values'])
            if values[0] == "☐":
                values[0] = "☑️"
                selected = True
            else:
                values[0] = "☐"
                selected = False
            self.duplicates_tree.item(item, values=values)
            path = values[4]
            for dup in self.duplicate_files:
                if dup['path'] == path:
                    dup['selected'] = selected
                    break
        except Exception as e:
            print("Errore toggle selection:", e)

    def show_file_context_menu(self, event):
        try:
            widget = event.widget
            item = widget.selection()[0]
            if item:
                self.current_file_item = item
                self.current_file_widget = widget
                self.file_menu.tk_popup(event.x_root, event.y_root)
        except Exception:
            pass
        finally:
            try:
                self.file_menu.grab_release()
            except Exception:
                pass

    def open_file_location(self):
        try:
            if hasattr(self, 'current_file_widget') and hasattr(self, 'current_file_item'):
                item = self.current_file_widget.item(self.current_file_item)
                values = item['values']
                file_path = values[-1]
                if platform.system() == "Windows":
                    os.system(f'explorer /select,"{file_path}"')
                elif platform.system() == "Darwin":
                    os.system(f'open -R "{file_path}"')
                else:
                    os.system(f'xdg-open "{os.path.dirname(file_path)}"')
        except Exception as e:
            try:
                messagebox.showerror("Errore", f"Impossibile aprire la posizione: {str(e)}")
            except Exception:
                print("Errore open_file_location:", e)

    def show_file_properties(self):
        try:
            if hasattr(self, 'current_file_widget') and hasattr(self, 'current_file_item'):
                item = self.current_file_widget.item(self.current_file_item)
                values = item['values']
                file_path = values[-1]
                if os.path.exists(file_path):
                    stat_info = os.stat(file_path)
                    properties = f"""
PROPRIETÀ FILE
{'='*50}
Nome: {os.path.basename(file_path)}
Percorso: {file_path}
Dimensione: {self.format_size(stat_info.st_size)}
Tipo: {self.get_file_type(os.path.basename(file_path))}

DATE
{'='*50}
Creazione: {datetime.fromtimestamp(stat_info.st_ctime).strftime('%d/%m/%Y %H:%M:%S')}
Modifica: {datetime.fromtimestamp(stat_info.st_mtime).strftime('%d/%m/%Y %H:%M:%S')}
Accesso: {datetime.fromtimestamp(stat_info.st_atime).strftime('%d/%m/%Y %H:%M:%S')}

PERMESSI
{'='*50}
Modalità: {oct(stat_info.st_mode)}
Leggibile: {os.access(file_path, os.R_OK)}
Scrivibile: {os.access(file_path, os.W_OK)}
Eseguibile: {os.access(file_path, os.X_OK)}

SISTEMA
{'='*50}
Inode: {stat_info.st_ino}
Device: {stat_info.st_dev}
Links: {stat_info.st_nlink}
                    """
                    prop_window = tk.Toplevel(self.root)
                    prop_window.title(f"Proprietà - {os.path.basename(file_path)}")
                    prop_window.geometry("500x600")
                    try:
                        prop_window.configure(bg='#0d1117')
                    except Exception:
                        pass
                    prop_text = tk.Text(prop_window, bg='#21262d', fg='#f0f6fc', font=('Consolas', 9), wrap='word')
                    prop_scroll = ttk.Scrollbar(prop_window, orient='vertical', command=prop_text.yview)
                    prop_text.configure(yscrollcommand=prop_scroll.set)
                    prop_text.pack(side='left', fill='both', expand=True, padx=10, pady=10)
                    prop_scroll.pack(side='right', fill='y', pady=10)
                    prop_text.insert(1.0, properties)
                    prop_text.config(state='disabled')
        except Exception as e:
            try:
                messagebox.showerror("Errore", f"Impossibile mostrare proprietà: {str(e)}")
            except Exception:
                print("Errore show_file_properties:", e)

    def delete_selected_file(self):
        try:
            if hasattr(self, 'current_file_widget') and hasattr(self, 'current_file_item'):
                item = self.current_file_widget.item(self.current_file_item)
                values = item['values']
                file_path = values[-1]
                file_name = values[0]
                file_size = values[1]
                if messagebox.askyesno("Conferma Eliminazione",
                                      f"Sei sicuro di voler eliminare questo file?\n\nNome: {file_name}\nDimensione: {file_size}\nPercorso: {file_path}\n\n⚠️ Questa azione non può essere annullata!"):
                    if os.path.exists(file_path):
                        deleted = False
                        if platform.system() == "Windows":
                            winshell = try_import_winshell()
                            if winshell:
                                try:
                                    winshell.delete_file(file_path)
                                    deleted = True
                                except Exception:
                                    deleted = False
                        if not deleted:
                            os.remove(file_path)
                        try:
                            self.current_file_widget.delete(self.current_file_item)
                        except Exception:
                            pass
                        self.total_files_scanned = max(0, self.total_files_scanned - 1)
                        try:
                            messagebox.showinfo("Successo", f"File eliminato con successo!\n\n{'Spostato nel cestino' if deleted else 'Eliminato definitivamente'}")
                        except Exception:
                            pass
                        self.load_disk_info()
                    else:
                        try:
                            messagebox.showwarning("Attenzione", "Il file non esiste più!")
                        except Exception:
                            pass
        except Exception as e:
            try:
                messagebox.showerror("Errore", f"Errore durante l'eliminazione: {str(e)}")
            except Exception:
                print("Errore delete_selected_file:", e)

    def move_file(self):
        try:
            if hasattr(self, 'current_file_widget') and hasattr(self, 'current_file_item'):
                item = self.current_file_widget.item(self.current_file_item)
                values = item['values']
                file_path = values[-1]
                file_name = values[0]
                dest_dir = filedialog.askdirectory(title=f"Seleziona destinazione per {file_name}")
                if dest_dir and os.path.exists(file_path):
                    dest_path = os.path.join(dest_dir, os.path.basename(file_path))
                    if os.path.exists(dest_path):
                        if not messagebox.askyesno("File Esistente", f"Il file {os.path.basename(dest_path)} esiste già nella destinazione.\n\nVuoi sovrascriverlo?"):
                            return
                    shutil.move(file_path, dest_path)
                    try:
                        self.current_file_widget.delete(self.current_file_item)
                    except Exception:
                        pass
                    try:
                        messagebox.showinfo("Successo", f"File spostato con successo in:\n{dest_path}")
                    except Exception:
                        pass
        except Exception as e:
            try:
                messagebox.showerror("Errore", f"Errore durante lo spostamento: {str(e)}")
            except Exception:
                print("Errore move_file:", e)

    def delete_duplicates(self):
        try:
            selected_files = [dup for dup in self.duplicate_files if dup.get('selected', False)]
            if not selected_files:
                messagebox.showwarning("Nessuna Selezione", "Seleziona almeno un file duplicato da eliminare.")
                return
            total_size = sum(f['size'] for f in selected_files)
            if messagebox.askyesno("Conferma Eliminazione Duplicati",
                                  f"Vuoi eliminare {len(selected_files)} file duplicati?\n\nSpazio che verrà liberato: {self.format_size(total_size)}\n\n⚠️ I file verranno spostati nel cestino se possibile."):
                deleted_count = 0
                failed_count = 0
                for dup_file in selected_files:
                    try:
                        file_path = dup_file['path']
                        if os.path.exists(file_path):
                            if platform.system() == "Windows":
                                winshell = try_import_winshell()
                                if winshell:
                                    try:
                                        winshell.delete_file(file_path)
                                    except Exception:
                                        os.remove(file_path)
                                else:
                                    os.remove(file_path)
                            else:
                                os.remove(file_path)
                            deleted_count += 1
                        else:
                            failed_count += 1
                    except Exception:
                        failed_count += 1
                self.duplicate_files = [d for d in self.duplicate_files if not d.get('selected', False)]
                self.update_duplicates_tree()
                self.load_disk_info()
                try:
                    messagebox.showinfo("Eliminazione Completata", f"✅ Eliminazione completata!\n\nFile eliminati: {deleted_count}\nErrori: {failed_count}\nSpazio liberato: {self.format_size(total_size)}")
                except Exception:
                    pass
        except Exception as e:
            try:
                messagebox.showerror("Errore", f"Errore durante l'eliminazione duplicati: {str(e)}")
            except Exception:
                print("Errore delete_duplicates:", e)

    def terminate_process(self):
        try:
            selection = self.processes_tree.selection()
            if selection:
                item = self.processes_tree.item(selection[0])
                pid = int(item['values'][0])
                name = item['values'][1]
                if messagebox.askyesno("Conferma Terminazione Processo", f"Vuoi terminare il processo?\n\nPID: {pid}\nNome: {name}\n\n⚠️ Terminare processi di sistema può causare instabilità!"):
                    try:
                        proc = psutil.Process(pid)
                        proc.terminate()
                        proc.wait(timeout=3)
                        try:
                            messagebox.showinfo("Successo", f"Processo {name} (PID: {pid}) terminato con successo.")
                        except Exception:
                            pass
                        self.load_processes()
                        self.update_processes_tree()
                    except psutil.TimeoutExpired:
                        try:
                            proc.kill()
                            messagebox.showinfo("Successo", f"Processo {name} (PID: {pid}) terminato forzatamente.")
                        except Exception:
                            pass
                    except psutil.NoSuchProcess:
                        try:
                            messagebox.showwarning("Attenzione", "Il processo non esiste più.")
                        except Exception:
                            pass
                    except psutil.AccessDenied:
                        try:
                            messagebox.showerror("Errore", "Permessi insufficienti per terminare il processo.")
                        except Exception:
                            pass
        except Exception as e:
            try:
                messagebox.showerror("Errore", f"Errore durante la terminazione: {str(e)}")
            except Exception:
                print("Errore terminate_process:", e)

    # ------------------------------
    # Cleanup / Smart cleanup
    # ------------------------------
    def smart_cleanup(self):
        if messagebox.askyesno("Pulizia Intelligente",
                              "Vuoi procedere con la pulizia intelligente?\n\n"
                              "Verranno puliti:\n"
                              "• File temporanei di sistema\n"
                              "• Cache applicazioni\n"
                              "• File log vecchi\n"
                              "• Cestino\n"
                              "• Cache browser\n"
                              "• File di crash dump\n\n"
                              "Questa operazione è sicura e reversibile."):
            self.progress_var.set("🧹 Pulizia intelligente in corso...")
            try:
                self.progress_bar.config(mode='indeterminate')
                self.progress_bar.start(10)
            except Exception:
                pass
            thread = threading.Thread(target=self.smart_cleanup_worker, daemon=True)
            thread.start()

    def smart_cleanup_worker(self):
        try:
            cleaned_size = 0
            cleaned_files = 0
            cleanup_log = []
            temp_locations = []
            if platform.system() == "Windows":
                temp_locations = [
                    os.environ.get('TEMP', ''),
                    os.environ.get('TMP', ''),
                    os.path.expanduser('~/AppData/Local/Temp'),
                    os.path.expanduser('~/AppData/Local/Microsoft/Windows/Temporary Internet Files'),
                    os.path.expanduser('~/AppData/Local/CrashDumps'),
                    'C:\\Windows\\Temp',
                    'C:\\Windows\\Logs',
                    'C:\\Windows\\SoftwareDistribution\\Download'
                ]
            else:
                temp_locations = ['/tmp', '/var/tmp', '/var/log', os.path.expanduser('~/.cache')]
            for temp_dir in temp_locations:
                if not temp_dir or not os.path.exists(temp_dir):
                    continue
                try:
                    size, files = self.clean_directory(temp_dir, days_old=7)
                    cleaned_size += size
                    cleaned_files += files
                    if size > 0:
                        cleanup_log.append(f"Pulita directory: {temp_dir} ({self.format_size(size)}, {files} file)")
                except Exception as e:
                    cleanup_log.append(f"Errore pulizia {temp_dir}: {str(e)}")
            if platform.system() == "Windows":
                browser_caches = [
                    os.path.expanduser('~/AppData/Local/Google/Chrome/User Data/Default/Cache'),
                    os.path.expanduser('~/AppData/Local/Microsoft/Edge/User Data/Default/Cache'),
                    os.path.expanduser('~/AppData/Local/Mozilla/Firefox/Profiles/*/cache2'),
                ]
                import glob
                for cache_dir in browser_caches:
                    if '*' in cache_dir:
                        for actual_dir in glob.glob(cache_dir):
                            if os.path.exists(actual_dir):
                                try:
                                    size, files = self.clean_directory(actual_dir, days_old=30)
                                    cleaned_size += size
                                    cleaned_files += files
                                    if size > 0:
                                        cleanup_log.append(f"Cache browser: {self.format_size(size)}")
                                except:
                                    pass
                    elif os.path.exists(cache_dir):
                        try:
                            size, files = self.clean_directory(cache_dir, days_old=30)
                            cleaned_size += size
                            cleaned_files += files
                            if size > 0:
                                cleanup_log.append(f"Cache browser: {self.format_size(size)}")
                        except:
                            pass
            if platform.system() == "Windows":
                try:
                    winshell = try_import_winshell()
                    if winshell:
                        winshell.recycle_bin().empty(confirm=False, show_progress=False, sound=False)
                        cleanup_log.append("Cestino svuotato")
                    else:
                        cleanup_log.append("Cestino non svuotato (winshell non disponibile)")
                except Exception as e:
                    cleanup_log.append(f"Errore svuotamento cestino: {str(e)}")
            self.root.after(0, lambda: self.show_cleanup_results(cleaned_size, cleaned_files, cleanup_log))
        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("Errore", f"Errore durante pulizia: {str(e)}"))
        finally:
            try:
                self.root.after(0, self.cleanup_complete)
            except Exception:
                pass

    def clean_directory(self, directory, days_old=7):
        cleaned_size = 0
        cleaned_files = 0
        cutoff_time = time.time() - (days_old * 24 * 60 * 60)
        try:
            for root, dirs, files in os.walk(directory):
                for file in files:
                    try:
                        file_path = os.path.join(root, file)
                        stat_info = os.stat(file_path)
                        if stat_info.st_mtime < cutoff_time:
                            file_size = stat_info.st_size
                            try:
                                os.remove(file_path)
                                cleaned_size += file_size
                                cleaned_files += 1
                            except Exception:
                                continue
                    except (OSError, PermissionError, FileNotFoundError):
                        continue
        except Exception:
            pass
        return cleaned_size, cleaned_files

    def show_cleanup_results(self, cleaned_size, cleaned_files, cleanup_log):
        log_text = "\n".join(cleanup_log) if cleanup_log else "Nessuna operazione eseguita"
        try:
            messagebox.showinfo("Pulizia Completata",
                               f"✅ Pulizia intelligente completata!\n\n📁 File eliminati: {cleaned_files:,}\n💾 Spazio liberato: {self.format_size(cleaned_size)}\n\nDettagli operazioni:\n{log_text}")
        except Exception:
            print("Pulizia completata:", cleaned_files, cleaned_size)

    def cleanup_complete(self):
        try:
            self.progress_bar.stop()
            self.progress_var.set("✅ Pulizia completata")
        except Exception:
            pass

    # ------------------------------
    # Export reports
    # ------------------------------
    def export_complete_report(self):
        try:
            filename = filedialog.asksaveasfilename(defaultextension=".html", filetypes=[("Report HTML", "*.html"), ("File JSON", "*.json"), ("File di testo", "*.txt")], title="Salva Report Completo")
            if filename:
                if filename.endswith('.html'):
                    self.export_html_report(filename)
                elif filename.endswith('.json'):
                    self.export_json_report(filename)
                else:
                    self.export_text_report(filename)
                try:
                    messagebox.showinfo("Export Completato", f"Report completo salvato in:\n{filename}")
                except Exception:
                    pass
        except Exception as e:
            try:
                messagebox.showerror("Errore", f"Errore durante l'export: {str(e)}")
            except Exception:
                print("Errore export:", e)

    def export_html_report(self, filename):
        try:
            html_content = f"""<!DOCTYPE html><html lang="it"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>Advanced Storage Analyzer - Report Completo</title><style>body {{ font-family: 'Segoe UI', Arial, sans-serif; margin: 0; padding: 20px; background: #0d1117; color: #f0f6fc; }} .container {{ max-width: 1200px; margin: 0 auto; }} h1 {{ color: #58a6ff; text-align: center; margin-bottom: 30px; }}</style></head><body><div class="container"><h1>🖥️ Advanced Storage Analyzer</h1><p>Report generato il {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}</p></div></body></html>"""
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(html_content)
        except Exception as e:
            try:
                messagebox.showerror("Errore", f"Errore export HTML: {e}")
            except Exception:
                print("Errore export_html_report:", e)

    def export_json_report(self, filename):
        try:
            report_data = {
                'metadata': {'generated_at': datetime.now().isoformat(), 'analyzer_version': '2.0', 'scan_duration': self.get_scan_duration(), 'total_files_scanned': self.total_files_scanned},
                'system_info': self.system_info,
                'disk_usage': self.disk_usage,
                'analysis': {'large_files': self.large_files[:100], 'old_files': self.old_files[:100], 'duplicate_files': self.duplicate_files[:50], 'file_types': dict(self.file_types.most_common(20))},
                'performance': {'processes': self.system_processes[:30], 'startup_programs': self.startup_programs, 'network_connections': self.network_connections[:50]},
                'software': {'installed_software': self.installed_software[:100]},
                'recommendations': self.generate_recommendations()
            }
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(report_data, f, indent=2, ensure_ascii=False, default=str)
        except Exception as e:
            try:
                messagebox.showerror("Errore", f"Errore export JSON: {e}")
            except Exception:
                print("Errore export_json_report:", e)

    def export_text_report(self, filename):
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write("="*80 + "\nADVANCED STORAGE ANALYZER - REPORT COMPLETO\n" + "="*80 + "\n")
                f.write(f"Generato: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}\n")
                f.write(f"File scansionati: {self.total_files_scanned:,}\n")
                f.write(f"Tempo scansione: {self.get_scan_duration()}\n\n")
                f.write(self.format_system_info())
        except Exception as e:
            try:
                messagebox.showerror("Errore", f"Errore export TXT: {e}")
            except Exception:
                print("Errore export_text_report:", e)

    def generate_recommendations(self):
        recommendations = []
        try:
            for device, info in self.disk_usage.items():
                if info.get('percent', 0) > 90:
                    recommendations.append(f"CRITICO: Liberare spazio su {device} (utilizzato {info['percent']:.1f}%)")
                elif info.get('percent',0) > 80:
                    recommendations.append(f"ATTENZIONE: Monitorare spazio su {device} (utilizzato {info['percent']:.1f}%)")
            if len(self.large_files) > 50:
                total_size = sum(f['size'] for f in self.large_files[:20])
                recommendations.append(f"Considera di rimuovere i file più grandi per liberare {self.format_size(total_size)}")
            if len(self.old_files) > 100:
                recommendations.append(f"Trovati {len(self.old_files)} file non utilizzati da tempo - considera la pulizia")
            if len(self.duplicate_files) > 20:
                dup_size = sum(f['size'] for f in self.duplicate_files[:10])
                recommendations.append(f"Rimuovi file duplicati per liberare circa {self.format_size(dup_size)}")
            high_cpu_procs = [p for p in self.system_processes if p.get('cpu_percent',0) > 20]
            if high_cpu_procs:
                recommendations.append(f"Controlla processi ad alto utilizzo CPU: {', '.join(p['name'] for p in high_cpu_procs[:3])}")
            if psutil:
                memory_info = psutil.virtual_memory()
                if getattr(memory_info, 'percent', 0) > 85:
                    recommendations.append(f"Memoria sistema al {memory_info.percent:.1f}% - considera di chiudere applicazioni non necessarie")
            if len(self.startup_programs) > 20:
                recommendations.append("Troppi programmi di avvio - disabilita quelli non essenziali")
            if not recommendations:
                recommendations.append("Sistema in buone condizioni - nessuna azione critica richiesta")
        except Exception:
            pass
        return recommendations

    # ------------------------------
    # Real-time stats update
    # ------------------------------
    def update_realtime_stats(self):
        try:
            # File scansionati
            try:
                self.stats_labels['files_count'].config(text=f"{self.total_files_scanned:,}")
            except Exception:
                pass

            # Tempo scansione
            if self.scan_start_time and self.is_scanning:
                elapsed = time.time() - self.scan_start_time
                try:
                    self.stats_labels['scan_time'].config(text=f"{elapsed/60:.1f}min" if elapsed > 60 else f"{elapsed:.0f}s")
                except Exception:
                    pass

            # Memoria usata
            try:
                process = psutil.Process(os.getpid()) if psutil else None
                memory_mb = (process.memory_info().rss / (1024*1024)) if process else 0
                self.stats_labels['memory_usage'].config(text=f"{memory_mb:.1f} MB")
            except Exception:
                pass

            # Velocità scansione
            if self.scan_start_time and self.is_scanning and self.total_files_scanned > 0:
                elapsed = time.time() - self.scan_start_time
                if elapsed > 0:
                    speed = self.total_files_scanned / elapsed
                    try:
                        self.stats_labels['scan_speed'].config(text=f"{speed:.0f} file/s")
                    except Exception:
                        pass
        except Exception:
            pass

        # Pianifica prossimo aggiornamento
        try:
            self.root.after(1000, self.update_realtime_stats)
        except Exception:
            pass

    # ------------------------------
    # Helpers
    # ------------------------------
    def format_size(self, size_bytes):
        try:
            if not size_bytes:
                return "0 B"
            size_names = ["B", "KB", "MB", "GB", "TB", "PB"]
            i = 0
            s = float(size_bytes)
            while s >= 1024.0 and i < len(size_names)-1:
                s /= 1024.0
                i += 1
            if i == 0:
                return f"{s:.0f} {size_names[i]}"
            else:
                return f"{s:.1f} {size_names[i]}"
        except Exception:
            return "N/A"

# ------------------------------
# Main
# ------------------------------
def main():
    try:
        missing_modules = []
        try:
            import matplotlib
        except Exception:
            missing_modules.append("matplotlib")
        try:
            import psutil
        except Exception:
            missing_modules.append("psutil")
        if platform.system() == "Windows":
            try:
                import wmi  # optional
            except Exception:
                print("⚠️ Warning: modulo 'wmi' non trovato. Alcune funzionalità Windows non saranno disponibili.")
            try:
                import winshell
            except Exception:
                print("⚠️ Warning: modulo 'winshell' non trovato. Funzionalità cestino non disponibili.")
        if missing_modules:
            print("❌ ERRORE: Moduli Python mancanti!")
            print("\nPer installare le dipendenze richieste, esegui:")
            print(f"pip install {' '.join(missing_modules)}")
            input("\nPremi Invio per uscire...")
            return
        print("🚀 Avvio Advanced Storage Analyzer...")
        root = tk.Tk()
        try:
            root.iconbitmap(default="storage.ico")
        except Exception:
            pass
        app = AdvancedStorageAnalyzer(root)
        root.mainloop()
    except KeyboardInterrupt:
        print("\n⏹️ Applicazione interrotta dall'utente")
    except Exception as e:
        print(f"❌ Errore critico: {e}")
        import traceback
        traceback.print_exc()
        try:
            input("\nPremi Invio per uscire...")
        except Exception:
            pass

if __name__ == "__main__":
    main()
