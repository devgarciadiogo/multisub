# 💳 MultiSub - Gerenciador de Assinaturas Multimoedas

Aplicação em Python para controle de assinaturas e gastos recorrentes (mensais e anuais) em múltiplas moedas (`BRL`, `USD` e `EUR`), com conversão automática para Reais, persistência local em JSON e dupla interface de uso (**CLI** e **Dashboard Web**).

Projeto desenvolvido com foco em **Programação Orientada a Objetos (POO)**, arquitetura limpa em camadas, consumo resiliente de API externa e **testes automatizados com Pytest**.

![Dashboard MultiSub](assets/dashboard.png)

---

## ✨ Funcionalidades

- **Planos Mensais e Anuais:** Cálculo polimórfico do custo mensal equivalente e impacto anual de cada assinatura.
- **Conversão Automática de Moedas:** Integração com a *AwesomeAPI* para cotação em tempo real de `USD` e `EUR` para `BRL`, equipada com **cache em memória** e **fallback de contingência** (funciona mesmo offline).
- **Ciclo Completo de Gestão:** Cadastro validado, cancelamento/reativação (zerando custos sem perder histórico) e exclusão permanente.
- **Persistência em JSON:** Salvamento e reconstrução automática dos objetos em disco (`dados/assinaturas.json`).
- **Duas Interfaces Conectadas ao Mesmo Núcleo:**
  - **Dashboard Web (`app.py`):** Interface visual interativa construída com Streamlit.
  - **Menu de Terminal (`main.py`):** Interface completa via linha de comando (CLI).

---

## 🏗️ Arquitetura e Conceitos Aplicados

- **POO na Prática:**
  - **Abstração:** Classe base abstrata `Assinatura` (`ABC` e `@abstractmethod`) definindo o contrato obrigatório para todos os planos.
  - **Herança e Polimorfismo:** `AssinaturaMensal` e `AssinaturaAnual` implementam suas próprias regras de cálculo e serialização (`to_dict`).
  - **Encapsulamento e Validação:** Proteção de estado (`ativa`) e validação rigorosa de entradas inválidas (valores negativos, moedas não suportadas, meses fora do intervalo 1–12).
- **Separação de Responsabilidades (SoC):** Modelos de domínio isolados de serviços externos (`ConversorMoeda`) e da camada de persistência (`RepositorioAssinaturas`).
- **Testes Unitários Isolados (`pytest`):**
  - Simulação de respostas HTTP e quedas de rede usando **`monkeypatch`** (testes rápidos e determinísticos, sem depender da internet real).
  - Testes de leitura e escrita em disco usando a fixture **`tmp_path`**, garantindo isolamento total sem afetar os dados reais do usuário.

---

## 📂 Estrutura do Projeto

```text
multisub/
├── assets/
│   └── dashboard.png          # Preview da interface web
├── src/
│   ├── models/
│   │   ├── assinatura.py      # Classe abstrata base e validações comuns
│   │   └── planos.py          # AssinaturaMensal, AssinaturaAnual e desserialização
│   └── services/
│       ├── conversor.py       # Consumo da API de câmbio, cache e fallback
│       └── repositorio.py     # Persistência e leitura em arquivo JSON
├── tests/
│   ├── test_assinaturas.py    # Testes de regras de negócio, validações e serialização
│   ├── test_conversor.py      # Testes de câmbio, cache e fallback com monkeypatch
│   └── test_repositorio.py    # Testes de I/O em disco com tmp_path
├── app.py                     # Interface gráfica Web (Streamlit)
├── main.py                    # Interface de linha de comando (CLI)
└── requirements.txt           # Dependências do projeto
```

---

## 🚀 Como Executar Localmente

### 1. Clonar o repositório e preparar o ambiente

```bash
git clone [https://github.com/devgarciadiogo/multisub.git](https://github.com/devgarciadiogo/multisub.git)
cd multisub
python -m venv .venv
```

Ative o ambiente virtual:
- **Windows (PowerShell):** `.\.venv\Scripts\Activate.ps1`
- **Linux/macOS:** `source .venv/bin/activate`

Instale as dependências:
```bash
python -m pip install -r requirements.txt
```

### 2. Rodar o Dashboard Web (Streamlit)

```bash
python -m streamlit run app.py
```

### 3. Rodar no Terminal (CLI)

```bash
python main.py
```

### 4. Executar a Suíte de Testes Automatizados

```bash
python -m pytest -v
```