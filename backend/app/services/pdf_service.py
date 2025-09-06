import uuid
from pathlib import Path
from typing import Dict, Any, Optional
from datetime import datetime
from fastapi import HTTPException
import logging
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY

logger = logging.getLogger(__name__)

class PDFService:
    def __init__(self):
        import tempfile
        # Use temp directory for contracts during development/testing
        temp_dir = Path(tempfile.gettempdir()) / "rental_contracts"
        self.base_output_path = temp_dir
        self.base_output_path.mkdir(parents=True, exist_ok=True)
        self.page_size = A4
        self.margin = 20 * mm
        
    def generate_rental_contract(self, property_data: Dict[str, Any], contract_data: Dict[str, Any]) -> str:
        """
        Gera contrato de locação em PDF para propriedades brasileiras.
        
        Args:
            property_data: Dados do imóvel
            contract_data: Dados do contrato e locatário
            
        Returns:
            str: Caminho do arquivo PDF gerado
        """
        try:
            # Gerar nome único para o arquivo
            contract_id = contract_data.get('numero_contrato', str(uuid.uuid4())[:8])
            filename = f"contrato_{contract_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
            filepath = self.base_output_path / filename
            
            # Criar documento PDF
            doc = SimpleDocTemplate(
                str(filepath),
                pagesize=self.page_size,
                rightMargin=self.margin,
                leftMargin=self.margin,
                topMargin=self.margin,
                bottomMargin=self.margin
            )
            
            # Preparar estilos
            styles = self._get_contract_styles()
            story = []
            
            # Título do contrato
            story.append(Paragraph("CONTRATO DE LOCAÇÃO RESIDENCIAL", styles['contract_title']))
            story.append(Spacer(1, 12))
            
            # Dados das partes
            story.extend(self._create_parties_section(property_data, contract_data, styles))
            story.append(Spacer(1, 12))
            
            # Dados do imóvel
            story.extend(self._create_property_section(property_data, styles))
            story.append(Spacer(1, 12))
            
            # Condições financeiras
            story.extend(self._create_financial_section(contract_data, styles))
            story.append(Spacer(1, 12))
            
            # Cláusulas contratuais
            story.extend(self._create_clauses_section(contract_data, styles))
            story.append(Spacer(1, 12))
            
            # Assinaturas
            story.extend(self._create_signatures_section(property_data, contract_data, styles))
            
            # Construir PDF
            doc.build(story)
            
            logger.info(f"Contrato PDF gerado com sucesso: {filepath}")
            return str(filepath)
            
        except Exception as e:
            logger.error(f"Erro ao gerar contrato PDF: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Erro ao gerar contrato: {str(e)}")
    
    def _get_contract_styles(self) -> Dict[str, Any]:
        """Define estilos para o contrato"""
        styles = getSampleStyleSheet()
        
        # Estilo personalizado para título
        styles.add(ParagraphStyle(
            name='contract_title',
            parent=styles['Heading1'],
            fontSize=16,
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        ))
        
        # Estilo para seções
        styles.add(ParagraphStyle(
            name='section_header',
            parent=styles['Heading2'],
            fontSize=12,
            spaceAfter=12,
            spaceBefore=12,
            fontName='Helvetica-Bold',
            textColor=colors.darkblue
        ))
        
        # Estilo para texto normal
        styles.add(ParagraphStyle(
            name='normal_text',
            parent=styles['Normal'],
            fontSize=10,
            spaceAfter=6,
            alignment=TA_JUSTIFY,
            fontName='Helvetica'
        ))
        
        # Estilo para dados importantes
        styles.add(ParagraphStyle(
            name='important',
            parent=styles['Normal'],
            fontSize=10,
            fontName='Helvetica-Bold',
            spaceAfter=6
        ))
        
        return styles
    
    def _create_parties_section(self, property_data: Dict[str, Any], contract_data: Dict[str, Any], styles) -> list:
        """Cria seção com dados das partes"""
        story = []
        
        story.append(Paragraph("1. DAS PARTES", styles['section_header']))
        
        # Locador (dados do proprietário serão buscados via relacionamento)
        locador_text = """
        <b>LOCADOR:</b> [Nome do Proprietário]<br/>
        CPF/CNPJ: [CPF/CNPJ do Proprietário]<br/>
        Endereço: [Endereço do Proprietário]<br/>
        Telefone: [Telefone do Proprietário]<br/>
        E-mail: [Email do Proprietário]
        """
        story.append(Paragraph(locador_text, styles['normal_text']))
        story.append(Spacer(1, 12))
        
        # Locatário
        locatario = contract_data.get('locatario_dados', {}).get('locatario', {})
        locatario_text = f"""
        <b>LOCATÁRIO:</b> {locatario.get('nome_completo', '[Nome do Locatário]')}<br/>
        CPF: {locatario.get('cpf', '[CPF do Locatário]')}<br/>
        RG: {locatario.get('rg', '[RG do Locatário]')}<br/>
        Endereço: {locatario.get('endereco_completo', '[Endereço do Locatário]')}<br/>
        Telefone: {locatario.get('telefone', '[Telefone do Locatário]')}<br/>
        E-mail: {locatario.get('email', '[Email do Locatário]')}
        """
        story.append(Paragraph(locatario_text, styles['normal_text']))
        
        return story
    
    def _create_property_section(self, property_data: Dict[str, Any], styles) -> list:
        """Cria seção com dados do imóvel"""
        story = []
        
        story.append(Paragraph("2. DO OBJETO DA LOCAÇÃO", styles['section_header']))
        
        imovel_text = f"""
        O imóvel objeto desta locação está situado no endereço:<br/>
        <b>{property_data.get('endereco_completo', '[Endereço do Imóvel]')}</b><br/>
        Bairro: {property_data.get('bairro', '[Bairro]')}<br/>
        Cidade: {property_data.get('cidade', '[Cidade]')}<br/>
        CEP: {property_data.get('cep', '[CEP]')}<br/>
        Tipo: {property_data.get('tipo_imovel', 'Apartamento').title()}<br/>
        Quartos: {property_data.get('quartos', 1)}<br/>
        Banheiros: {property_data.get('banheiros', 1)}<br/>
        Área: {property_data.get('area_m2', '[Área]')} m²<br/>
        """
        
        if property_data.get('andar'):
            imovel_text += f"Andar: {property_data.get('andar')}º<br/>"
            
        # Características especiais
        caracteristicas = []
        if property_data.get('mobiliado'):
            caracteristicas.append("Mobiliado")
        if property_data.get('vaga_garagem'):
            caracteristicas.append("Garagem")
        if property_data.get('permite_pets'):
            caracteristicas.append("Permite animais")
        if property_data.get('ar_condicionado'):
            caracteristicas.append("Ar condicionado")
        if property_data.get('internet_inclusa'):
            caracteristicas.append("Internet incluída")
            
        if caracteristicas:
            imovel_text += f"Características: {', '.join(caracteristicas)}"
        
        story.append(Paragraph(imovel_text, styles['normal_text']))
        
        return story
    
    def _create_financial_section(self, contract_data: Dict[str, Any], styles) -> list:
        """Cria seção com condições financeiras"""
        story = []
        
        story.append(Paragraph("3. DAS CONDIÇÕES FINANCEIRAS", styles['section_header']))
        
        valor_aluguel = contract_data.get('valor_aluguel', 0)
        valor_condominio = contract_data.get('valor_condominio', 0)
        valor_iptu = contract_data.get('valor_iptu', 0)
        valor_caucao = contract_data.get('valor_caucao', valor_aluguel)
        dia_vencimento = contract_data.get('dia_vencimento', 10)
        
        valor_total = valor_aluguel + (valor_condominio or 0) + (valor_iptu or 0)
        
        financeiro_text = f"""
        <b>Valor do Aluguel:</b> R$ {valor_aluguel:,.2f}<br/>
        """
        
        if valor_condominio:
            financeiro_text += f"<b>Condomínio:</b> R$ {valor_condominio:,.2f}<br/>"
        if valor_iptu:
            financeiro_text += f"<b>IPTU:</b> R$ {valor_iptu:,.2f}<br/>"
            
        financeiro_text += f"""
        <b>Valor Total Mensal:</b> R$ {valor_total:,.2f}<br/>
        <b>Caução:</b> R$ {valor_caucao:,.2f}<br/>
        <b>Vencimento:</b> Todo dia {dia_vencimento} de cada mês<br/>
        <br/>
        O pagamento deverá ser efetuado até o dia {dia_vencimento} de cada mês, sem desconto.
        Após o vencimento, serão aplicados juros de 1% ao mês e multa de 2% sobre o valor em atraso.
        """
        
        story.append(Paragraph(financeiro_text, styles['normal_text']))
        
        return story
    
    def _create_clauses_section(self, contract_data: Dict[str, Any], styles) -> list:
        """Cria cláusulas contratuais padrão"""
        story = []
        
        story.append(Paragraph("4. DAS CLÁUSULAS GERAIS", styles['section_header']))
        
        data_inicio = contract_data.get('data_inicio')
        data_fim = contract_data.get('data_fim')
        
        if isinstance(data_inicio, str):
            data_inicio_str = datetime.fromisoformat(data_inicio.replace('Z', '+00:00')).strftime('%d/%m/%Y')
        else:
            data_inicio_str = data_inicio.strftime('%d/%m/%Y') if data_inicio else '[Data de Início]'
            
        if isinstance(data_fim, str):
            data_fim_str = datetime.fromisoformat(data_fim.replace('Z', '+00:00')).strftime('%d/%m/%Y')
        else:
            data_fim_str = data_fim.strftime('%d/%m/%Y') if data_fim else '[Data de Fim]'
        
        clausulas = [
            f"<b>4.1 PRAZO:</b> O presente contrato tem prazo determinado de {data_inicio_str} a {data_fim_str}.",
            
            "<b>4.2 FINALIDADE:</b> O imóvel destina-se exclusivamente para fins residenciais, sendo vedado seu uso para atividades comerciais.",
            
            "<b>4.3 CONSERVAÇÃO:</b> O locatário obriga-se a manter o imóvel em perfeito estado de conservação, devolvendo-o nas mesmas condições em que recebeu.",
            
            "<b>4.4 REFORMAS:</b> Qualquer reforma ou modificação no imóvel deverá ter prévia autorização por escrito do locador.",
            
            "<b>4.5 RESCISÃO:</b> O contrato poderá ser rescindido por qualquer das partes mediante aviso prévio de 30 (trinta) dias.",
            
            "<b>4.6 FORO:</b> As partes elegem o foro da comarca onde está situado o imóvel para dirimir quaisquer questões oriundas deste contrato."
        ]
        
        # Cláusulas especiais se houver
        if contract_data.get('clausulas_especiais'):
            clausulas.append(f"<b>4.7 CLÁUSULAS ESPECIAIS:</b> {contract_data.get('clausulas_especiais')}")
        
        for clausula in clausulas:
            story.append(Paragraph(clausula, styles['normal_text']))
            story.append(Spacer(1, 6))
        
        return story
    
    def _create_signatures_section(self, property_data: Dict[str, Any], contract_data: Dict[str, Any], styles) -> list:
        """Cria seção de assinaturas"""
        story = []
        
        story.append(Spacer(1, 30))
        
        data_assinatura = datetime.now().strftime('%d de %B de %Y')
        story.append(Paragraph(f"[Cidade], {data_assinatura}", styles['normal_text']))
        story.append(Spacer(1, 40))
        
        # Tabela de assinaturas
        assinaturas_data = [
            ['_' * 40, '_' * 40],
            ['LOCADOR', 'LOCATÁRIO'],
            ['[Nome do Proprietário]', contract_data.get('locatario_dados', {}).get('locatario', {}).get('nome_completo', '[Nome do Locatário]')],
            ['CPF: [CPF do Proprietário]', f"CPF: {contract_data.get('locatario_dados', {}).get('locatario', {}).get('cpf', '[CPF do Locatário]')}"]
        ]
        
        assinaturas_table = Table(assinaturas_data, colWidths=[90*mm, 90*mm])
        assinaturas_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 1), (-1, 1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('TOPPADDING', (0, 1), (-1, 1), 12),
        ]))
        
        story.append(assinaturas_table)
        
        # Testemunhas
        story.append(Spacer(1, 30))
        story.append(Paragraph("TESTEMUNHAS:", styles['important']))
        story.append(Spacer(1, 20))
        
        testemunhas_data = [
            ['1.', '2.'],
            ['_' * 35, '_' * 35],
            ['Nome:', 'Nome:'],
            ['CPF:', 'CPF:']
        ]
        
        testemunhas_table = Table(testemunhas_data, colWidths=[90*mm, 90*mm])
        testemunhas_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 1), (-1, 1), 12),
        ]))
        
        story.append(testemunhas_table)
        
        return story
    
    def generate_contract_summary(self, contract_data: Dict[str, Any]) -> str:
        """
        Gera resumo do contrato em PDF
        
        Args:
            contract_data: Dados do contrato
            
        Returns:
            str: Caminho do arquivo PDF gerado
        """
        try:
            contract_id = contract_data.get('numero_contrato', str(uuid.uuid4())[:8])
            filename = f"resumo_{contract_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
            filepath = self.base_output_path / filename
            
            doc = SimpleDocTemplate(str(filepath), pagesize=self.page_size)
            styles = self._get_contract_styles()
            story = []
            
            # Título
            story.append(Paragraph("RESUMO DO CONTRATO DE LOCAÇÃO", styles['contract_title']))
            story.append(Spacer(1, 20))
            
            # Dados básicos
            resumo_data = [
                ['Número do Contrato:', contract_data.get('numero_contrato', 'N/A')],
                ['Status:', contract_data.get('status', 'N/A')],
                ['Valor do Aluguel:', f"R$ {contract_data.get('valor_aluguel', 0):,.2f}"],
                ['Valor da Caução:', f"R$ {contract_data.get('valor_caucao', 0):,.2f}"],
                ['Dia de Vencimento:', str(contract_data.get('dia_vencimento', 'N/A'))],
                ['Data de Início:', contract_data.get('data_inicio', 'N/A')],
                ['Data de Fim:', contract_data.get('data_fim', 'N/A')]
            ]
            
            resumo_table = Table(resumo_data, colWidths=[60*mm, 80*mm])
            resumo_table.setStyle(TableStyle([
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
                ('PADDING', (0, 0), (-1, -1), 6),
            ]))
            
            story.append(resumo_table)
            
            doc.build(story)
            
            logger.info(f"Resumo de contrato PDF gerado: {filepath}")
            return str(filepath)
            
        except Exception as e:
            logger.error(f"Erro ao gerar resumo PDF: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Erro ao gerar resumo: {str(e)}")
    
    def cleanup_old_contracts(self, days_old: int = 30) -> int:
        """
        Remove contratos PDF antigos
        
        Args:
            days_old: Idade em dias para remoção
            
        Returns:
            int: Número de arquivos removidos
        """
        try:
            removed_count = 0
            cutoff_time = datetime.now().timestamp() - (days_old * 24 * 60 * 60)
            
            for pdf_file in self.base_output_path.glob("*.pdf"):
                if pdf_file.stat().st_mtime < cutoff_time:
                    pdf_file.unlink()
                    removed_count += 1
                    logger.info(f"Arquivo removido: {pdf_file}")
            
            logger.info(f"Limpeza concluída: {removed_count} arquivos removidos")
            return removed_count
            
        except Exception as e:
            logger.error(f"Erro na limpeza de contratos: {str(e)}")
            return 0
    
    def get_contract_path(self, contract_id: str) -> Optional[str]:
        """
        Busca caminho do PDF do contrato pelo ID
        
        Args:
            contract_id: ID do contrato
            
        Returns:
            str: Caminho do arquivo ou None se não encontrado
        """
        for pdf_file in self.base_output_path.glob(f"contrato_{contract_id}_*.pdf"):
            return str(pdf_file)
        return None