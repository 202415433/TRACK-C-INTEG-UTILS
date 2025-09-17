"""
Moteur de génération de rapports automatisés pour Track-C Integration
Exports PDF, Excel et analyses comparatives
"""

import json
import csv
import io
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Union
from dataclasses import dataclass, asdict
from pathlib import Path
import base64

try:
    from reportlab.lib.pagesizes import letter, A4
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.lib.colors import HexColor
    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False

try:
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment
    from openpyxl.chart import LineChart, BarChart, PieChart, Reference
    OPENPYXL_AVAILABLE = True
except ImportError:
    OPENPYXL_AVAILABLE = False


@dataclass
class ReportConfig:
    """Configuration pour la génération de rapports"""
    title: str
    subtitle: str
    author: str = "Track-C Integration System"
    company: str = "Montréal, QC - Canada"
    include_charts: bool = True
    include_raw_data: bool = False
    date_range: int = 30  # jours
    currency: str = "CAD"


@dataclass
class ReportSection:
    """Section d'un rapport"""
    title: str
    content: Union[str, List[Dict], Dict]
    section_type: str  # text, table, chart, metrics
    order: int = 0


class DataExporter:
    """Exporteur de données vers différents formats"""
    
    def __init__(self):
        self.base_path = Path("exports")
        self.base_path.mkdir(exist_ok=True)
    
    def export_to_csv(self, data: List[Dict[str, Any]], filename: str) -> str:
        """Exporte des données vers un fichier CSV"""
        filepath = self.base_path / f"{filename}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        
        if not data:
            return str(filepath)
        
        with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = data[0].keys()
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(data)
        
        return str(filepath)
    
    def export_to_json(self, data: Any, filename: str) -> str:
        """Exporte des données vers un fichier JSON"""
        filepath = self.base_path / f"{filename}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        with open(filepath, 'w', encoding='utf-8') as jsonfile:
            json.dump(data, jsonfile, indent=2, ensure_ascii=False, default=str)
        
        return str(filepath)


class ExcelReportGenerator:
    """Générateur de rapports Excel avancés"""
    
    def __init__(self):
        self.workbook = None
        self.styles = self._create_styles()
    
    def _create_styles(self) -> Dict[str, Any]:
        """Crée les styles pour Excel"""
        return {
            'header': {
                'font': Font(bold=True, size=14, color='FFFFFF'),
                'fill': PatternFill(start_color='2563EB', end_color='2563EB', fill_type='solid'),
                'alignment': Alignment(horizontal='center', vertical='center')
            },
            'subheader': {
                'font': Font(bold=True, size=12),
                'fill': PatternFill(start_color='F1F5F9', end_color='F1F5F9', fill_type='solid'),
                'alignment': Alignment(horizontal='center')
            },
            'currency': {
                'font': Font(size=11),
                'alignment': Alignment(horizontal='right'),
                'number_format': '#,##0.00 "$ CAD"'
            },
            'percentage': {
                'font': Font(size=11),
                'alignment': Alignment(horizontal='right'),
                'number_format': '0.00%'
            }
        }
    
    def create_comprehensive_report(self, 
                                  time_series_data: List[Dict], 
                                  kpis: List[Dict], 
                                  config: ReportConfig) -> str:
        """Crée un rapport Excel complet"""
        if not OPENPYXL_AVAILABLE:
            raise ImportError("openpyxl n'est pas installé")
        
        self.workbook = openpyxl.Workbook()
        
        # Supprimer la feuille par défaut
        self.workbook.remove(self.workbook.active)
        
        # Créer les feuilles
        self._create_summary_sheet(kpis, config)
        self._create_time_series_sheet(time_series_data, config)
        self._create_analysis_sheet(time_series_data, kpis, config)
        
        if config.include_raw_data:
            self._create_raw_data_sheet(time_series_data)
        
        # Sauvegarder
        filename = f"rapport_track_c_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        filepath = Path("exports") / filename
        filepath.parent.mkdir(exist_ok=True)
        
        self.workbook.save(filepath)
        return str(filepath)
    
    def _create_summary_sheet(self, kpis: List[Dict], config: ReportConfig):
        """Crée la feuille de résumé"""
        ws = self.workbook.create_sheet("Résumé Exécutif")
        
        # En-tête du rapport
        ws['A1'] = config.title
        ws['A1'].font = Font(bold=True, size=16)
        ws['A2'] = config.subtitle
        ws['A2'].font = Font(size=12, italic=True)
        ws['A3'] = f"Généré le {datetime.now().strftime('%d/%m/%Y à %H:%M')}"
        ws['A4'] = config.company
        
        # KPIs principaux
        row = 7
        ws[f'A{row}'] = "Indicateurs Clés de Performance"
        ws[f'A{row}'].font = self.styles['header']['font']
        row += 2
        
        headers = ['Métrique', 'Valeur Actuelle', 'Valeur Précédente', 'Évolution', 'Tendance']
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=row, column=col, value=header)
            cell.font = self.styles['subheader']['font']
            cell.fill = self.styles['subheader']['fill']
        
        row += 1
        for kpi in kpis:
            ws.cell(row=row, column=1, value=kpi.get('name', ''))
            ws.cell(row=row, column=2, value=kpi.get('value', 0))
            ws.cell(row=row, column=3, value=kpi.get('previous_value', 0))
            
            change = kpi.get('change_percent', 0)
            ws.cell(row=row, column=4, value=change/100)
            ws.cell(row=row, column=4).number_format = '0.00%'
            
            trend = "↗️" if change >= 0 else "↘️"
            ws.cell(row=row, column=5, value=trend)
            row += 1
        
        # Ajuster les largeurs de colonnes
        for col in range(1, 6):
            ws.column_dimensions[chr(64 + col)].width = 20
    
    def _create_time_series_sheet(self, data: List[Dict], config: ReportConfig):
        """Crée la feuille de données temporelles"""
        ws = self.workbook.create_sheet("Données Temporelles")
        
        if not data:
            return
        
        # En-têtes
        headers = list(data[0].keys())
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=header.replace('_', ' ').title())
            cell.font = self.styles['subheader']['font']
            cell.fill = self.styles['subheader']['fill']
        
        # Données
        for row, record in enumerate(data, 2):
            for col, (key, value) in enumerate(record.items(), 1):
                cell = ws.cell(row=row, column=col, value=value)
                
                # Formatage spécialisé
                if 'cost' in key.lower() or 'budget' in key.lower():
                    cell.number_format = '#,##0.00 "$ CAD"'
                elif 'rate' in key.lower() or 'satisfaction' in key.lower():
                    if isinstance(value, (int, float)) and value <= 10:
                        cell.number_format = '0.00'
        
        # Créer un graphique
        if config.include_charts and len(data) > 1:
            self._add_time_series_chart(ws, len(data))
    
    def _add_time_series_chart(self, ws, data_rows: int):
        """Ajoute un graphique de série temporelle"""
        chart = LineChart()
        chart.title = "Évolution des Métriques"
        chart.style = 13
        chart.x_axis.title = "Date"
        chart.y_axis.title = "Valeurs"
        
        # Données pour le graphique (colonnes 2 et 3 = simulations et prédictions)
        data_ref = Reference(ws, min_col=2, min_row=1, max_col=3, max_row=data_rows+1)
        cats_ref = Reference(ws, min_col=1, min_row=2, max_row=data_rows+1)
        
        chart.add_data(data_ref, titles_from_data=True)
        chart.set_categories(cats_ref)
        
        ws.add_chart(chart, "H2")
    
    def _create_analysis_sheet(self, data: List[Dict], kpis: List[Dict], config: ReportConfig):
        """Crée la feuille d'analyse"""
        ws = self.workbook.create_sheet("Analyse Comparative")
        
        # Analyse des tendances
        ws['A1'] = "Analyse des Tendances"
        ws['A1'].font = Font(bold=True, size=14)
        
        row = 3
        if len(data) >= 7:
            # Comparaison semaine actuelle vs précédente
            current_week = data[-7:]
            previous_week = data[-14:-7] if len(data) >= 14 else data[:7]
            
            ws[f'A{row}'] = "Comparaison Hebdomadaire"
            ws[f'A{row}'].font = self.styles['subheader']['font']
            row += 2
            
            # Calculs comparatifs
            current_sims = sum(d.get('simulations_spv', 0) for d in current_week)
            previous_sims = sum(d.get('simulations_spv', 0) for d in previous_week)
            
            current_preds = sum(d.get('predictions_mapaq', 0) for d in current_week)
            previous_preds = sum(d.get('predictions_mapaq', 0) for d in previous_week)
            
            comparisons = [
                ['Métrique', 'Semaine Actuelle', 'Semaine Précédente', 'Évolution'],
                ['Simulations SPV', current_sims, previous_sims, current_sims - previous_sims],
                ['Prédictions MAPAQ', current_preds, previous_preds, current_preds - previous_preds]
            ]
            
            for row_data in comparisons:
                for col, value in enumerate(row_data, 1):
                    ws.cell(row=row, column=col, value=value)
                row += 1
    
    def _create_raw_data_sheet(self, data: List[Dict]):
        """Crée la feuille de données brutes"""
        ws = self.workbook.create_sheet("Données Brutes")
        
        # Export direct des données JSON
        ws['A1'] = "Données Brutes (Format JSON)"
        ws['A1'].font = Font(bold=True)
        
        json_data = json.dumps(data, indent=2, ensure_ascii=False, default=str)
        ws['A3'] = json_data


class PDFReportGenerator:
    """Générateur de rapports PDF"""
    
    def __init__(self):
        self.styles = None
        if REPORTLAB_AVAILABLE:
            self.styles = getSampleStyleSheet()
            self._create_custom_styles()
    
    def _create_custom_styles(self):
        """Crée des styles personnalisés"""
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=18,
            spaceAfter=30,
            textColor=HexColor('#2563eb')
        ))
        
        self.styles.add(ParagraphStyle(
            name='CustomHeading',
            parent=self.styles['Heading2'],
            fontSize=14,
            spaceAfter=12,
            textColor=HexColor('#1e293b')
        ))
    
    def create_executive_report(self, 
                              kpis: List[Dict], 
                              analysis: Dict, 
                              config: ReportConfig) -> str:
        """Crée un rapport exécutif PDF"""
        if not REPORTLAB_AVAILABLE:
            raise ImportError("reportlab n'est pas installé")
        
        filename = f"rapport_executif_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        filepath = Path("exports") / filename
        filepath.parent.mkdir(exist_ok=True)
        
        doc = SimpleDocTemplate(str(filepath), pagesize=A4)
        story = []
        
        # Titre du rapport
        story.append(Paragraph(config.title, self.styles['CustomTitle']))
        story.append(Paragraph(config.subtitle, self.styles['Normal']))
        story.append(Spacer(1, 20))
        
        # Informations du rapport
        info_text = f"""
        <b>Date de génération:</b> {datetime.now().strftime('%d/%m/%Y à %H:%M')}<br/>
        <b>Période d'analyse:</b> {config.date_range} derniers jours<br/>
        <b>Localisation:</b> {config.company}<br/>
        <b>Devise:</b> {config.currency}
        """
        story.append(Paragraph(info_text, self.styles['Normal']))
        story.append(Spacer(1, 30))
        
        # Section KPIs
        story.append(Paragraph("Indicateurs Clés de Performance", self.styles['CustomHeading']))
        
        if kpis:
            kpi_data = [['Métrique', 'Valeur', 'Évolution', 'Tendance']]
            for kpi in kpis:
                change = kpi.get('change_percent', 0)
                trend = "↗️ Positive" if change >= 0 else "↘️ Négative"
                
                kpi_data.append([
                    kpi.get('name', ''),
                    f"{kpi.get('value', 0):.1f} {kpi.get('unit', '')}",
                    f"{change:+.1f}%",
                    trend
                ])
            
            kpi_table = Table(kpi_data)
            kpi_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), HexColor('#2563eb')),
                ('TEXTCOLOR', (0, 0), (-1, 0), HexColor('#ffffff')),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), HexColor('#f8fafc')),
                ('GRID', (0, 0), (-1, -1), 1, HexColor('#e2e8f0'))
            ]))
            
            story.append(kpi_table)
            story.append(Spacer(1, 30))
        
        # Section Analyse
        if analysis and 'trends' in analysis:
            story.append(Paragraph("Analyse des Tendances", self.styles['CustomHeading']))
            
            trends = analysis['trends']
            trend_text = f"""
            <b>Simulations SPV:</b> Tendance {trends.get('simulations_trend', 'stable')}<br/>
            <b>Coûts moyens:</b> Tendance {trends.get('cost_trend', 'stable')}<br/>
            <b>Satisfaction:</b> Tendance {trends.get('satisfaction_trend', 'stable')}
            """
            story.append(Paragraph(trend_text, self.styles['Normal']))
            story.append(Spacer(1, 20))
        
        # Recommandations
        story.append(Paragraph("Recommandations", self.styles['CustomHeading']))
        recommendations = [
            "Maintenir la qualité des simulations SPV avec un taux de succès élevé",
            "Optimiser les coûts moyens pour améliorer la compétitivité",
            "Continuer à surveiller la satisfaction utilisateur",
            "Implémenter des améliorations basées sur les retours utilisateurs"
        ]
        
        for rec in recommendations:
            story.append(Paragraph(f"• {rec}", self.styles['Normal']))
        
        # Construire le PDF
        doc.build(story)
        return str(filepath)


class ReportsEngine:
    """Moteur principal de génération de rapports"""
    
    def __init__(self):
        self.data_exporter = DataExporter()
        self.excel_generator = ExcelReportGenerator() if OPENPYXL_AVAILABLE else None
        self.pdf_generator = PDFReportGenerator() if REPORTLAB_AVAILABLE else None
    
    def generate_comprehensive_report(self, 
                                    time_series_data: List[Dict],
                                    kpis: List[Dict],
                                    analysis: Dict,
                                    report_type: str = "excel",
                                    config: Optional[ReportConfig] = None) -> Dict[str, str]:
        """Génère un rapport complet dans le format spécifié"""
        
        if not config:
            config = ReportConfig(
                title="Rapport Track-C Integration",
                subtitle="Analyse des Performances et Métriques",
                company="Montréal, QC - Canada"
            )
        
        results = {}
        
        try:
            # Export CSV des données brutes
            if time_series_data:
                csv_path = self.data_exporter.export_to_csv(time_series_data, "donnees_temporelles")
                results['csv'] = csv_path
            
            # Export JSON de l'analyse
            json_data = {
                'kpis': kpis,
                'analysis': analysis,
                'generated_at': datetime.now().isoformat(),
                'config': asdict(config)
            }
            json_path = self.data_exporter.export_to_json(json_data, "analyse_complete")
            results['json'] = json_path
            
            # Rapport Excel
            if report_type in ["excel", "all"] and self.excel_generator:
                excel_path = self.excel_generator.create_comprehensive_report(
                    time_series_data, kpis, config
                )
                results['excel'] = excel_path
            
            # Rapport PDF
            if report_type in ["pdf", "all"] and self.pdf_generator:
                pdf_path = self.pdf_generator.create_executive_report(
                    kpis, analysis, config
                )
                results['pdf'] = pdf_path
            
        except Exception as e:
            results['error'] = str(e)
        
        return results
    
    def get_available_formats(self) -> List[str]:
        """Retourne les formats de rapport disponibles"""
        formats = ['csv', 'json']
        
        if OPENPYXL_AVAILABLE:
            formats.append('excel')
        
        if REPORTLAB_AVAILABLE:
            formats.append('pdf')
        
        return formats
    
    def create_quick_export(self, data: Any, format_type: str, filename: str) -> str:
        """Crée un export rapide dans le format spécifié"""
        if format_type == 'csv' and isinstance(data, list):
            return self.data_exporter.export_to_csv(data, filename)
        elif format_type == 'json':
            return self.data_exporter.export_to_json(data, filename)
        else:
            raise ValueError(f"Format {format_type} non supporté pour l'export rapide")
