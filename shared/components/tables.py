# ===========================================
# File: shared/components/tables.py
# Purpose: Composants tableaux avec tri et pagination
# ===========================================

from typing import Dict, Any, Optional, List, Union
from .base import BaseComponent


class Table(BaseComponent):
    """
    Composant tableau moderne avec fonctionnalités avancées
    
    Features:
    - Tri par colonnes
    - Pagination
    - Recherche/filtrage
    - Sélection de lignes
    - Actions par ligne
    - Colonnes redimensionnables
    """
    
    def __init__(self,
                 columns: List[Dict[str, Any]],
                 data: List[Dict[str, Any]] = None,
                 sortable: bool = True,
                 searchable: bool = True,
                 selectable: bool = False,
                 pagination: bool = True,
                 page_size: int = 10,
                 **kwargs):
        """
        Initialise le tableau
        
        Args:
            columns: Configuration des colonnes
            data: Données du tableau
            sortable: Permet le tri
            searchable: Permet la recherche
            selectable: Permet la sélection de lignes
            pagination: Active la pagination
            page_size: Nombre d'éléments par page
        """
        super().__init__(**kwargs)
        
        self.columns = columns
        self.data = data or []
        self.sortable = sortable
        self.searchable = searchable
        self.selectable = selectable
        self.pagination = pagination
        self.page_size = page_size
        
        # État interne
        self.current_page = 1
        self.sort_column = None
        self.sort_direction = 'asc'
        self.search_term = ""
        self.selected_rows = set()
        
        # Ajouter classes CSS
        if self.sortable:
            self.add_css_class('tc-table-sortable')
        if self.selectable:
            self.add_css_class('tc-table-selectable')
    
    def add_column(self, key: str, label: str, sortable: bool = True, 
                   width: str = None, align: str = 'left', 
                   formatter: callable = None) -> 'Table':
        """Ajoute une colonne au tableau"""
        self.columns.append({
            'key': key,
            'label': label,
            'sortable': sortable,
            'width': width,
            'align': align,
            'formatter': formatter
        })
        return self
    
    def set_data(self, data: List[Dict[str, Any]]) -> 'Table':
        """Définit les données du tableau"""
        self.data = data
        self.current_page = 1
        self.selected_rows.clear()
        return self
    
    def add_row(self, row: Dict[str, Any]) -> 'Table':
        """Ajoute une ligne au tableau"""
        self.data.append(row)
        return self
    
    def remove_row(self, row_index: int) -> 'Table':
        """Supprime une ligne par son index"""
        if 0 <= row_index < len(self.data):
            del self.data[row_index]
        return self
    
    def sort_by(self, column_key: str, direction: str = 'asc') -> 'Table':
        """Trie le tableau par une colonne"""
        if not self.sortable:
            return self
            
        self.sort_column = column_key
        self.sort_direction = direction
        
        # Trier les données
        reverse = direction == 'desc'
        self.data.sort(key=lambda row: row.get(column_key, ''), reverse=reverse)
        
        return self
    
    def search(self, term: str) -> 'Table':
        """Filtre les données par terme de recherche"""
        self.search_term = term.lower()
        self.current_page = 1
        return self
    
    def get_filtered_data(self) -> List[Dict[str, Any]]:
        """Retourne les données filtrées par la recherche"""
        if not self.search_term:
            return self.data
            
        filtered = []
        for row in self.data:
            # Rechercher dans toutes les valeurs de la ligne
            row_text = ' '.join(str(value).lower() for value in row.values())
            if self.search_term in row_text:
                filtered.append(row)
        
        return filtered
    
    def get_page_data(self) -> List[Dict[str, Any]]:
        """Retourne les données de la page courante"""
        filtered_data = self.get_filtered_data()
        
        if not self.pagination:
            return filtered_data
            
        start_index = (self.current_page - 1) * self.page_size
        end_index = start_index + self.page_size
        
        return filtered_data[start_index:end_index]
    
    def get_total_pages(self) -> int:
        """Retourne le nombre total de pages"""
        if not self.pagination:
            return 1
            
        filtered_count = len(self.get_filtered_data())
        return max(1, (filtered_count + self.page_size - 1) // self.page_size)
    
    def go_to_page(self, page: int) -> 'Table':
        """Va à une page spécifique"""
        total_pages = self.get_total_pages()
        self.current_page = max(1, min(page, total_pages))
        return self
    
    def select_row(self, row_index: int) -> 'Table':
        """Sélectionne une ligne"""
        if self.selectable:
            self.selected_rows.add(row_index)
        return self
    
    def deselect_row(self, row_index: int) -> 'Table':
        """Désélectionne une ligne"""
        self.selected_rows.discard(row_index)
        return self
    
    def select_all(self) -> 'Table':
        """Sélectionne toutes les lignes visibles"""
        if self.selectable:
            page_data = self.get_page_data()
            for i in range(len(page_data)):
                self.selected_rows.add(i)
        return self
    
    def deselect_all(self) -> 'Table':
        """Désélectionne toutes les lignes"""
        self.selected_rows.clear()
        return self
    
    def render(self) -> str:
        """Rend le tableau en HTML"""
        # Barre de recherche
        search_html = ""
        if self.searchable:
            search_html = f'''
                <div class="tc-table-search">
                    <input type="text" 
                           class="tc-search-input"
                           placeholder="Rechercher..."
                           value="{self.search_term}"
                           oninput="searchTable('{self.id}', this.value)">
                    <i class="tc-icon tc-icon-search"></i>
                </div>
            '''
        
        # En-tête du tableau
        header_html = ""
        for col in self.columns:
            sort_class = ""
            sort_icon = ""
            
            if self.sortable and col.get('sortable', True):
                sort_class = "tc-sortable"
                if self.sort_column == col['key']:
                    sort_icon = f'<i class="tc-icon tc-icon-sort-{self.sort_direction}"></i>'
                else:
                    sort_icon = '<i class="tc-icon tc-icon-sort"></i>'
            
            width_style = f'width: {col["width"]};' if col.get('width') else ''
            align_class = f'tc-align-{col.get("align", "left")}'
            
            onclick_attr = ""
            if self.sortable and col.get('sortable', True):
                onclick_attr = f'onclick="sortTable(\'{self.id}\', \'{col["key"]}\')"'
            
            header_html += f'''
                <th class="{sort_class} {align_class}" 
                    style="{width_style}"
                    {onclick_attr}>
                    <span>{col['label']}</span>
                    {sort_icon}
                </th>
            '''
        
        # Colonne de sélection
        select_header = ""
        if self.selectable:
            select_header = f'''
                <th class="tc-select-column">
                    <input type="checkbox" 
                           onchange="toggleAllRows('{self.id}', this.checked)">
                </th>
            '''
        
        # Corps du tableau
        page_data = self.get_page_data()
        rows_html = ""
        
        for row_index, row in enumerate(page_data):
            row_class = "tc-selected" if row_index in self.selected_rows else ""
            
            # Colonne de sélection
            select_cell = ""
            if self.selectable:
                checked = "checked" if row_index in self.selected_rows else ""
                select_cell = f'''
                    <td class="tc-select-column">
                        <input type="checkbox" 
                               {checked}
                               onchange="toggleRow('{self.id}', {row_index}, this.checked)">
                    </td>
                '''
            
            # Cellules de données
            cells_html = ""
            for col in self.columns:
                value = row.get(col['key'], '')
                
                # Appliquer le formateur si défini
                if col.get('formatter'):
                    try:
                        value = col['formatter'](value, row)
                    except:
                        pass  # Garder la valeur originale en cas d'erreur
                
                align_class = f'tc-align-{col.get("align", "left")}'
                cells_html += f'<td class="{align_class}">{value}</td>'
            
            rows_html += f'''
                <tr class="{row_class}" data-row-index="{row_index}">
                    {select_cell}
                    {cells_html}
                </tr>
            '''
        
        # Pagination
        pagination_html = ""
        if self.pagination:
            total_pages = self.get_total_pages()
            filtered_count = len(self.get_filtered_data())
            
            # Boutons de navigation
            prev_disabled = "disabled" if self.current_page <= 1 else ""
            next_disabled = "disabled" if self.current_page >= total_pages else ""
            
            pagination_html = f'''
                <div class="tc-table-pagination">
                    <div class="tc-pagination-info">
                        Page {self.current_page} sur {total_pages} 
                        ({filtered_count} éléments)
                    </div>
                    <div class="tc-pagination-controls">
                        <button class="tc-btn tc-btn-sm" 
                                {prev_disabled}
                                onclick="goToPage('{self.id}', {self.current_page - 1})">
                            ‹ Précédent
                        </button>
                        <button class="tc-btn tc-btn-sm" 
                                {next_disabled}
                                onclick="goToPage('{self.id}', {self.current_page + 1})">
                            Suivant ›
                        </button>
                    </div>
                </div>
            '''
        
        return f'''
            <div class="{self.get_css_classes()}" 
                 id="{self.id}" 
                 style="{self.get_inline_styles()}">
                
                {search_html}
                
                <div class="tc-table-container">
                    <table class="tc-table">
                        <thead>
                            <tr>
                                {select_header}
                                {header_html}
                            </tr>
                        </thead>
                        <tbody>
                            {rows_html}
                        </tbody>
                    </table>
                </div>
                
                {pagination_html}
            </div>
        '''


class DataTable(Table):
    """
    Tableau de données avec fonctionnalités étendues
    """
    
    def __init__(self,
                 export_formats: List[str] = None,
                 row_actions: List[Dict[str, str]] = None,
                 **kwargs):
        """
        Initialise le tableau de données
        
        Args:
            export_formats: Formats d'export disponibles (csv, excel, pdf)
            row_actions: Actions disponibles par ligne
        """
        super().__init__(**kwargs)
        
        self.export_formats = export_formats or []
        self.row_actions = row_actions or []
        
        if self.export_formats:
            self.add_css_class('tc-table-exportable')
        if self.row_actions:
            self.add_css_class('tc-table-with-actions')
    
    def add_row_action(self, label: str, onclick: str, icon: str = None) -> 'DataTable':
        """Ajoute une action par ligne"""
        self.row_actions.append({
            'label': label,
            'onclick': onclick,
            'icon': icon
        })
        return self
    
    def render(self) -> str:
        """Rend le tableau de données avec fonctionnalités étendues"""
        # Barre d'outils
        toolbar_html = ""
        if self.export_formats or self.row_actions:
            export_buttons = ""
            for format_type in self.export_formats:
                export_buttons += f'''
                    <button class="tc-btn tc-btn-sm" 
                            onclick="exportTable('{self.id}', '{format_type}')">
                        <i class="tc-icon tc-icon-download"></i>
                        Export {format_type.upper()}
                    </button>
                '''
            
            toolbar_html = f'''
                <div class="tc-table-toolbar">
                    <div class="tc-table-actions">
                        {export_buttons}
                    </div>
                </div>
            '''
        
        # Ajouter colonne d'actions si nécessaire
        if self.row_actions:
            # Ajouter temporairement la colonne d'actions
            actions_column = {
                'key': '_actions',
                'label': 'Actions',
                'sortable': False,
                'align': 'center',
                'formatter': self._render_row_actions
            }
            self.columns.append(actions_column)
        
        # Rendre le tableau de base
        table_html = super().render()
        
        # Supprimer la colonne d'actions temporaire
        if self.row_actions:
            self.columns.pop()
        
        return f'''
            <div class="tc-datatable-wrapper">
                {toolbar_html}
                {table_html}
            </div>
        '''
    
    def _render_row_actions(self, value, row) -> str:
        """Rend les actions pour une ligne"""
        actions_html = ""
        
        for action in self.row_actions:
            icon_html = f'<i class="tc-icon tc-icon-{action["icon"]}"></i>' if action.get('icon') else ''
            
            # Remplacer les placeholders dans onclick
            onclick = action['onclick']
            for key, val in row.items():
                onclick = onclick.replace(f'{{{key}}}', str(val))
            
            actions_html += f'''
                <button class="tc-btn tc-btn-sm tc-btn-ghost" 
                        onclick="{onclick}"
                        title="{action['label']}">
                    {icon_html}
                    <span class="tc-action-text">{action['label']}</span>
                </button>
            '''
        
        return f'<div class="tc-row-actions">{actions_html}</div>'
