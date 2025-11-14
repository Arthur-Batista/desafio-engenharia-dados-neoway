
# desafio-engenharia-dados-neoway
Desafio técnico de Engenharia de Dados – ETL + Web Scraping + JSONL
=======
# Desafio de Engenharia de Dados - ETL Discogs

Este projeto implementa um pipeline ETL que extrai dados de artistas e álbuns do gênero Rock do site Discogs, transforma os dados e os salva em um arquivo JSONL.

## 🚀 Tecnologias Utilizadas
* **Python 3.10+**
* **Playwright:** Para web scraping e navegação.
* **Pandas:** Para manipulação e transformação dos dados.

---

## ⚙️ Instalação

Siga os passos abaixo para configurar o ambiente e rodar o projeto.

1.  **Clone o repositório:**
    ```bash
    git clone [https://github.com/Arthur-Batista/DESAFIO_ENGENHARIA_DADOS_NEOWAY.git](https://github.com/Arthur-Batista/DESAFIO_ENGENHARIA_DADOS_NEOWAY.git)
    cd DESAFIO_ENGENHARIA_DADOS_NEOWAY
    ```

2.  **(Opcional, mas recomendado) Crie um ambiente virtual:**
    ```bash
    python3 -m venv venv
    ```
    * No Windows: `.\venv\Scripts\activate`
    * No macOS/Linux: `source venv/bin/activate`

3.  **Instale as dependências do Python:**

    ```bash
    pip install -r requirements.txt
    ```

4.  **Instale os navegadores do Playwright:**

    * No windows
    ```bash
    playwright install
    ```

    * No linux
    ```bash
    npx playwright install
    ```

---

## ▶️ Como Executar

Para iniciar o processo de ETL (extração, transformação e carregamento), execute o script principal:

* No windows
```bash
python main.py
```

* No linux
```bash
python3 main.py
```

