from sqlalchemy import Column, String, Integer, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from .base import BaseModel, UUID

class UploadedFile(BaseModel):
    """
    Modelo para arquivos enviados (imagens, vídeos, documentos).
    Armazena metadados dos arquivos para controle e organização.
    """
    __tablename__ = "arquivos_uploaded"

    # Relacionamento com propriedade (opcional)
    property_id = Column(
        UUID(),
        ForeignKey("apartamentos.id"),
        nullable=True,
        index=True,
        comment="ID da propriedade (se o arquivo está associado a uma propriedade)"
    )

    # Relacionamento com contrato (opcional)
    contract_id = Column(
        UUID(),
        ForeignKey("contratos.id"),
        nullable=True,
        index=True,
        comment="ID do contrato (se o arquivo está associado a um contrato)"
    )

    # Informações básicas do arquivo
    filename = Column(
        String(255),
        nullable=False,
        comment="Nome do arquivo gerado pelo sistema"
    )
    original_filename = Column(
        String(255),
        nullable=False,
        comment="Nome original do arquivo enviado pelo usuário"
    )
    file_path = Column(
        String(500),
        nullable=False,
        comment="Caminho completo do arquivo no sistema de arquivos"
    )
    file_url = Column(
        String(500),
        comment="URL pública para acesso ao arquivo"
    )

    # Metadados do arquivo
    file_size = Column(
        Integer,
        nullable=False,
        comment="Tamanho do arquivo em bytes"
    )
    file_type = Column(
        String(100),
        nullable=False,
        comment="Tipo MIME do arquivo (ex: image/jpeg, application/pdf)"
    )
    file_extension = Column(
        String(10),
        nullable=False,
        comment="Extensão do arquivo (ex: .jpg, .pdf)"
    )

    # Categorização
    category = Column(
        String(50),
        nullable=False,
        index=True,
        comment="Categoria do arquivo: image, video, document"
    )
    subcategory = Column(
        String(50),
        comment="Subcategoria específica (ex: exterior, interior, planta)"
    )

    # Hash e verificação
    file_hash = Column(
        String(255),
        unique=True,
        nullable=False,
        index=True,
        comment="Hash SHA-256 do arquivo para verificação de integridade"
    )
    checksum = Column(
        String(255),
        comment="Checksum MD5 para verificação rápida"
    )

    # Status e configurações
    is_active = Column(
        Boolean,
        default=True,
        nullable=False,
        comment="Se o arquivo está ativo (não foi deletado)"
    )
    is_public = Column(
        Boolean,
        default=False,
        comment="Se o arquivo pode ser acessado publicamente"
    )
    is_featured = Column(
        Boolean,
        default=False,
        comment="Se é um arquivo destacado (ex: foto principal)"
    )

    # Metadados específicos para imagens
    image_width = Column(
        Integer,
        comment="Largura da imagem em pixels (apenas para imagens)"
    )
    image_height = Column(
        Integer,
        comment="Altura da imagem em pixels (apenas para imagens)"
    )
    has_thumbnail = Column(
        Boolean,
        default=False,
        comment="Se foi gerada thumbnail da imagem"
    )

    # Informações de processamento
    processed = Column(
        Boolean,
        default=False,
        comment="Se o arquivo foi processado (redimensionado, otimizado, etc.)"
    )
    processing_error = Column(
        String(500),
        comment="Erro durante processamento (se houver)"
    )

    # Controle de acesso
    upload_user_id = Column(
        UUID(),
        ForeignKey("usuarios.id"),
        nullable=True,
        comment="ID do usuário que fez o upload"
    )

    # Relacionamentos
    apartment = relationship(
        "Property",
        backref="uploaded_files",
        foreign_keys=[property_id]
    )
    contract = relationship(
        "Contract", 
        backref="uploaded_files",
        foreign_keys=[contract_id]
    )
    upload_user = relationship(
        "User",
        backref="uploaded_files",
        foreign_keys=[upload_user_id]
    )

    def __repr__(self):
        return f"<UploadedFile(id={self.id}, filename='{self.filename}', type='{self.file_type}')>"

    # Propriedades calculadas
    @property
    def is_image(self) -> bool:
        """Verifica se é um arquivo de imagem"""
        return self.category == 'image' or self.file_type.startswith('image/')

    @property
    def is_video(self) -> bool:
        """Verifica se é um arquivo de vídeo"""
        return self.category == 'video' or self.file_type.startswith('video/')

    @property
    def is_document(self) -> bool:
        """Verifica se é um documento"""
        return self.category == 'document' or self.file_type.startswith('application/')

    @property
    def size_formatted(self) -> str:
        """Tamanho formatado em formato legível"""
        if self.file_size < 1024:
            return f"{self.file_size} B"
        elif self.file_size < 1024 * 1024:
            return f"{self.file_size / 1024:.1f} KB"
        elif self.file_size < 1024 * 1024 * 1024:
            return f"{self.file_size / (1024 * 1024):.1f} MB"
        else:
            return f"{self.file_size / (1024 * 1024 * 1024):.1f} GB"

    @property
    def image_dimensions(self) -> str:
        """Dimensões da imagem formatadas"""
        if self.image_width and self.image_height:
            return f"{self.image_width}x{self.image_height}"
        return ""

    # Métodos de negócio
    def get_thumbnail_path(self) -> str:
        """Retorna o caminho da thumbnail (se existir)"""
        if not self.is_image or not self.has_thumbnail:
            return ""
        
        # Assumindo estrutura: /uploads/thumbnails/filename_thumb.jpg
        base_path = self.file_path.rsplit('.', 1)[0]
        return f"{base_path}_thumb.jpg"

    def get_public_url(self) -> str:
        """Retorna URL pública do arquivo"""
        if self.file_url:
            return self.file_url
        
        # Construir URL baseada no caminho do arquivo
        # Assumindo que os arquivos estão em /static/uploads/
        if self.file_path.startswith('/'):
            return f"/static{self.file_path}"
        else:
            return f"/static/{self.file_path}"

    def mark_as_deleted(self):
        """Marca arquivo como deletado (soft delete)"""
        self.is_active = False

    def mark_as_processed(self, success: bool = True, error: str = None):
        """Marca arquivo como processado"""
        self.processed = True
        if not success and error:
            self.processing_error = error

    def update_image_metadata(self, width: int, height: int, has_thumb: bool = False):
        """Atualiza metadados específicos de imagem"""
        if self.is_image:
            self.image_width = width
            self.image_height = height
            self.has_thumbnail = has_thumb

    def get_metadata(self) -> dict:
        """Retorna todos os metadados do arquivo"""
        metadata = {
            'filename': self.filename,
            'original_filename': self.original_filename,
            'file_size': self.file_size,
            'size_formatted': self.size_formatted,
            'file_type': self.file_type,
            'category': self.category,
            'subcategory': self.subcategory,
            'file_hash': self.file_hash,
            'is_public': self.is_public,
            'is_featured': self.is_featured,
            'processed': self.processed,
            'url': self.get_public_url()
        }

        # Adicionar metadados específicos de imagem
        if self.is_image:
            metadata.update({
                'image_width': self.image_width,
                'image_height': self.image_height,
                'dimensions': self.image_dimensions,
                'has_thumbnail': self.has_thumbnail,
                'thumbnail_url': self.get_thumbnail_path() if self.has_thumbnail else None
            })

        return metadata

    @staticmethod
    def get_category_from_mime_type(mime_type: str) -> str:
        """Determina categoria baseada no tipo MIME"""
        if mime_type.startswith('image/'):
            return 'image'
        elif mime_type.startswith('video/'):
            return 'video'
        elif mime_type.startswith('application/') or mime_type.startswith('text/'):
            return 'document'
        else:
            return 'other'

    @staticmethod
    def generate_filename(original_filename: str, file_hash: str) -> str:
        """Gera nome único para o arquivo"""
        import os
        from datetime import datetime
        
        # Extrair extensão
        _, ext = os.path.splitext(original_filename)
        
        # Usar parte do hash + timestamp
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        hash_part = file_hash[:8]  # Primeiros 8 caracteres do hash
        
        return f"{timestamp}_{hash_part}{ext}"