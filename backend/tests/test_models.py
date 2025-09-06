import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import datetime

# Import models
from app.models.base import Base
from app.models.owner import Owner
from app.models.property import Property
from app.models.contract import Contract
from app.models.user import User
from app.models.file import UploadedFile

@pytest.fixture
def db_session():
    """Create a test database session"""
    # Create temporary SQLite database for testing
    engine = create_engine("sqlite:///:memory:", echo=False)
    
    # Create all tables
    Base.metadata.create_all(engine)
    
    # Create session
    Session = sessionmaker(bind=engine)
    session = Session()
    
    yield session
    
    # Cleanup
    session.close()

class TestOwnerModel:
    """Test cases for Owner model"""
    
    def test_create_owner(self, db_session):
        """Test creating a basic owner"""
        owner = Owner(
            nome_completo="Alexsander Vieira",
            cpf="908.833.149-91",
            email_contato="alex@example.com"
        )
        
        db_session.add(owner)
        db_session.commit()
        
        assert owner.id is not None
        assert owner.nome_completo == "Alexsander Vieira"
        assert owner.cpf == "908.833.149-91"
        assert owner.ativo is True  # Default value
        
    def test_owner_properties_relationship(self, db_session):
        """Test owner-properties relationship"""
        owner = Owner(
            nome_completo="Test Owner", 
            cpf="123.456.789-00"
        )
        
        property1 = Property(
            proprietario=owner,
            numero_unidade="101",
            endereco_completo="Test Address 101",
            descricao_completa="Test Description",
            valor_aluguel=1500.00,
            cidade="São Paulo",
            estado="SP"
        )
        
        property2 = Property(
            proprietario=owner,
            numero_unidade="102", 
            endereco_completo="Test Address 102",
            descricao_completa="Test Description 2",
            valor_aluguel=1800.00,
            cidade="São Paulo",
            estado="SP"
        )
        
        db_session.add_all([owner, property1, property2])
        db_session.commit()
        
        # Test relationship
        assert len(list(owner.propriedades)) == 2
        assert owner.total_propriedades == 2
        assert property1.proprietario.nome_completo == "Test Owner"

    def test_owner_contact_methods(self, db_session):
        """Test owner contact and payment methods"""
        owner = Owner(
            nome_completo="Contact Owner",
            cpf="111.222.333-44",
            email_contato="contact@test.com",
            telefone="11999887766",
            pix_pagamento="contact@test.com",
            banco_nome="Banco do Brasil",
            banco_agencia="1234",
            banco_conta="56789-0"
        )
        
        db_session.add(owner)
        db_session.commit()
        
        # Test contact methods
        contatos = owner.get_contatos()
        assert contatos['email'] == "contact@test.com"
        assert contatos['telefone'] == "11999887766"
        
        # Test payment data
        pagamento = owner.get_dados_pagamento()
        assert pagamento['pix'] == "contact@test.com"
        assert pagamento['banco']['nome'] == "Banco do Brasil"

class TestPropertyModel:
    """Test cases for Property model"""
    
    def test_create_property(self, db_session):
        """Test creating a basic property"""
        owner = Owner(nome_completo="Property Owner", cpf="555.666.777-88")
        
        property = Property(
            proprietario=owner,
            numero_unidade="201",
            endereco_completo="Rua das Flores, 123 - Apt 201",
            descricao_completa="Apartamento mobiliado com 2 quartos",
            valor_aluguel=2000.00,
            cidade="Rio de Janeiro",
            estado="RJ",
            quartos=2,
            banheiros=1,
            mobiliado=True
        )
        
        db_session.add_all([owner, property])
        db_session.commit()
        
        assert property.id is not None
        assert property.numero_unidade == "201"
        assert property.valor_aluguel == 2000.00
        assert property.disponivel is True  # Default value
        
    def test_property_calculated_values(self, db_session):
        """Test property calculated properties"""
        owner = Owner(nome_completo="Calc Owner", cpf="999.888.777-66")
        
        property = Property(
            proprietario=owner,
            numero_unidade="301",
            endereco_completo="Test Address",
            descricao_completa="Test",
            valor_aluguel=1500.00,
            valor_condominio=200.00,
            valor_iptu=100.00,
            cidade="São Paulo",
            estado="SP"
        )
        
        db_session.add_all([owner, property])
        db_session.commit()
        
        # Test calculated values
        assert property.valor_caucao == 1500.00  # Same as rent
        assert property.valor_caucao_50_pct == 750.00  # 50% of rent
        assert property.valor_total_mensal == 1800.00  # rent + condo + iptu
        
    def test_property_features(self, db_session):
        """Test property characteristics"""
        owner = Owner(nome_completo="Feature Owner", cpf="777.888.999-00")
        
        property = Property(
            proprietario=owner,
            numero_unidade="401",
            endereco_completo="Feature Address",
            descricao_completa="Feature Description",
            valor_aluguel=2500.00,
            cidade="Brasília",
            estado="DF",
            quartos=3,
            banheiros=2,
            area_m2=80.5,
            mobiliado=True,
            vaga_garagem=True,
            permite_pets=True,
            ar_condicionado=True,
            internet_inclusa=True
        )
        
        db_session.add_all([owner, property])
        db_session.commit()
        
        # Test characteristics
        caracteristicas = property.get_caracteristicas()
        assert "3 quartos" in caracteristicas
        assert "2 banheiros" in caracteristicas
        assert "80.5m²" in caracteristicas
        assert "Mobiliado" in caracteristicas
        assert "Garagem" in caracteristicas
        assert "Aceita pets" in caracteristicas
        assert "Ar condicionado" in caracteristicas

class TestContractModel:
    """Test cases for Contract model"""
    
    def test_create_contract(self, db_session):
        """Test creating a basic contract"""
        owner = Owner(nome_completo="Contract Owner", cpf="444.555.666-77")
        
        property = Property(
            proprietario=owner,
            numero_unidade="501",
            endereco_completo="Contract Address",
            descricao_completa="Contract Property",
            valor_aluguel=1800.00,
            cidade="Belo Horizonte",
            estado="MG"
        )
        
        locatario_data = {
            'locatario': {
                'nome_completo': 'João da Silva',
                'cpf': '123.456.789-01',
                'email': 'joao@email.com',
                'telefone': '31987654321'
            }
        }
        
        contract = Contract(
            numero_contrato="CTR-2025-001",
            apartamento=property,
            locatario_dados=locatario_data,
            data_inicio=datetime(2025, 1, 1),
            data_fim=datetime(2025, 12, 31),
            valor_aluguel=1800.00,
            valor_caucao=1800.00,
            dia_vencimento=10
        )
        
        db_session.add_all([owner, property, contract])
        db_session.commit()
        
        assert contract.id is not None
        assert contract.numero_contrato == "CTR-2025-001"
        assert contract.locatario_nome == "João da Silva"
        assert contract.locatario_cpf == "123.456.789-01"
        
    def test_contract_calculations(self, db_session):
        """Test contract date and value calculations"""
        owner = Owner(nome_completo="Calc Contract Owner", cpf="333.444.555-66")
        
        property = Property(
            proprietario=owner,
            numero_unidade="601",
            endereco_completo="Calc Address",
            descricao_completa="Calc Property",
            valor_aluguel=2000.00,
            cidade="Salvador",
            estado="BA"
        )
        
        contract = Contract(
            numero_contrato="CTR-2025-002",
            apartamento=property,
            locatario_dados={'locatario': {'nome_completo': 'Maria Santos'}},
            data_inicio=datetime(2025, 1, 1),
            data_fim=datetime(2025, 12, 31),
            valor_aluguel=2000.00,
            valor_caucao=2000.00,
            valor_condominio=300.00,
            valor_iptu=150.00,
            dia_vencimento=5
        )
        
        db_session.add_all([owner, property, contract])
        db_session.commit()
        
        # Test calculations
        assert contract.duracao_meses == 12  # Approximate
        assert contract.valor_total_mensal == 2450.00  # rent + condo + iptu
        assert contract.valor_total_contrato == 29400.00  # 12 months

class TestUserModel:
    """Test cases for User model"""
    
    def test_create_user(self, db_session):
        """Test creating a user with password"""
        user = User(
            nome_completo="Test User",
            email="test@example.com",
            cargo="Administrator"
        )
        
        # Set password
        user.set_password("test123")
        
        db_session.add(user)
        db_session.commit()
        
        assert user.id is not None
        assert user.email == "test@example.com"
        assert user.verify_password("test123") is True
        assert user.verify_password("wrong") is False
        
    def test_user_permissions(self, db_session):
        """Test user permission system"""
        # Regular user
        user = User(
            nome_completo="Regular User",
            email="regular@example.com",
            can_create_properties=True,
            can_delete_properties=False,
            admin=False
        )
        
        # Admin user
        admin = User(
            nome_completo="Admin User", 
            email="admin@example.com",
            admin=True
        )
        
        db_session.add_all([user, admin])
        db_session.commit()
        
        # Test regular user permissions
        assert user.has_permission('create_properties') is True
        assert user.has_permission('delete_properties') is False
        
        # Test admin permissions (admin has all permissions)
        assert admin.has_permission('create_properties') is True
        assert admin.has_permission('delete_properties') is True
        assert admin.has_permission('manage_users') is True
        
    def test_user_security_features(self, db_session):
        """Test user security features"""
        user = User(
            nome_completo="Security User",
            email="security@example.com"
        )
        user.set_password("secure123")
        
        db_session.add(user)
        db_session.commit()
        
        # Test account locking
        assert user.is_locked() is False
        
        # Simulate failed login attempts
        for _ in range(5):
            user.increment_login_attempts()
        
        assert user.is_locked() is True
        
        # Test unlock
        user.unlock_account()
        assert user.is_locked() is False
        
        # Test reset token
        token = user.generate_reset_token()
        assert user.verify_reset_token(token) is True
        assert user.verify_reset_token("invalid") is False

class TestUploadedFileModel:
    """Test cases for UploadedFile model"""
    
    def test_create_uploaded_file(self, db_session):
        """Test creating an uploaded file record"""
        owner = Owner(nome_completo="File Owner", cpf="111.111.111-11")
        
        property = Property(
            proprietario=owner,
            numero_unidade="701",
            endereco_completo="File Address",
            descricao_completa="File Property",
            valor_aluguel=1500.00,
            cidade="Fortaleza",
            estado="CE"
        )
        
        uploaded_file = UploadedFile(
            property=property,
            filename="test_image.jpg",
            original_filename="my_photo.jpg",
            file_path="/uploads/images/test_image.jpg",
            file_size=1024000,  # 1MB
            file_type="image/jpeg",
            file_extension=".jpg",
            category="image",
            file_hash="abc123def456",
            image_width=1920,
            image_height=1080
        )
        
        db_session.add_all([owner, property, uploaded_file])
        db_session.commit()
        
        assert uploaded_file.id is not None
        assert uploaded_file.is_image is True
        assert uploaded_file.is_video is False
        assert uploaded_file.size_formatted == "1000.0 KB"
        assert uploaded_file.image_dimensions == "1920x1080"

class TestModelRelationships:
    """Test relationships between models"""
    
    def test_complete_property_workflow(self, db_session):
        """Test complete workflow with all models"""
        # Create owner
        owner = Owner(
            nome_completo="Workflow Owner",
            cpf="999.999.999-99",
            email_contato="workflow@test.com"
        )
        
        # Create property
        property = Property(
            proprietario=owner,
            numero_unidade="801",
            endereco_completo="Workflow Address",
            descricao_completa="Complete workflow property",
            valor_aluguel=2200.00,
            cidade="Recife",
            estado="PE"
        )
        
        # Create contract
        contract = Contract(
            numero_contrato="CTR-WF-001",
            apartamento=property,
            locatario_dados={
                'locatario': {
                    'nome_completo': 'Workflow Tenant',
                    'cpf': '888.777.666-55'
                }
            },
            data_inicio=datetime(2025, 2, 1),
            data_fim=datetime(2026, 1, 31),
            valor_aluguel=2200.00,
            valor_caucao=2200.00,
            dia_vencimento=15
        )
        
        # Create user
        user = User(
            nome_completo="Workflow User",
            email="workflow.user@test.com"
        )
        user.set_password("workflow123")
        
        # Create uploaded file
        uploaded_file = UploadedFile(
            property=property,
            filename="workflow_image.jpg",
            original_filename="property_photo.jpg",
            file_path="/uploads/workflow_image.jpg",
            file_size=2048000,
            file_type="image/jpeg",
            file_extension=".jpg",
            category="image",
            file_hash="workflow123hash",
            upload_user=user
        )
        
        db_session.add_all([owner, property, contract, user, uploaded_file])
        db_session.commit()
        
        # Test all relationships
        assert property.proprietario.nome_completo == "Workflow Owner"
        assert list(owner.propriedades)[0].numero_unidade == "801"
        assert contract.apartamento.numero_unidade == "801" 
        assert list(property.contratos)[0].numero_contrato == "CTR-WF-001"
        assert uploaded_file.property.numero_unidade == "801"
        assert uploaded_file.upload_user.nome_completo == "Workflow User"
        
        # Test property has contract
        assert property.tem_contrato_ativo() is False  # Contract not marked as active
        
        # Mark contract as active and test again
        contract.status = "ativo"
        db_session.commit()
        
        current_contract = property.get_contrato_atual()
        assert current_contract is not None
        assert current_contract.numero_contrato == "CTR-WF-001"