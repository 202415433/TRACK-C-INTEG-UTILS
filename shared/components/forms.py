# ===========================================
# File: shared/components/forms.py
# Purpose: Composants de formulaires avancés
# ===========================================

from typing import Dict, Any, Optional, List, Union, Callable
from .base import BaseComponent
import re


class FormField(BaseComponent):
    """
    Champ de formulaire universel avec validation
    
    Supporte:
    - Input text, email, password, number, date
    - Textarea
    - Validation en temps réel
    - Messages d'erreur personnalisés
    - Formatage automatique
    """
    
    def __init__(self,
                 field_type: str = "text",
                 label: str = "",
                 placeholder: str = "",
                 value: Any = "",
                 required: bool = False,
                 validators: Optional[List[Callable]] = None,
                 help_text: str = "",
                 **kwargs):
        """
        Initialise le champ de formulaire
        
        Args:
            field_type: Type de champ (text, email, password, number, date, textarea)
            label: Label du champ
            placeholder: Texte d'aide
            value: Valeur par défaut
            required: Champ obligatoire
            validators: Liste de fonctions de validation
            help_text: Texte d'aide additionnel
        """
        super().__init__(**kwargs)
        
        self.field_type = field_type
        self.label = label
        self.placeholder = placeholder
        self.value = value
        self.required = required
        self.validators = validators or []
        self.help_text = help_text
        self.errors = []
        self.is_valid = True
        
        # Configuration spécifique par type
        self.config = self._get_field_config()
    
    def _get_field_config(self) -> Dict[str, Any]:
        """Configuration par type de champ"""
        configs = {
            'text': {'pattern': None, 'maxlength': 255},
            'email': {'pattern': r'^[^\s@]+@[^\s@]+\.[^\s@]+$', 'maxlength': 255},
            'password': {'pattern': None, 'maxlength': 128, 'minlength': 8},
            'number': {'min': None, 'max': None, 'step': 1},
            'date': {'min': None, 'max': None},
            'textarea': {'rows': 4, 'cols': 50, 'maxlength': 1000}
        }
        return configs.get(self.field_type, {})
    
    def add_validator(self, validator: Callable) -> 'FormField':
        """Ajoute un validateur personnalisé"""
        self.validators.append(validator)
        return self
    
    def set_value(self, value: Any) -> 'FormField':
        """Définit la valeur et valide"""
        self.value = value
        self.validate()
        self.trigger('change', value)
        return self
    
    def validate(self) -> Dict[str, Any]:
        """Valide le champ"""
        self.errors = []
        
        # Validation required
        if self.required and not self.value:
            self.errors.append(f"{self.label or 'Ce champ'} est obligatoire")
        
        # Validation par type
        if self.value:
            if self.field_type == 'email':
                pattern = self.config.get('pattern')
                if pattern and not re.match(pattern, str(self.value)):
                    self.errors.append("Format d'email invalide")
            
            elif self.field_type == 'number':
                try:
                    num_value = float(self.value)
                    if self.config.get('min') is not None and num_value < self.config['min']:
                        self.errors.append(f"Valeur minimum: {self.config['min']}")
                    if self.config.get('max') is not None and num_value > self.config['max']:
                        self.errors.append(f"Valeur maximum: {self.config['max']}")
                except ValueError:
                    self.errors.append("Valeur numérique invalide")
            
            elif self.field_type == 'password':
                if len(str(self.value)) < self.config.get('minlength', 8):
                    self.errors.append(f"Mot de passe trop court (min {self.config.get('minlength', 8)} caractères)")
        
        # Validateurs personnalisés
        for validator in self.validators:
            try:
                result = validator(self.value)
                if isinstance(result, str):
                    self.errors.append(result)
                elif isinstance(result, list):
                    self.errors.extend(result)
            except Exception as e:
                self.errors.append(f"Erreur de validation: {str(e)}")
        
        self.is_valid = len(self.errors) == 0
        
        return {
            'valid': self.is_valid,
            'errors': self.errors
        }
    
    def render(self) -> str:
        """Rend le champ de formulaire"""
        # Attributs communs
        required_attr = 'required' if self.required else ''
        disabled_attr = 'disabled' if self.is_disabled else ''
        
        # Classes CSS
        css_classes = self.get_css_classes()
        if not self.is_valid:
            css_classes += ' tc-field-error'
        
        # Label
        label_html = ""
        if self.label:
            required_mark = ' <span class="tc-required">*</span>' if self.required else ''
            label_html = f'<label for="{self.id}" class="tc-field-label">{self.label}{required_mark}</label>'
        
        # Input principal
        input_html = ""
        
        if self.field_type == 'textarea':
            rows = self.config.get('rows', 4)
            maxlength = self.config.get('maxlength', 1000)
            input_html = f'''
                <textarea id="{self.id}" 
                         name="{self.id}"
                         class="tc-textarea"
                         placeholder="{self.placeholder}"
                         rows="{rows}"
                         maxlength="{maxlength}"
                         {required_attr} 
                         {disabled_attr}
                         oninput="handleFieldChange('{self.id}', this.value)">{self.value}</textarea>
            '''
        else:
            # Attributs spécifiques par type
            type_attrs = ""
            if self.field_type == 'number':
                min_val = self.config.get('min', '')
                max_val = self.config.get('max', '')
                step = self.config.get('step', 1)
                type_attrs = f'min="{min_val}" max="{max_val}" step="{step}"'
            elif self.field_type in ['text', 'email', 'password']:
                maxlength = self.config.get('maxlength', 255)
                type_attrs = f'maxlength="{maxlength}"'
            
            input_html = f'''
                <input type="{self.field_type}" 
                       id="{self.id}" 
                       name="{self.id}"
                       class="tc-input"
                       placeholder="{self.placeholder}"
                       value="{self.value}"
                       {type_attrs}
                       {required_attr} 
                       {disabled_attr}
                       oninput="handleFieldChange('{self.id}', this.value)">
            '''
        
        # Messages d'aide et d'erreur
        help_html = ""
        if self.help_text:
            help_html = f'<div class="tc-field-help">{self.help_text}</div>'
        
        errors_html = ""
        if self.errors:
            error_items = ''.join([f'<li>{error}</li>' for error in self.errors])
            errors_html = f'<ul class="tc-field-errors">{error_items}</ul>'
        
        return f'''
            <div class="{css_classes}" 
                 id="{self.id}-container" 
                 style="{self.get_inline_styles()}">
                {label_html}
                {input_html}
                {help_html}
                {errors_html}
            </div>
        '''


class FormGroup(BaseComponent):
    """
    Groupe de champs de formulaire avec validation collective
    """
    
    def __init__(self,
                 title: str = "",
                 description: str = "",
                 fields: Optional[List[FormField]] = None,
                 **kwargs):
        """
        Initialise le groupe de formulaire
        
        Args:
            title: Titre du groupe
            description: Description du groupe
            fields: Liste des champs
        """
        super().__init__(**kwargs)
        
        self.title = title
        self.description = description
        self.fields = fields or []
    
    def add_field(self, field: FormField) -> 'FormGroup':
        """Ajoute un champ au groupe"""
        self.fields.append(field)
        return self
    
    def remove_field(self, field_id: str) -> 'FormGroup':
        """Supprime un champ par son ID"""
        self.fields = [f for f in self.fields if f.id != field_id]
        return self
    
    def get_field(self, field_id: str) -> Optional[FormField]:
        """Récupère un champ par son ID"""
        for field in self.fields:
            if field.id == field_id:
                return field
        return None
    
    def validate(self) -> Dict[str, Any]:
        """Valide tous les champs du groupe"""
        all_errors = []
        valid_count = 0
        
        for field in self.fields:
            field_validation = field.validate()
            if field_validation['valid']:
                valid_count += 1
            else:
                all_errors.extend(field_validation['errors'])
        
        return {
            'valid': len(all_errors) == 0,
            'errors': all_errors,
            'valid_fields': valid_count,
            'total_fields': len(self.fields)
        }
    
    def get_values(self) -> Dict[str, Any]:
        """Retourne les valeurs de tous les champs"""
        return {field.id: field.value for field in self.fields}
    
    def set_values(self, values: Dict[str, Any]) -> 'FormGroup':
        """Définit les valeurs des champs"""
        for field_id, value in values.items():
            field = self.get_field(field_id)
            if field:
                field.set_value(value)
        return self
    
    def render(self) -> str:
        """Rend le groupe de formulaire"""
        # En-tête du groupe
        header_html = ""
        if self.title or self.description:
            title_html = f'<h3 class="tc-group-title">{self.title}</h3>' if self.title else ''
            desc_html = f'<p class="tc-group-description">{self.description}</p>' if self.description else ''
            header_html = f'<div class="tc-group-header">{title_html}{desc_html}</div>'
        
        # Champs
        fields_html = ""
        for field in self.fields:
            fields_html += field.render()
        
        return f'''
            <div class="{self.get_css_classes()}" 
                 id="{self.id}" 
                 style="{self.get_inline_styles()}">
                {header_html}
                <div class="tc-group-fields">
                    {fields_html}
                </div>
            </div>
        '''


class ValidationForm(BaseComponent):
    """
    Formulaire complet avec validation avancée et soumission
    """
    
    def __init__(self,
                 title: str = "",
                 method: str = "POST",
                 action: str = "",
                 groups: Optional[List[FormGroup]] = None,
                 submit_text: str = "Soumettre",
                 reset_text: str = "Réinitialiser",
                 **kwargs):
        """
        Initialise le formulaire de validation
        
        Args:
            title: Titre du formulaire
            method: Méthode HTTP
            action: URL d'action
            groups: Groupes de champs
            submit_text: Texte du bouton de soumission
            reset_text: Texte du bouton de réinitialisation
        """
        super().__init__(**kwargs)
        
        self.title = title
        self.method = method
        self.action = action
        self.groups = groups or []
        self.submit_text = submit_text
        self.reset_text = reset_text
        self.is_submitting = False
    
    def add_group(self, group: FormGroup) -> 'ValidationForm':
        """Ajoute un groupe au formulaire"""
        self.groups.append(group)
        return self
    
    def validate_all(self) -> Dict[str, Any]:
        """Valide tous les groupes du formulaire"""
        all_errors = []
        valid_groups = 0
        
        for group in self.groups:
            group_validation = group.validate()
            if group_validation['valid']:
                valid_groups += 1
            else:
                all_errors.extend(group_validation['errors'])
        
        return {
            'valid': len(all_errors) == 0,
            'errors': all_errors,
            'valid_groups': valid_groups,
            'total_groups': len(self.groups)
        }
    
    def get_form_data(self) -> Dict[str, Any]:
        """Collecte toutes les données du formulaire"""
        form_data = {}
        for group in self.groups:
            form_data.update(group.get_values())
        return form_data
    
    def render(self) -> str:
        """Rend le formulaire complet"""
        # En-tête
        header_html = ""
        if self.title:
            header_html = f'<h2 class="tc-form-title">{self.title}</h2>'
        
        # Groupes
        groups_html = ""
        for group in self.groups:
            groups_html += group.render()
        
        # Boutons d'action
        submit_disabled = 'disabled' if self.is_submitting else ''
        buttons_html = f'''
            <div class="tc-form-actions">
                <button type="submit" 
                        class="tc-btn tc-btn-primary"
                        {submit_disabled}
                        onclick="submitForm('{self.id}')">
                    {self.submit_text}
                </button>
                <button type="reset" 
                        class="tc-btn tc-btn-secondary"
                        onclick="resetForm('{self.id}')">
                    {self.reset_text}
                </button>
            </div>
        '''
        
        return f'''
            <form class="{self.get_css_classes()}" 
                  id="{self.id}" 
                  method="{self.method}"
                  action="{self.action}"
                  style="{self.get_inline_styles()}"
                  onsubmit="return handleFormSubmit('{self.id}', event)">
                
                {header_html}
                
                <div class="tc-form-content">
                    {groups_html}
                </div>
                
                {buttons_html}
                
                <div class="tc-form-validation" id="{self.id}-validation"></div>
            </form>
        '''
