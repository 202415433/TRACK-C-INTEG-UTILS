# ===========================================
# File: shared/components/dropdown.py
# Purpose: Composants dropdown configurables
# ===========================================

from typing import List, Dict, Any, Optional, Union
from .base import BaseComponent


class Dropdown(BaseComponent):
    """
    Composant dropdown moderne avec recherche et validation
    
    Features:
    - Options configurables avec valeurs et labels
    - Recherche en temps réel
    - Validation des sélections
    - Support multi-sélection
    - Groupement d'options
    """
    
    def __init__(self,
                 options: List[Union[str, Dict[str, Any]]],
                 placeholder: str = "Sélectionner une option",
                 searchable: bool = True,
                 clearable: bool = True,
                 required: bool = False,
                 selected_value: Optional[Any] = None,
                 **kwargs):
        """
        Initialise le dropdown
        
        Args:
            options: Liste d'options (strings ou dicts avec 'value' et 'label')
            placeholder: Texte d'aide
            searchable: Permet la recherche
            clearable: Permet de vider la sélection
            required: Champ obligatoire
            selected_value: Valeur sélectionnée par défaut
        """
        super().__init__(**kwargs)
        
        self.options = self._normalize_options(options)
        self.placeholder = placeholder
        self.searchable = searchable
        self.clearable = clearable
        self.required = required
        self.selected_value = selected_value
        self.search_term = ""
        
    def _normalize_options(self, options: List[Union[str, Dict[str, Any]]]) -> List[Dict[str, Any]]:
        """Normalise les options en format standard"""
        normalized = []
        for option in options:
            if isinstance(option, str):
                normalized.append({
                    'value': option,
                    'label': option,
                    'disabled': False,
                    'group': None
                })
            elif isinstance(option, dict):
                normalized.append({
                    'value': option.get('value', ''),
                    'label': option.get('label', option.get('value', '')),
                    'disabled': option.get('disabled', False),
                    'group': option.get('group', None)
                })
        return normalized
    
    def add_option(self, value: Any, label: str = None, group: str = None, disabled: bool = False):
        """Ajoute une option au dropdown"""
        self.options.append({
            'value': value,
            'label': label or str(value),
            'disabled': disabled,
            'group': group
        })
        return self
    
    def remove_option(self, value: Any):
        """Supprime une option par sa valeur"""
        self.options = [opt for opt in self.options if opt['value'] != value]
        return self
    
    def set_selected(self, value: Any):
        """Définit la valeur sélectionnée"""
        self.selected_value = value
        self.trigger('change', value)
        return self
    
    def clear_selection(self):
        """Vide la sélection"""
        if self.clearable:
            self.selected_value = None
            self.trigger('clear')
        return self
    
    def get_filtered_options(self) -> List[Dict[str, Any]]:
        """Retourne les options filtrées par le terme de recherche"""
        if not self.search_term:
            return self.options
            
        filtered = []
        search_lower = self.search_term.lower()
        
        for option in self.options:
            if (search_lower in option['label'].lower() or 
                search_lower in str(option['value']).lower()):
                filtered.append(option)
                
        return filtered
    
    def get_selected_option(self) -> Optional[Dict[str, Any]]:
        """Retourne l'option actuellement sélectionnée"""
        if self.selected_value is None:
            return None
            
        for option in self.options:
            if option['value'] == self.selected_value:
                return option
        return None
    
    def validate(self) -> Dict[str, Any]:
        """Valide la sélection"""
        errors = []
        
        if self.required and self.selected_value is None:
            errors.append(f"Une sélection est requise pour {self.id}")
            
        if self.selected_value is not None:
            valid_values = [opt['value'] for opt in self.options if not opt['disabled']]
            if self.selected_value not in valid_values:
                errors.append(f"Valeur invalide: {self.selected_value}")
        
        return {
            'valid': len(errors) == 0,
            'errors': errors
        }
    
    def render(self) -> str:
        """Rend le dropdown en HTML"""
        selected_option = self.get_selected_option()
        display_text = selected_option['label'] if selected_option else self.placeholder
        
        # Grouper les options par groupe
        grouped_options = {}
        ungrouped_options = []
        
        for option in self.get_filtered_options():
            if option['group']:
                if option['group'] not in grouped_options:
                    grouped_options[option['group']] = []
                grouped_options[option['group']].append(option)
            else:
                ungrouped_options.append(option)
        
        # Générer les options HTML
        options_html = ""
        
        # Options non groupées
        for option in ungrouped_options:
            disabled_attr = 'disabled' if option['disabled'] else ''
            selected_attr = 'selected' if option['value'] == self.selected_value else ''
            options_html += f'''
                <option value="{option['value']}" {selected_attr} {disabled_attr}>
                    {option['label']}
                </option>
            '''
        
        # Options groupées
        for group_name, group_options in grouped_options.items():
            options_html += f'<optgroup label="{group_name}">'
            for option in group_options:
                disabled_attr = 'disabled' if option['disabled'] else ''
                selected_attr = 'selected' if option['value'] == self.selected_value else ''
                options_html += f'''
                    <option value="{option['value']}" {selected_attr} {disabled_attr}>
                        {option['label']}
                    </option>
                '''
            options_html += '</optgroup>'
        
        # Attributs du select
        required_attr = 'required' if self.required else ''
        disabled_attr = 'disabled' if self.is_disabled else ''
        
        search_input = ""
        if self.searchable:
            search_input = f'''
                <input type="text" 
                       class="tc-dropdown-search" 
                       placeholder="Rechercher..."
                       value="{self.search_term}"
                       onkeyup="filterDropdown('{self.id}', this.value)">
            '''
        
        clear_button = ""
        if self.clearable and self.selected_value is not None:
            clear_button = f'''
                <button type="button" 
                        class="tc-dropdown-clear"
                        onclick="clearDropdown('{self.id}')"
                        title="Effacer la sélection">×</button>
            '''
        
        return f'''
            <div class="{self.get_css_classes()}" 
                 id="{self.id}" 
                 style="{self.get_inline_styles()}">
                
                <div class="tc-dropdown-container">
                    {search_input}
                    
                    <select class="tc-dropdown-select" 
                            name="{self.id}"
                            {required_attr} 
                            {disabled_attr}
                            onchange="handleDropdownChange('{self.id}', this.value)">
                        
                        {options_html}
                    </select>
                    
                    {clear_button}
                </div>
                
                <div class="tc-dropdown-validation" id="{self.id}-validation"></div>
            </div>
        '''


class MultiSelectDropdown(Dropdown):
    """
    Dropdown avec sélection multiple
    """
    
    def __init__(self, 
                 max_selections: Optional[int] = None,
                 show_selected_count: bool = True,
                 **kwargs):
        """
        Initialise le multi-select dropdown
        
        Args:
            max_selections: Nombre maximum de sélections
            show_selected_count: Affiche le nombre d'éléments sélectionnés
        """
        super().__init__(**kwargs)
        self.selected_values = []
        self.max_selections = max_selections
        self.show_selected_count = show_selected_count
        
        # Override single selection
        self.selected_value = None
    
    def add_selection(self, value: Any):
        """Ajoute une valeur à la sélection"""
        if value not in self.selected_values:
            if self.max_selections is None or len(self.selected_values) < self.max_selections:
                self.selected_values.append(value)
                self.trigger('selection_added', value)
        return self
    
    def remove_selection(self, value: Any):
        """Supprime une valeur de la sélection"""
        if value in self.selected_values:
            self.selected_values.remove(value)
            self.trigger('selection_removed', value)
        return self
    
    def clear_selections(self):
        """Vide toutes les sélections"""
        if self.clearable:
            self.selected_values = []
            self.trigger('selections_cleared')
        return self
    
    def get_selected_options(self) -> List[Dict[str, Any]]:
        """Retourne toutes les options sélectionnées"""
        selected = []
        for option in self.options:
            if option['value'] in self.selected_values:
                selected.append(option)
        return selected
    
    def validate(self) -> Dict[str, Any]:
        """Valide les sélections multiples"""
        errors = []
        
        if self.required and len(self.selected_values) == 0:
            errors.append(f"Au moins une sélection est requise pour {self.id}")
            
        if self.max_selections and len(self.selected_values) > self.max_selections:
            errors.append(f"Maximum {self.max_selections} sélections autorisées")
        
        # Valider chaque valeur sélectionnée
        valid_values = [opt['value'] for opt in self.options if not opt['disabled']]
        for value in self.selected_values:
            if value not in valid_values:
                errors.append(f"Valeur invalide: {value}")
        
        return {
            'valid': len(errors) == 0,
            'errors': errors
        }
    
    def render(self) -> str:
        """Rend le multi-select dropdown en HTML"""
        selected_count = len(self.selected_values)
        
        if selected_count == 0:
            display_text = self.placeholder
        elif self.show_selected_count:
            display_text = f"{selected_count} élément(s) sélectionné(s)"
        else:
            selected_labels = [opt['label'] for opt in self.get_selected_options()]
            display_text = ", ".join(selected_labels[:3])
            if len(selected_labels) > 3:
                display_text += f" (+{len(selected_labels) - 3})"
        
        # Générer les options avec checkboxes
        options_html = ""
        for option in self.get_filtered_options():
            checked_attr = 'checked' if option['value'] in self.selected_values else ''
            disabled_attr = 'disabled' if option['disabled'] else ''
            
            options_html += f'''
                <label class="tc-multiselect-option">
                    <input type="checkbox" 
                           value="{option['value']}" 
                           {checked_attr} 
                           {disabled_attr}
                           onchange="handleMultiSelectChange('{self.id}', this)">
                    <span class="tc-multiselect-label">{option['label']}</span>
                </label>
            '''
        
        search_input = ""
        if self.searchable:
            search_input = f'''
                <input type="text" 
                       class="tc-dropdown-search" 
                       placeholder="Rechercher..."
                       onkeyup="filterMultiSelect('{self.id}', this.value)">
            '''
        
        clear_button = ""
        if self.clearable and selected_count > 0:
            clear_button = f'''
                <button type="button" 
                        class="tc-dropdown-clear"
                        onclick="clearMultiSelect('{self.id}')"
                        title="Effacer toutes les sélections">×</button>
            '''
        
        return f'''
            <div class="{self.get_css_classes()}" 
                 id="{self.id}" 
                 style="{self.get_inline_styles()}">
                
                <div class="tc-multiselect-container">
                    <div class="tc-multiselect-trigger" 
                         onclick="toggleMultiSelect('{self.id}')">
                        <span class="tc-multiselect-display">{display_text}</span>
                        <span class="tc-multiselect-arrow">▼</span>
                        {clear_button}
                    </div>
                    
                    <div class="tc-multiselect-dropdown" id="{self.id}-dropdown">
                        {search_input}
                        <div class="tc-multiselect-options">
                            {options_html}
                        </div>
                    </div>
                </div>
                
                <div class="tc-dropdown-validation" id="{self.id}-validation"></div>
            </div>
        '''
