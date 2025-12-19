"""
Dashboard GUI pour le projet BI Northwind Traders
Interface graphique Python pour visualiser les graphiques générés
Version améliorée avec design moderne et ajustement automatique
"""

import os
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk, ImageFilter
import sys

# Configuration des chemins
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)
FIGURES_DIR = os.path.join(PROJECT_ROOT, "figures")

# Couleurs modernes
COLORS = {
    'bg_light': '#F5F7FA',
    'bg_white': '#FFFFFF',
    'bg_sidebar': '#2C3E50',
    'bg_sidebar_hover': '#34495E',
    'accent': '#3498DB',
    'accent_hover': '#2980B9',
    'text_primary': '#2C3E50',
    'text_secondary': '#7F8C8D',
    'border': '#E1E8ED',
    'success': '#27AE60',
    'shadow': '#E8ECF0',
}


class ModernButton(tk.Canvas):
    """Bouton moderne avec style personnalisé"""
    def __init__(self, parent, text, command, width=120, height=35, bg_color=COLORS['accent'], **kwargs):
        super().__init__(parent, width=width, height=height, highlightthickness=0, **kwargs)
        self.command = command
        self.bg_color = bg_color
        self.hover_color = COLORS['accent_hover']
        
        self.create_rectangle(2, 2, width-2, height-2, fill=bg_color, outline='', tags='bg')
        self.create_text(width//2, height//2, text=text, fill='white', font=('Segoe UI', 10, 'bold'), tags='text')
        
        self.bind('<Enter>', self.on_enter)
        self.bind('<Leave>', self.on_leave)
        self.bind('<Button-1>', self.on_click)
    
    def on_enter(self, e):
        self.itemconfig('bg', fill=self.hover_color)
    
    def on_leave(self, e):
        self.itemconfig('bg', fill=self.bg_color)
    
    def on_click(self, e):
        self.command()


class DashboardGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("📊 Dashboard BI - Northwind Traders")
        self.root.geometry("1600x950")
        self.root.minsize(1200, 750)
        
        # Configuration du style
        self.setup_styles()
        
        # Mode sombre
        self.dark_mode = False
        
        # Charger les images
        self.images_data = self.load_images()
        
        # Image actuellement affichée
        self.current_image_index = 0
        self.current_photo = None
        
        # Vue actuelle (single ou grid)
        self.view_mode = 'single'  # 'single' ou 'grid'
        
        # Créer l'interface
        self.create_widgets()
        
        # Afficher la première image
        if self.images_data:
            self.display_image(0)
    
    def setup_styles(self):
        """Configure les styles modernes pour ttk"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Style pour les boutons
        style.configure('Modern.TButton',
                        font=('Segoe UI', 10),
                        padding=10)
        
        # Style pour les frames
        style.configure('Card.TFrame',
                        background=COLORS['bg_white'],
                        relief='flat')
        
        # Style pour les labels
        style.configure('Title.TLabel',
                        font=('Segoe UI', 18, 'bold'),
                        background=COLORS['bg_white'],
                        foreground=COLORS['text_primary'])
        
        style.configure('Subtitle.TLabel',
                        font=('Segoe UI', 11),
                        background=COLORS['bg_white'],
                        foreground=COLORS['text_secondary'])
    
    def load_images(self):
        """Charge toutes les images PNG depuis le dossier figures"""
        images = []
        
        if not os.path.exists(FIGURES_DIR):
            messagebox.showerror(
                "Erreur",
                f"Le dossier '{FIGURES_DIR}' n'existe pas.\n"
                "Veuillez d'abord exécuter compute_kpi_final-BI.py"
            )
            return images
        
        # Liste des fichiers PNG à charger avec leurs descriptions
        image_files = [
            ("dashboard_complet_final-BI.png", "📌 Dashboard Complet", "Toutes les visualisations regroupées"),
            ("sales_per_month_final-BI.png", "📅 Ventes par Mois", "Graphique en barres des ventes mensuelles"),
            ("sales_per_country_final-BI.png", "🌍 Ventes par Pays", "Graphique en barres des ventes par pays"),
            ("top_products_final-BI.png", "🏆 Top 10 Produits", "Top 10 des produits les plus vendus"),
            ("top_clients_final-BI.png", "👥 Top 10 Clients", "Top 10 des meilleurs clients"),
            ("top_employees_final-BI.png", "👨‍💼 Top 10 Employés", "Top 10 des employés les plus performants"),
            ("orders_evolution_final-BI.png", "📈 Évolution des Commandes", "Graphique linéaire de l'évolution"),
            ("revenue_per_month_final-BI.png", "💰 Chiffre d'Affaires par Mois", "Revenus mensuels"),
            ("average_basket_final-BI.png", "🛒 Panier Moyen", "Panier total par commande"),
            ("sales_country_pie_final-BI.png", "🥧 Répartition Ventes (Pie)", "Répartition géographique des ventes"),
        ]
        
        for filename, title, description in image_files:
            filepath = os.path.join(FIGURES_DIR, filename)
            if os.path.exists(filepath):
                try:
                    img = Image.open(filepath)
                    images.append({
                        'filepath': filepath,
                        'filename': filename,
                        'title': title,
                        'description': description,
                        'image': img
                    })
                except Exception as e:
                    print(f"Erreur lors du chargement de {filename}: {e}")
            else:
                print(f"Fichier non trouvé: {filename}")
        
        return images
    
    def create_widgets(self):
        """Crée tous les widgets de l'interface"""
        
        # Configuration du fond principal
        self.root.configure(bg=COLORS['bg_light'])
        
        # Frame principal avec panneau latéral et zone d'affichage
        main_frame = tk.Frame(self.root, bg=COLORS['bg_light'])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # ========== PANEL LATÉRAL (liste des graphiques) ==========
        sidebar_frame = tk.Frame(main_frame, width=320, bg=COLORS['bg_sidebar'])
        sidebar_frame.pack(side=tk.LEFT, fill=tk.BOTH, padx=(0, 10))
        sidebar_frame.pack_propagate(False)
        
        # Titre du panneau avec style moderne
        title_frame = tk.Frame(sidebar_frame, bg=COLORS['bg_sidebar'])
        title_frame.pack(fill=tk.X, pady=(20, 15), padx=15)
        
        sidebar_title = tk.Label(
            title_frame,
            text="📊 Graphiques",
            font=('Segoe UI', 16, 'bold'),
            bg=COLORS['bg_sidebar'],
            fg='white'
        )
        sidebar_title.pack()
        
        # Barre de recherche moderne
        search_frame = tk.Frame(sidebar_frame, bg=COLORS['bg_sidebar'])
        search_frame.pack(fill=tk.X, padx=15, pady=(0, 15))
        
        search_label = tk.Label(
            search_frame,
            text="🔍 Rechercher",
            font=('Segoe UI', 10),
            bg=COLORS['bg_sidebar'],
            fg='white',
            anchor='w'
        )
        search_label.pack(fill=tk.X, pady=(0, 5))
        
        self.search_var = tk.StringVar()
        self.search_var.trace('w', self.filter_graphs)
        
        search_entry_frame = tk.Frame(search_frame, bg='white', relief='flat')
        search_entry_frame.pack(fill=tk.X)
        
        search_entry = tk.Entry(
            search_entry_frame,
            textvariable=self.search_var,
            font=('Segoe UI', 10),
            relief='flat',
            bg='white',
            fg=COLORS['text_primary'],
            insertbackground=COLORS['text_primary']
        )
        search_entry.pack(fill=tk.X, padx=8, pady=8)
        
        # Liste des graphiques avec scrollbar moderne
        list_frame = tk.Frame(sidebar_frame, bg=COLORS['bg_sidebar'])
        list_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=(0, 15))
        
        # Canvas pour la liste avec scrollbar personnalisée
        list_canvas = tk.Canvas(
            list_frame,
            bg=COLORS['bg_sidebar'],
            highlightthickness=0,
            borderwidth=0
        )
        
        scrollbar = tk.Scrollbar(
            list_frame,
            orient=tk.VERTICAL,
            command=list_canvas.yview,
            bg=COLORS['bg_sidebar'],
            troughcolor=COLORS['bg_sidebar'],
            activebackground=COLORS['bg_sidebar_hover']
        )
        
        scrollable_frame = tk.Frame(list_canvas, bg=COLORS['bg_sidebar'])
        scrollable_frame.bind(
            "<Configure>",
            lambda e: list_canvas.configure(scrollregion=list_canvas.bbox("all"))
        )
        
        list_canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        list_canvas.configure(yscrollcommand=scrollbar.set)
        
        list_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.graph_list_frame = scrollable_frame
        self.graph_buttons = []
        
        # Remplir la liste
        self.update_graph_list()
        
        # Boutons d'action dans le panneau latéral
        button_frame = tk.Frame(sidebar_frame, bg=COLORS['bg_sidebar'])
        button_frame.pack(fill=tk.X, padx=15, pady=(0, 20))
        
        ModernButton(
            button_frame,
            "📥 Télécharger",
            self.download_image,
            width=290,
            height=40,
            bg_color=COLORS['success']
        ).pack(pady=5)
        
        ModernButton(
            button_frame,
            "🔄 Actualiser",
            self.refresh_images,
            width=290,
            height=40
        ).pack(pady=5)
        
        # ========== ZONE D'AFFICHAGE PRINCIPALE ==========
        display_frame = tk.Frame(main_frame, bg=COLORS['bg_white'], relief='flat')
        display_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Barre d'outils en haut avec style moderne
        toolbar = tk.Frame(display_frame, bg=COLORS['bg_white'], height=80)
        toolbar.pack(fill=tk.X, padx=20, pady=(20, 10))
        toolbar.pack_propagate(False)
        
        # Titre du graphique actuel
        title_container = tk.Frame(toolbar, bg=COLORS['bg_white'])
        title_container.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        self.title_label = tk.Label(
            title_container,
            text="",
            font=('Segoe UI', 20, 'bold'),
            bg=COLORS['bg_white'],
            fg=COLORS['text_primary'],
            anchor='w'
        )
        self.title_label.pack(anchor='w')
        
        self.desc_label_toolbar = tk.Label(
            title_container,
            text="",
            font=('Segoe UI', 11),
            bg=COLORS['bg_white'],
            fg=COLORS['text_secondary'],
            anchor='w'
        )
        self.desc_label_toolbar.pack(anchor='w', pady=(5, 0))
        
        # Zone d'affichage de l'image avec fond moderne
        canvas_container = tk.Frame(display_frame, bg=COLORS['bg_white'])
        canvas_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 20))
        
        # Frame pour l'image avec ombre simulée
        image_frame = tk.Frame(
            canvas_container,
            bg=COLORS['bg_light'],
            relief='flat'
        )
        image_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Canvas pour l'image centrée
        self.canvas = tk.Canvas(
            image_frame,
            bg=COLORS['bg_light'],
            highlightthickness=0,
            borderwidth=0
        )
        self.canvas.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Navigation avec flèches clavier
        self.root.bind('<Left>', lambda e: self.navigate(-1))
        self.root.bind('<Right>', lambda e: self.navigate(1))
        self.root.focus_set()
        
        # Bind pour le redimensionnement automatique
        self.canvas.bind('<Configure>', self.on_canvas_resize)
    
    def on_canvas_resize(self, event):
        """Redessine l'image quand le canvas est redimensionné"""
        if self.current_image_index is not None and self.images_data:
            self.display_image(self.current_image_index)
    
    def update_graph_list(self, filter_text=""):
        """Met à jour la liste des graphiques avec des boutons modernes"""
        # Supprimer les anciens boutons
        for widget in self.graph_list_frame.winfo_children():
            widget.destroy()
        self.graph_buttons = []
        
        filtered_images = self.images_data
        if filter_text:
            filter_lower = filter_text.lower()
            filtered_images = [
                img for img in self.images_data
                if filter_lower in img['title'].lower() or filter_lower in img['description'].lower()
            ]
        
        # Sauvegarder l'index de filtrage pour la navigation
        self.filtered_indices = [self.images_data.index(img) for img in filtered_images]
        
        # Créer des boutons modernes pour chaque graphique
        for idx, img_data in enumerate(filtered_images):
            actual_idx = self.images_data.index(img_data)
            is_selected = (actual_idx == self.current_image_index)
            
            btn_frame = tk.Frame(
                self.graph_list_frame,
                bg=COLORS['bg_sidebar_hover'] if is_selected else COLORS['bg_sidebar'],
                relief='flat'
            )
            btn_frame.pack(fill=tk.X, pady=3, padx=5)
            
            btn = tk.Label(
                btn_frame,
                text=img_data['title'],
                font=('Segoe UI', 11, 'bold' if is_selected else 'normal'),
                bg=COLORS['bg_sidebar_hover'] if is_selected else COLORS['bg_sidebar'],
                fg='white',
                anchor='w',
                padx=15,
                pady=12,
                cursor='hand2'
            )
            btn.pack(fill=tk.X)
            
            # Bind les événements
            def make_handler(i):
                return lambda e: self.display_image(i)
            
            btn.bind('<Button-1>', make_handler(actual_idx))
            btn_frame.bind('<Button-1>', make_handler(actual_idx))
            
            # Effet hover
            def on_enter(e, f=btn_frame, l=btn):
                if actual_idx != self.current_image_index:
                    f.config(bg=COLORS['bg_sidebar_hover'])
                    l.config(bg=COLORS['bg_sidebar_hover'])
            
            def on_leave(e, f=btn_frame, l=btn):
                if actual_idx != self.current_image_index:
                    f.config(bg=COLORS['bg_sidebar'])
                    l.config(bg=COLORS['bg_sidebar'])
            
            btn.bind('<Enter>', on_enter)
            btn.bind('<Leave>', on_leave)
            btn_frame.bind('<Enter>', on_enter)
            btn_frame.bind('<Leave>', on_leave)
            
            self.graph_buttons.append(btn_frame)
    
    def filter_graphs(self, *args):
        """Filtre la liste des graphiques selon la recherche"""
        search_text = self.search_var.get()
        self.update_graph_list(search_text)
    
    def display_image(self, index):
        """Affiche l'image à l'index donné avec ajustement automatique"""
        if not self.images_data or index < 0 or index >= len(self.images_data):
            return
        
        self.current_image_index = index
        img_data = self.images_data[index]
        
        # Mettre à jour le titre et la description
        self.title_label.config(text=img_data['title'])
        self.desc_label_toolbar.config(text=img_data['description'])
        
        # Obtenir les dimensions du canvas
        self.canvas.update_idletasks()
        canvas_width = self.canvas.winfo_width()
        canvas_height = self.canvas.winfo_height()
        
        # Si le canvas n'est pas encore dimensionné, utiliser des valeurs par défaut
        if canvas_width <= 1 or canvas_height <= 1:
            canvas_width = 1000
            canvas_height = 700
        
        # Charger l'image originale
        img = img_data['image'].copy()
        orig_width, orig_height = img.size
        
        # Calculer le ratio de redimensionnement pour s'adapter au canvas
        # Laisser une marge de 40px de chaque côté
        max_width = canvas_width - 40
        max_height = canvas_height - 40
        
        width_ratio = max_width / orig_width
        height_ratio = max_height / orig_height
        scale_ratio = min(width_ratio, height_ratio, 1.0)  # Ne pas agrandir au-delà de la taille originale
        
        # Redimensionner l'image
        new_width = int(orig_width * scale_ratio)
        new_height = int(orig_height * scale_ratio)
        
        if new_width > 0 and new_height > 0:
            img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
        
        # Convertir en PhotoImage pour Tkinter
        self.current_photo = ImageTk.PhotoImage(img)
        
        # Centrer l'image sur le canvas
        self.canvas.delete("all")
        x = (canvas_width - new_width) // 2
        y = (canvas_height - new_height) // 2
        self.canvas.create_image(x, y, anchor=tk.NW, image=self.current_photo)
        
        # Mettre à jour la liste pour montrer la sélection
        self.update_graph_list(self.search_var.get())
    
    def navigate(self, direction):
        """Navigation entre les graphiques avec les flèches"""
        if not self.images_data:
            return
        
        new_index = self.current_image_index + direction
        
        if hasattr(self, 'filtered_indices'):
            # Navigation dans la liste filtrée
            try:
                current_filtered_idx = self.filtered_indices.index(self.current_image_index)
                new_filtered_idx = current_filtered_idx + direction
                
                if 0 <= new_filtered_idx < len(self.filtered_indices):
                    new_index = self.filtered_indices[new_filtered_idx]
                else:
                    return
            except ValueError:
                pass
        
        if 0 <= new_index < len(self.images_data):
            self.display_image(new_index)
    
    def download_image(self):
        """Télécharge l'image actuelle"""
        if not self.images_data:
            return
        
        img_data = self.images_data[self.current_image_index]
        
        # Demander où sauvegarder
        filename = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG files", "*.png"), ("All files", "*.*")],
            initialfile=img_data['filename']
        )
        
        if filename:
            try:
                img_data['image'].save(filename)
                messagebox.showinfo("Succès", f"Image sauvegardée:\n{filename}")
            except Exception as e:
                messagebox.showerror("Erreur", f"Impossible de sauvegarder:\n{e}")
    
    def refresh_images(self):
        """Recharge les images depuis le dossier"""
        self.images_data = self.load_images()
        self.update_graph_list(self.search_var.get())
        
        if self.images_data:
            # Réafficher l'image actuelle si elle existe encore
            if self.current_image_index < len(self.images_data):
                self.display_image(self.current_image_index)
            else:
                self.display_image(0)
        else:
            self.canvas.delete("all")
            self.title_label.config(text="Aucune image trouvée")
            self.desc_label_toolbar.config(text="")


def main():
    """Fonction principale"""
    root = tk.Tk()
    app = DashboardGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
