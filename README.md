# EcoFrankfurt

Aplicação web em **Flask + SQLite** para monitoramento de resíduos recicláveis do Condomínio Frankfurt (Taubaté/SP), desenvolvida para projeto acadêmico da UNIVESP.

## Funcionalidades

- Login simples com sessão:
  - Usuário: `admin`
  - Senha: `frankfurt2026`
- Registro de coleta com validação no frontend (JavaScript) e backend (Flask)
- Listagem de coletas com exclusão
- Dashboard com indicadores:
  - Total geral
  - Total do mês atual
  - Material mais coletado
- Gráficos com Chart.js:
  - Barras (total por material)
  - Linha (evolução mensal)
- Exportação de relatório em PDF (ReportLab)
- Interface em português, responsiva e com boas práticas de acessibilidade (WCAG)

## Estrutura do projeto

```text
ecofrankfurt/
├── app.py
├── database.py
├── requirements.txt
├── README.md
├── .github/workflows/ci.yml
├── tests/test_app.py
├── templates/
│   ├── base.html
│   ├── login.html
│   ├── dashboard.html
│   ├── registro.html
│   └── listagem.html
└── static/
    ├── style.css
    └── charts.js
```

## Requisitos

- Python 3.10+
- pip
- Git (opcional, recomendado)

## Instalação local (passo a passo)

1. Clone o repositório:
   ```bash
   git clone <URL_DO_SEU_REPOSITORIO>
   cd ecofrankfurt
   ```

2. Crie e ative o ambiente virtual:
   ```bash
   python -m venv .venv
   # Linux/macOS
   source .venv/bin/activate
   # Windows (PowerShell)
   .venv\Scripts\Activate.ps1
   ```

3. Instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```

4. (Opcional) Defina variáveis de ambiente:
   ```bash
   export SECRET_KEY="sua_chave_segura"
   export DATABASE_PATH="ecofrankfurt.db"
   ```

5. Execute a aplicação:
   ```bash
   flask --app app run
   ```

6. Acesse no navegador:
   - `http://127.0.0.1:5000`

## Rodando testes

```bash
pytest -q
```

## Como funciona o CI (GitHub Actions)

Sempre que houver `push` ou `pull request`, o pipeline:
1. Configura Python 3.11
2. Instala dependências do `requirements.txt`
3. Executa `pytest -q`

Arquivo do workflow: `.github/workflows/ci.yml`

---

## Deploy gratuito no Render (guia para iniciantes)

### 1) Preparar o repositório no GitHub

1. Crie um repositório no GitHub (ex.: `ecofrankfurt`).
2. Suba o código:
   ```bash
   git init
   git add .
   git commit -m "feat: versão inicial EcoFrankfurt"
   git branch -M main
   git remote add origin <URL_DO_REPOSITORIO>
   git push -u origin main
   ```

### 2) Criar conta no Render

1. Acesse: https://render.com
2. Faça cadastro (pode usar conta GitHub).

### 3) Criar o serviço Web

1. Clique em **New +** → **Web Service**.
2. Conecte seu repositório GitHub (`ecofrankfurt`).
3. Configure:
   - **Name**: `ecofrankfurt`
   - **Environment**: `Python 3`
   - **Build Command**:
     ```bash
     pip install -r requirements.txt
     ```
   - **Start Command**:
     ```bash
     gunicorn app:app
     ```

### 4) Configurar variáveis de ambiente

Na aba **Environment** do serviço, adicione:

- `SECRET_KEY` = uma chave forte (ex.: gerada aleatoriamente)
- `DATABASE_PATH` = `/opt/render/project/src/ecofrankfurt.db`

> Observação: no plano gratuito, o disco pode ser efêmero. Em reinícios/deploys, você pode perder dados do SQLite. Para persistência real, use **Render Disk** (plano com disco persistente) ou migre para banco gerenciado.

### 5) Fazer deploy

1. Clique em **Create Web Service**.
2. Aguarde o build e deploy.
3. Ao finalizar, Render mostrará uma URL pública, por exemplo:
   - `https://ecofrankfurt.onrender.com`

### 6) Testar em produção

1. Abra a URL gerada.
2. Faça login com `admin` / `frankfurt2026`.
3. Crie uma coleta, consulte no dashboard e teste exportação PDF.

---

## Acessibilidade aplicada (WCAG)

- Contraste alto entre texto e fundo
- Labels explícitos em campos de formulário
- Link "Pular para o conteúdo"
- Navegação por teclado (foco visível)
- Mensagens com `aria-live`
- Layout responsivo mobile-first

## Próximas melhorias sugeridas

- Cadastro de usuários reais (com hash de senha)
- Filtros por período/material na listagem
- Paginação
- Exportação CSV
- Integração com banco persistente em produção
