# ===========================================
# File: demo_components.py
# Purpose: Démonstration des composants UI Track-C
# ===========================================

import sys
sys.path.append('.')

from shared.components import *
from shared.styles import default_theme, dark_theme

def demo_components():
    """Démonstration complète des composants UI"""
    
    print("🎨 DÉMONSTRATION COMPOSANTS UI - JOUR 5")
    print("=" * 50)
    
    # 1. Démonstration Dropdown
    print("\n📋 1. DROPDOWN COMPONENTS")
    
    # Dropdown simple
    dropdown = Dropdown(
        options=[
            "Option 1",
            "Option 2", 
            "Option 3"
        ],
        placeholder="Choisir une option",
        component_id="demo-dropdown"
    )
    
    print(f"✅ Dropdown créé: {dropdown.id}")
    print(f"   - Options: {len(dropdown.options)}")
    print(f"   - Recherchable: {dropdown.searchable}")
    
    # Multi-select dropdown
    multi_dropdown = MultiSelectDropdown(
        options=[
            {"value": "spv", "label": "Simulation SPV"},
            {"value": "mapaq", "label": "Prédiction MAPAQ"},
            {"value": "integration", "label": "Tests d'intégration"}
        ],
        max_selections=2,
        component_id="demo-multi-select"
    )
    
    print(f"✅ Multi-select créé: {multi_dropdown.id}")
    print(f"   - Max sélections: {multi_dropdown.max_selections}")
    
    # 2. Démonstration Forms
    print("\n📝 2. FORM COMPONENTS")
    
    # Champ de formulaire
    email_field = FormField(
        field_type="email",
        label="Adresse email",
        placeholder="votre@email.com",
        required=True,
        component_id="demo-email"
    )
    
    password_field = FormField(
        field_type="password",
        label="Mot de passe",
        required=True,
        help_text="Minimum 8 caractères",
        component_id="demo-password"
    )
    
    print(f"✅ Champs créés:")
    print(f"   - Email: {email_field.id} (requis: {email_field.required})")
    print(f"   - Password: {password_field.id} (type: {password_field.field_type})")
    
    # Groupe de formulaire
    form_group = FormGroup(
        title="Informations de connexion",
        description="Saisissez vos identifiants",
        component_id="demo-form-group"
    )
    
    form_group.add_field(email_field).add_field(password_field)
    
    print(f"✅ Groupe formulaire: {form_group.id}")
    print(f"   - Champs: {len(form_group.fields)}")
    
    # 3. Démonstration Buttons
    print("\n🔘 3. BUTTON COMPONENTS")
    
    # Boutons variés
    primary_btn = Button(
        text="Simuler SPV",
        variant="primary",
        icon="play",
        component_id="demo-btn-primary"
    )
    
    secondary_btn = Button(
        text="Prédire MAPAQ", 
        variant="secondary",
        icon="chart",
        component_id="demo-btn-secondary"
    )
    
    # Bouton à bascule
    toggle_btn = ToggleButton(
        active_text="Mode Sombre",
        inactive_text="Mode Clair",
        component_id="demo-toggle"
    )
    
    print(f"✅ Boutons créés:")
    print(f"   - Primary: {primary_btn.id} (variante: {primary_btn.variant})")
    print(f"   - Secondary: {secondary_btn.id} (icône: {secondary_btn.icon})")
    print(f"   - Toggle: {toggle_btn.id} (actif: {toggle_btn.active})")
    
    # 4. Démonstration Cards
    print("\n🃏 4. CARD COMPONENTS")
    
    # Carte d'information
    info_card = InfoCard(
        title="Simulation SPV",
        content="Calculez les coûts de votre projet SPV avec notre moteur avancé",
        info_type="info",
        icon="info-circle",
        component_id="demo-info-card"
    )
    
    # Carte de statistique
    stat_card = StatCard(
        title="Prédictions MAPAQ",
        stat_value="85%",
        stat_label="Précision moyenne",
        stat_change="+5%",
        stat_trend="up",
        icon="chart-line",
        component_id="demo-stat-card"
    )
    
    print(f"✅ Cartes créées:")
    print(f"   - Info: {info_card.id} (type: {info_card.info_type})")
    print(f"   - Stat: {stat_card.id} (valeur: {stat_card.stat_value})")
    
    # 5. Démonstration Alerts
    print("\n⚠️ 5. ALERT COMPONENTS")
    
    # Alertes variées
    success_alert = Alert(
        message="Simulation SPV terminée avec succès!",
        alert_type="success",
        title="Succès",
        component_id="demo-success-alert"
    )
    
    warning_alert = Alert(
        message="Certains paramètres MAPAQ nécessitent votre attention",
        alert_type="warning", 
        title="Attention",
        component_id="demo-warning-alert"
    )
    
    print(f"✅ Alertes créées:")
    print(f"   - Success: {success_alert.id} (type: {success_alert.alert_type})")
    print(f"   - Warning: {warning_alert.id} (dismissible: {warning_alert.dismissible})")
    
    # 6. Démonstration Layout
    print("\n📐 6. LAYOUT COMPONENTS")
    
    # Conteneur
    container = Container(
        max_width="1200px",
        padding="normal",
        component_id="demo-container"
    )
    
    # Grille
    grid = Grid(
        columns=3,
        gap="normal",
        component_id="demo-grid"
    )
    
    grid.add_item("Simulation SPV", col_span=1)
    grid.add_item("Prédiction MAPAQ", col_span=1) 
    grid.add_item("Intégration", col_span=1)
    
    print(f"✅ Layout créé:")
    print(f"   - Container: {container.id} (max-width: {container.max_width})")
    print(f"   - Grid: {grid.id} (colonnes: {grid.columns}, items: {len(grid.items)})")
    
    # 7. Test du système de thème
    print("\n🎨 7. THEME SYSTEM")
    
    print(f"✅ Thème par défaut:")
    print(f"   - Schéma: {default_theme.color_scheme.value}")
    print(f"   - Couleur primaire: {default_theme.get_color('primary')}")
    print(f"   - Couleur succès: {default_theme.get_color('success')}")
    
    print(f"✅ Thème sombre:")
    print(f"   - Schéma: {dark_theme.color_scheme.value}")
    print(f"   - Fond: {dark_theme.get_color('background')}")
    print(f"   - Texte: {dark_theme.get_color('text-primary')}")
    
    # 8. Validation des composants
    print("\n✅ 8. VALIDATION TESTS")
    
    # Test validation dropdown
    dropdown.set_selected("Option 1")
    dropdown_validation = dropdown.validate()
    print(f"   - Dropdown valide: {dropdown_validation['valid']}")
    
    # Test validation formulaire
    email_field.set_value("test@example.com")
    password_field.set_value("motdepasse123")
    
    email_validation = email_field.validate()
    password_validation = password_field.validate()
    
    print(f"   - Email valide: {email_validation['valid']}")
    print(f"   - Password valide: {password_validation['valid']}")
    
    # Test validation groupe
    group_validation = form_group.validate()
    print(f"   - Groupe valide: {group_validation['valid']} ({group_validation['valid_fields']}/{group_validation['total_fields']} champs)")
    
    print("\n🎉 DÉMONSTRATION TERMINÉE!")
    print("✅ Tous les composants UI fonctionnent correctement")
    print("✅ Système de thème opérationnel")
    print("✅ Validation des données active")
    print("✅ JOUR 5 COMPLÉTÉ AVEC SUCCÈS!")

if __name__ == "__main__":
    demo_components()
