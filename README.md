# Desafio de Engenharia de Dados - Pipeline ETL Discogs

![Status: Concluído](https://img.shields.io/badge/Status-Conclu%C3%ADdo-brightgreen)

Este projeto implementa um pipeline ETL completo que extrai dados de artistas e álbuns do site [Discogs](https://www.discogs.com/pt_BR/). O script navega até um gênero específico, coleta 10 artistas, extrai até 10 álbuns de cada, e, em seguida, visita a página de cada álbum para coletar detalhes das faixas.

O resultado final é um arquivo `artistas.jsonl` limpo e estruturado.

---

##  Funcionalidades Principais

* **Extração (E):** Navega para a página de um gênero e coleta 10 artistas. Em seguida, visita a página de cada artista e de cada álbum (totalizando ~111 requisições de página).
* **Extração Robusta:** Em vez de raspar o HTML (que é frágil), o script extrai os dados do objeto JSON interno do site (`<script id="dsdata">`).
* **Transformação (T):** Utiliza Pandas para limpar, processar e transformar os dados brutos. O script coleta 13 campos de dados específicos, incluindo dados aninhados como `sites`, `membros`, `estilos` e a lista de `faixas` (com posição, nome e duração).
* **Carga (L):** Salva o resultado final em um arquivo `artistas.jsonl`, conforme especificado no desafio, com um objeto JSON por linha.
* **Arquitetura:** O código é modular, separando as responsabilidades de extração (`scraper.py`), transformação (`transformer.py`) e utilitários/carga (`utils.py`).
* **Testes:** Inclui testes unitários básicos (`pytest`) para validar a lógica de transformação.

## Tecnologias Utilizadas

* **Python 3.10+**
* **Playwright:** Para web scraping e navegação.
* **Pandas:** Para manipulação e transformação dos dados.
* **Pytest:** Para testes unitários.

---

##  Estrutura do Projeto

Para facilitar a navegação, o projeto está dividido da seguinte forma:

``` 
desafio-engenharia-dados-neoway/
├── main.py # Orquestrador principal (executa o pipeline ETL)
├── scraper.py # Contém TODA a lógica de extração (Playwright)
├── transformer.py # Contém a lógica de transformação (Pandas)
├── utils.py # Funções utilitárias (ex: salvar o JSONL) 
├── ├── test_utils.py # Testes unitários
├── ├── requirements.txt # Dependências do projeto 
└── artistas.jsonl # (Arquivo de saída gerado)
```

---

## Instalação

Siga os passos abaixo para configurar o ambiente e rodar o projeto.

**Pré-requisito:** Ter o **Python 3.10** (ou superior) instalado.

1.  **Clone o repositório:**
    ```bash
    git clone [https://github.com/Arthur-Batista/desafio-engenharia-dados-neoway.git](https://github.com/Arthur-Batista/desafio-engenharia-dados-neoway.git)
    cd desafio-engenharia-dados-neoway
    ```

2.  **Crie e ative um ambiente virtual:**
    ```bash
    # Criar o ambiente
    python -m venv .venv
    
    # Ativar no Windows (PowerShell/CMD)
    .\.venv\Scripts\activate
    
    # Ativar no macOS/Linux
    source .venv/bin/activate
    ```

3.  **Instale as dependências:**
    *(Nota: Corrija o erro de digitação `plawright` para `playwright` no seu `requirements.txt` antes de rodar este comando).*
    ```bash
    pip install -r requirements.txt
    ```

4.  **Instale os navegadores do Playwright:**
    Este comando é cross-platform e baixa os binários do navegador necessários.
    ```bash
    playwright install
    ```

---

##  Como Executar

Com o ambiente virtual ativado e as dependências instaladas, execute o script principal:

```bash
python main.py
```

### Ao final, o arquivo artistas.jsonl será criado (ou substituído) na raiz do projeto.