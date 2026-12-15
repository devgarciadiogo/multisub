import pytest

from src.models.planos import AssinaturaAnual, AssinaturaMensal
from src.services.repositorio import RepositorioAssinaturas


def test_carregar_quando_arquivo_nao_existe_retorna_lista_vazia(tmp_path):
    # Aponta para um arquivo que ainda não foi criado dentro da pasta temporária
    arquivo_inexistente = tmp_path / "nao_existe.json"
    repo = RepositorioAssinaturas(arquivo_inexistente)

    # Primeira abertura do sistema não pode travar: deve devolver []
    assert repo.carregar() == []


def test_salvar_e_carregar_assinaturas_no_disco(tmp_path):
    # Cria um caminho de arquivo real dentro da pasta temporária de testes
    arquivo_json = tmp_path / "subpasta" / "assinaturas.json"
    repo = RepositorioAssinaturas(arquivo_json)

    netflix = AssinaturaMensal("Netflix", 59.90, "BRL")
    spotify = AssinaturaMensal("Spotify", 21.90, "BRL")
    spotify.cancelar()
    jetbrains = AssinaturaAnual("JetBrains", 149.00, mes_renovacao=8, moeda="USD")

    # 1. Salva os 3 objetos no disco rígido
    repo.salvar([netflix, spotify, jetbrains])

    # Confirma que o arquivo físico realmente passou a existir no disco!
    assert arquivo_json.exists() is True

    # 2. Lê de volta do disco para uma lista nova
    carregadas = repo.carregar()

    assert len(carregadas) == 3
    assert carregadas[0].nome == "Netflix"
    assert carregadas[0].ativa is True

    assert carregadas[1].nome == "Spotify"
    assert carregadas[1].ativa is False  

    assert isinstance(carregadas[2], AssinaturaAnual)
    assert carregadas[2].moeda == "USD"
    assert carregadas[2].mes_renovacao == 8